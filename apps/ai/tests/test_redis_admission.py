"""Redis service tests require an explicitly named private Unix socket."""

import multiprocessing
import os
import subprocess
import unittest
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import UUID, uuid4

from studyweave_ai.admission import AdmissionBlocked, AdmissionLimits, AdmissionRequest, BlockedReason
from studyweave_ai.redis_admission import (
    AdmissionStateUnavailable, ClaimConflict, RedisAdmissionController, RedisAdmissionLease,
)


class _RedisCli:
    def __init__(self, socket: str, executable: str) -> None:
        self.socket = socket
        self.executable = executable

    def call(self, *args: str) -> str:
        completed = subprocess.run(
            [self.executable, "--raw", "-s", self.socket, *args],
            check=True, capture_output=True, text=True, timeout=6,
        )
        return completed.stdout.strip()

    def eval(self, script: str, numkeys: int, *args: str) -> str:
        return self.call("EVAL", script, str(numkeys), *args)


def _attempt(
    socket: str, executable: str, scheduler_id: str, generation: UUID, root: str,
    index: int, start, results,
) -> None:
    request = AdmissionRequest(
        project_id="p", task_id=f"task-{index}", repository_id="repo",
        worktree=Path(root) / f"worktree-{index}", write_paths=(f"owned/{index}.py",),
    )
    controller = RedisAdmissionController(_RedisCli(socket, executable), scheduler_id=scheduler_id,
                                          generation=generation)
    if not start.wait(8):
        raise RuntimeError("Parent did not release the shared start barrier")
    result = controller.acquire(request, claim_id=uuid4(), worktree_namespace="workspace")
    if isinstance(result, RedisAdmissionLease):
        results.put(("lease", result.fence))
    else:
        results.put(("blocked", result.reason.value))


class RedisAdmissionBoundaryTest(unittest.TestCase):
    class Client:
        def __init__(self, reply) -> None:
            self.reply = reply

        def eval(self, script: str, numkeys: int, *args: str):
            self.call = (script, numkeys, args)
            return self.reply

    def test_missing_state_and_unknown_replies_never_admit(self):
        for reply in ("unavailable", "unexpected", 1):
            controller = RedisAdmissionController(self.Client(reply), scheduler_id="test", generation=uuid4())
            with TemporaryDirectory() as folder, self.assertRaises(AdmissionStateUnavailable):
                controller.acquire(AdmissionRequest(
                    project_id="p", task_id="t", repository_id="r", worktree=Path(folder),
                ), claim_id=uuid4(), worktree_namespace="private-test")

    def test_redis_uses_one_authority_key_and_explicit_generation(self):
        client = self.Client(b"initialized")
        generation = uuid4()
        controller = RedisAdmissionController(client, scheduler_id="test", generation=generation)
        self.assertTrue(controller.initialize_empty())
        _, numkeys, args = client.call
        self.assertEqual(1, numkeys)
        self.assertEqual(("studyweave:{test}:admission", "initialize", str(generation)), args[:3])
        self.assertIn('"agents":3', args[3])


@unittest.skipUnless(os.environ.get("STUDYWEAVE_TEST_REDIS_SOCKET"), "isolated Redis socket not configured")
class RedisAdmissionIntegrationTest(unittest.TestCase):
    def setUp(self):
        self.socket = os.environ["STUDYWEAVE_TEST_REDIS_SOCKET"]
        self.executable = os.environ.get("STUDYWEAVE_TEST_REDIS_CLI", "redis-cli")
        self.cli = _RedisCli(self.socket, self.executable)
        self.scheduler_id = f"test-{uuid4()}"
        self.key = "studyweave:{" + self.scheduler_id + "}:admission"
        self.generation = uuid4()
        self.first = self.controller()
        self.second = self.controller()
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.addCleanup(self.cli.call, "DEL", self.key)

    def controller(self, generation=None):
        return RedisAdmissionController(_RedisCli(self.socket, self.executable), scheduler_id=self.scheduler_id,
                                        generation=generation or self.generation)

    def request(self, task="task", worktree="worktree", project="p", write_paths=()):
        return AdmissionRequest(
            project_id=project, task_id=task, repository_id="repo",
            worktree=self.root / worktree, write_paths=write_paths,
        )

    def test_concurrent_workers_share_atomic_capacity(self):
        self.first.initialize_empty()
        context = multiprocessing.get_context("spawn")
        start = context.Event()
        results = context.Queue()
        workers = [context.Process(target=_attempt, args=(
            self.socket, self.executable, self.scheduler_id, self.generation, str(self.root), index,
            start, results,
        )) for index in range(7)]
        try:
            for worker in workers:
                worker.start()
            start.set()
            claims = [results.get(timeout=10) for _ in workers]
        finally:
            for worker in workers:
                if worker.pid is not None:
                    worker.join(timeout=3)
                    if worker.is_alive():
                        worker.terminate()
                        worker.join(timeout=3)
            results.close()
        self.assertTrue(all(worker.exitcode == 0 for worker in workers))
        self.assertEqual([1, 2, 3], sorted(value for kind, value in claims if kind == "lease"))
        self.assertEqual(["worker_capacity"] * 4, [value for kind, value in claims if kind == "blocked"])

    def test_conflicts_survive_controller_recreation_and_release_is_exact(self):
        self.first.initialize_empty()
        request = self.request(write_paths=("project/Shared",))
        claim = uuid4()
        lease = self.first.acquire(request, claim_id=claim, worktree_namespace="workspace")
        self.assertIsInstance(lease, RedisAdmissionLease)
        for alternate, blocked in [
            (request, BlockedReason.TASK_ACTIVE),
            (self.request(task="other", worktree="worktree/child"), BlockedReason.WORKTREE_IN_USE),
            (self.request(task="other", worktree="other", project="other",
                          write_paths=("PROJECT/shared/app.py",)), BlockedReason.WRITE_SCOPE_CONFLICT),
        ]:
            with self.subTest(reason=blocked):
                other = self.second.acquire(alternate, claim_id=uuid4(), worktree_namespace="workspace")
                self.assertEqual(AdmissionBlocked(blocked), other)
        replay = self.second.acquire(request, claim_id=claim, worktree_namespace="workspace")
        self.assertEqual(AdmissionBlocked(BlockedReason.TASK_ACTIVE), replay)
        with self.assertRaises(ClaimConflict):
            self.second.acquire(self.request(task="different"), claim_id=claim, worktree_namespace="workspace")
        self.assertFalse(self.second.release(replace(lease, fence=lease.fence + 1)))
        self.assertTrue(self.second.release(lease))
        with self.assertRaises(ClaimConflict):
            self.second.acquire(request, claim_id=claim, worktree_namespace="workspace")
        replacement = self.second.acquire(request, claim_id=uuid4(), worktree_namespace="workspace")
        self.assertGreater(replacement.fence, lease.fence)
        self.assertFalse(self.first.release(lease))
        self.assertTrue(self.first.release(replacement))

    def test_policy_drain_and_generation_mismatch_fail_closed(self):
        with self.assertRaises(AdmissionStateUnavailable):
            self.first.acquire(self.request(), claim_id=uuid4(), worktree_namespace="workspace")
        self.assertTrue(self.first.initialize_empty())
        self.assertFalse(self.second.initialize_empty())
        with self.assertRaises(AdmissionStateUnavailable):
            self.controller(generation=uuid4()).initialize_empty()
        lease = self.first.acquire(self.request(), claim_id=uuid4(), worktree_namespace="workspace")
        other = self.request(task="other", worktree="other")
        self.second.set_limits(AdmissionLimits(project_limits={"p": 1}))
        self.assertEqual(AdmissionBlocked(BlockedReason.PROJECT_CAPACITY),
                         self.first.acquire(other, claim_id=uuid4(), worktree_namespace="workspace"))
        self.second.set_limits(AdmissionLimits(resource_limit=1))
        self.assertEqual(AdmissionBlocked(BlockedReason.RESOURCE_CAPACITY),
                         self.first.acquire(other, claim_id=uuid4(), worktree_namespace="workspace"))
        self.assertTrue(self.second.release(lease))
        self.assertIsInstance(self.first.acquire(other, claim_id=uuid4(), worktree_namespace="workspace"),
                              RedisAdmissionLease)


if __name__ == "__main__":
    unittest.main()
