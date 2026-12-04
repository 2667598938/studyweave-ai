from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
from unittest import TestCase

from studyweave_ai.admission import (
    AdmissionBlocked,
    AdmissionController,
    AdmissionLease,
    AdmissionLimits,
    AdmissionRequest,
    BlockedReason,
)


class AdmissionTests(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.controller = AdmissionController()

    def request(self, task_id, **overrides):
        fields = {
            "project_id": "one",
            "task_id": task_id,
            "repository_id": "one-repository",
            "worktree": self.root / task_id,
        }
        fields.update(overrides)
        return AdmissionRequest(**fields)

    def acquire_simultaneously(self, requests):
        start = Barrier(len(requests), timeout=10)

        def acquire(request):
            start.wait()
            return self.controller.acquire(request)

        with ThreadPoolExecutor(max_workers=len(requests)) as executor:
            return list(executor.map(acquire, requests))

    def test_atomic_global_limit_and_release(self):
        requests = [self.request(f"task-{index}") for index in range(8)]
        results = self.acquire_simultaneously(requests)
        leases = [result for result in results if isinstance(result, AdmissionLease)]

        self.assertEqual(len(leases), 3)
        self.assertEqual(results.count(AdmissionBlocked(BlockedReason.WORKER_CAPACITY)), 5)
        self.assertTrue(self.controller.release(leases[0]))
        self.assertIsInstance(self.controller.acquire(self.request("new")), AdmissionLease)

    def test_duplicate_task_and_shared_worktree_are_separately_blocked(self):
        first = self.request("first")
        self.assertIsInstance(self.controller.acquire(first), AdmissionLease)
        self.assertEqual(
            self.controller.acquire(replace(first, worktree=self.root / "alternative")),
            AdmissionBlocked(BlockedReason.TASK_ACTIVE),
        )
        for path in (first.worktree, first.worktree / "nested"):
            with self.subTest(path=path):
                self.assertEqual(
                    self.controller.acquire(self.request("second", worktree=path)),
                    AdmissionBlocked(BlockedReason.WORKTREE_IN_USE),
                )

    def test_concurrent_cross_project_writers_cannot_share_repository_files(self):
        first = self.request("first", write_paths=("src/Core.py",))
        second = self.request("second", project_id="two", write_paths=("SRC\\core.py",))
        results = self.acquire_simultaneously([first, second])

        self.assertEqual(sum(isinstance(result, AdmissionLease) for result in results), 1)
        self.assertIn(AdmissionBlocked(BlockedReason.WRITE_SCOPE_CONFLICT), results)
        self.assertIsInstance(
            self.controller.acquire(self.request("third", write_paths=("src/helper.py",))),
            AdmissionLease,
        )
        self.assertIsInstance(
            self.controller.acquire(
                self.request("fourth", repository_id="another", write_paths=("src/core.py",))
            ),
            AdmissionLease,
        )

    def test_directory_scope_covers_files_and_canonicalization_rejects_escapes(self):
        self.controller.acquire(self.request("first", write_paths=("src",)))
        self.assertEqual(
            self.controller.acquire(self.request("second", write_paths=("src/core.py",))),
            AdmissionBlocked(BlockedReason.WRITE_SCOPE_CONFLICT),
        )
        for path in ("/src/core.py", "src/../core.py", "src//core.py", "C:/src/core.py"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                self.request("invalid", write_paths=(path,))

    def test_project_and_resource_limits_override_requested_parallelism(self):
        limits = AdmissionLimits(
            max_concurrent_agents=7, resource_limit=2, project_limits={"one": 1}
        )
        self.controller.set_limits(limits)
        first = self.controller.acquire(self.request("first"))
        self.assertIsInstance(first, AdmissionLease)
        self.assertEqual(
            self.controller.acquire(self.request("same-project")),
            AdmissionBlocked(BlockedReason.PROJECT_CAPACITY),
        )
        second = self.controller.acquire(self.request("second", project_id="two"))
        self.assertIsInstance(second, AdmissionLease)
        self.assertEqual(
            self.controller.acquire(self.request("third", project_id="three")),
            AdmissionBlocked(BlockedReason.RESOURCE_CAPACITY),
        )
        self.controller.set_limits(replace(limits, resource_limit=1))
        self.assertTrue(self.controller.release(second))
        self.assertEqual(
            self.controller.acquire(self.request("third", project_id="three")),
            AdmissionBlocked(BlockedReason.RESOURCE_CAPACITY),
        )
        self.assertTrue(self.controller.release(first))
        self.assertIsInstance(
            self.controller.acquire(self.request("third", project_id="three")), AdmissionLease
        )

    def test_stale_lease_cannot_release_retry(self):
        attempt = self.request("task")
        initial = self.controller.acquire(attempt)
        self.assertIsInstance(initial, AdmissionLease)
        self.assertTrue(self.controller.release(initial))
        retry = self.controller.acquire(attempt)
        self.assertIsInstance(retry, AdmissionLease)
        self.assertFalse(self.controller.release(initial))
        self.assertFalse(self.controller.release(replace(retry)))
        self.assertEqual(
            self.controller.acquire(attempt), AdmissionBlocked(BlockedReason.TASK_ACTIVE)
        )
        self.assertTrue(self.controller.release(retry))
        self.assertFalse(self.controller.release(retry))
