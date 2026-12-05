import unittest
from dataclasses import replace
from datetime import UTC, datetime, timedelta

from studyweave_ai.handoff import (
    GitCheckpoint, HandoffStatus, RestoreReceipt, TaskCheckpoint, prepare_handoff, verify_restore,
)
from studyweave_ai.project_context import ProjectScope, TaskScope
from studyweave_ai.routing import (
    AttemptFailure, Deployment, DispatchOutcome, ExecutionKind, FailureCode, ModelRouter, PriceCeiling,
    Qualification, RoutePolicy, RouteRequest, RouteScope, RoutingOffer,
)


class HandoffTest(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 5, tzinfo=UTC)
        self.task = TaskScope(ProjectScope("test", "studyweave", "profile-1"), "task-1", "task-r1")
        self.primary = Deployment("local", "channel-a", "developer", "v1", ExecutionKind.LOCAL)
        self.alternate = Deployment("local", "channel-b", "reviewer", "v1", ExecutionKind.LOCAL)
        self.git = GitCheckpoint("repository-1", "development/codex", "a" * 40,
                                 ("apps/ai/test.py", "apps/ai/main.py"), "diff-artifact", "b" * 64)
        self.checkpoint = TaskCheckpoint(
            scope=self.task, checkpoint_revision=2, authorized_actor="owner", execution_id="exec-1",
            payload_sha256="c" * 64, phase="development", status="STAGE_COMPLETE", current_agent="writer",
            current_model=self.primary, git=self.git, requirement_ref="owner-requirement",
            contract_refs=("original-contract",), acceptance_criteria_refs=("acceptance-1",),
            completed_steps=("implement",), pending_steps=("review",), test_evidence_refs=("test-1",),
            unresolved_issue_refs=(), context_ref="context-ref", permission_policy_ref="permissions-1",
            budget_ref="budget-1", authorized_next_phase="review",
        )
        self.router = ModelRouter()

    def prepare(self, route, checkpoint=None, *, target="reader", independent=False):
        return prepare_handoff(checkpoint or self.checkpoint, route, handoff_id="handoff-1",
                               target_agent=target, require_independent_agent=independent)

    def route_inputs(self, stage):
        scope = RouteScope("test", "studyweave", "profile-1", "gateway", stage, "high")
        request = RouteRequest(
            scope, "exec-1" if stage == "development" else "exec-2", "c" * 64, {"code"}, 100, 100,
            actor_id="owner", task_id="task-1", task_revision="task-r1", allow_fallback=True
        )
        expiry = self.now + timedelta(minutes=1)
        policy = RoutePolicy(scope, "r1", {self.primary, self.alternate}, {self.alternate}, 8_000, "CNY")
        offers = [
            RoutingOffer(request, "r1",
                         Qualification(scope, model, "eval", self.now, expiry, {"code"}, quality, 9_000, 500, 100),
                         expiry, True, True, True, PriceCeiling("quote", "CNY", 10), 50)
            for model, quality in [(self.primary, 9_000), (self.alternate, 8_000)]
        ]
        return request, policy, offers

    def receipt(self):
        return RestoreReceipt("handoff-1", self.task, 2, "reader", self.git, "context-ref", ("test-1",))

    def test_review_resumes_only_after_exact_context_is_restored(self):
        request, policy, offers = self.route_inputs("review")
        route = self.router.select(request, policy, [offers[1]], self.now)
        status, handoff = self.prepare(route, independent=True)
        self.assertEqual(HandoffStatus.READY_TO_RESTORE, status)
        self.assertEqual(self.alternate, handoff.route.selected.deployment)
        self.assertEqual(("implement",), handoff.checkpoint.completed_steps)
        self.assertEqual(("review",), handoff.checkpoint.pending_steps)
        self.assertEqual(HandoffStatus.READY_TO_CLAIM, verify_restore(handoff, self.receipt(), self.checkpoint))
        self.assertEqual(HandoffStatus.INDEPENDENT_REVIEWER_REQUIRED,
                         self.prepare(route, target="writer", independent=True)[0])

    def test_failed_restore_preserves_original_and_refuses_stale_checkpoint(self):
        request, policy, offers = self.route_inputs("review")
        route = self.router.select(request, policy, [offers[1]], self.now)
        _, handoff = self.prepare(route)
        receipts = [
            replace(self.receipt(), git=replace(self.git, commit_sha="d" * 40)),
            replace(self.receipt(), git=replace(self.git, diff_sha256="e" * 64)),
            replace(self.receipt(), restoring_agent="another-reader"),
            replace(self.receipt(), context_ref="unrelated"),
            replace(self.receipt(), test_evidence_refs=()),
        ]
        for receipt in receipts:
            self.assertEqual(HandoffStatus.RESTORE_MISMATCH, verify_restore(handoff, receipt, self.checkpoint))
        updated = replace(self.checkpoint, checkpoint_revision=3)
        self.assertEqual(HandoffStatus.STALE_CHECKPOINT, verify_restore(handoff, self.receipt(), updated))
        self.assertEqual("writer", self.checkpoint.current_agent)
        self.assertEqual(2, self.checkpoint.checkpoint_revision)

    def test_failover_uses_same_execution_and_refuses_unknown_or_different_payload(self):
        request, policy, offers = self.route_inputs("development")
        prior = self.router.select(request, policy, offers, self.now)
        failure = AttemptFailure("exec-1", self.primary, FailureCode.TIMEOUT,
                                 DispatchOutcome.CONFIRMED_NOT_SENT, "attempt-receipt")
        recovered = self.router.failover(prior, failure, policy, offers, self.now)
        interrupted = replace(self.checkpoint, status="INTERRUPTED")
        self.assertEqual(HandoffStatus.READY_TO_RESTORE, self.prepare(recovered, interrupted)[0])
        changed = replace(interrupted, payload_sha256="e" * 64)
        self.assertEqual(HandoffStatus.INVALID_FAILOVER, self.prepare(recovered, changed)[0])
        unknown = self.router.failover(prior, replace(failure, outcome=DispatchOutcome.UNKNOWN),
                                       policy, offers, self.now)
        self.assertEqual(HandoffStatus.ROUTE_UNAVAILABLE, self.prepare(unknown, interrupted)[0])
        fresh = self.router.select(request, policy, [offers[1]], self.now)
        self.assertEqual(HandoffStatus.INVALID_FAILOVER, self.prepare(fresh, interrupted)[0])
        substitute = replace(request, execution_id="new", payload_sha256="f" * 64)
        fresh = self.router.select(substitute, policy, [replace(offers[1], request=substitute)], self.now)
        self.assertEqual(HandoffStatus.INVALID_FAILOVER, self.prepare(fresh, interrupted)[0])

    def test_phase_change_requires_completion_and_authority_for_that_phase(self):
        request, policy, offers = self.route_inputs("review")
        route = self.router.select(request, policy, [offers[1]], self.now)
        for checkpoint in (
            replace(self.checkpoint, status="PAUSED"),
            replace(self.checkpoint, authorized_next_phase="deploy"),
        ):
            self.assertEqual(HandoffStatus.PHASE_TRANSITION_NOT_AUTHORIZED, self.prepare(route, checkpoint)[0])

    def test_running_checkpoint_and_wrong_task_or_actor_do_not_start_restore(self):
        request, policy, offers = self.route_inputs("review")
        route = self.router.select(request, policy, [offers[1]], self.now)
        self.assertEqual(HandoffStatus.CHECKPOINT_NOT_RESUMABLE,
                         self.prepare(route, replace(self.checkpoint, status="RUNNING"))[0])
        for changes in ({"task_revision": "stale"}, {"actor_id": "other"}):
            with self.subTest(changes=changes):
                other = replace(request, **changes)
                route = self.router.select(other, policy, [replace(offers[1], request=other)], self.now)
                self.assertEqual(HandoffStatus.TASK_SCOPE_MISMATCH, self.prepare(route)[0])

    def test_checkpoint_rejects_ambiguous_file_paths_and_requeued_completed_steps(self):
        for path in ("../outside", "C:/outside", "/outside", "apps\\ai\\main.py"):
            with self.assertRaises(ValueError):
                replace(self.git, modified_files=(path,))
        with self.assertRaises(ValueError):
            replace(self.checkpoint, pending_steps=("implement", "review"))


if __name__ == "__main__":
    unittest.main()
