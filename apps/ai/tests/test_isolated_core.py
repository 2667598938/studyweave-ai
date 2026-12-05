"""Transaction-level tests for the isolated Core contract double."""

import unittest
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier

from isolated_core import BudgetSnapshot, ExecutionSnapshot, FixtureRates, IsolatedCore, WalletSnapshot
from studyweave_ai.chat_stream import ChatStreamEvidence, StreamIssue
from studyweave_ai.chat_usage import ChatTextCounters, ChatUsageEvidence, UsageIssue
from studyweave_ai.gateway_request import AttemptEvidence, AttemptProposal, AttemptStatus, SendDenied, SendPermit
from studyweave_ai.routing import (
    Candidate, Deployment, ExecutionKind, PriceCeiling, Reason, RouteDecision, RouteRequest, RouteScope,
)


class IsolatedCoreTest(unittest.TestCase):
    now = datetime(2026, 12, 5, tzinfo=UTC)
    scope = RouteScope("test", "project-1", "profile-1", "gateway", "inference", "high")
    deployment = Deployment("fixture", "test-channel", "model-1", "r1", ExecutionKind.LOCAL)
    rates = FixtureRates(platform_input_micros=2, platform_output_micros=5, yc_input=1, yc_output=3)

    def setUp(self):
        temp_dir = TemporaryDirectory()
        self.addCleanup(temp_dir.cleanup)
        self.core = IsolatedCore(Path(temp_dir.name) / "fixture.sqlite3")
        self.core.seed_budget("c5", 100)
        self.core.seed_budget("project-1", 100)
        self.core.seed_wallet("student", 40)

    def proposal(self, execution="exec-1", attempt="attempt-1", actor="student", cost=60):
        request = RouteRequest(self.scope, execution, "a" * 64, {"text"}, 20, 12, actor_id=actor)
        candidate = Candidate(self.deployment, "eval-1", PriceCeiling("quote-1", "CNY", cost),
                              9_000, 9_000, 15, self.now + timedelta(minutes=5))
        return AttemptProposal(
            attempt, RouteDecision(request, "policy-1", Reason.QUALITY_FIRST, (candidate,)),
            "adapter-1", "normalizer-1", "b" * 64,
        )

    @staticmethod
    def evidence(permit, counters=ChatTextCounters(6, None, 2, None)):
        stream = ChatStreamEvidence("provider-result", "stop", ChatUsageEvidence("normalizer-1", counters), None)
        return AttemptEvidence(permit, "upstream-request", AttemptStatus.USAGE_RECORDED, stream)

    def authorize(self, proposal, *, budget_ids=("c5", "project-1"), max_yc=25, owner=False):
        self.core.authorize(proposal, budget_ids=budget_ids, max_yc=max_yc, owner=owner, rates=self.rates)

    def test_concurrent_attempts_cannot_consume_one_execution_twice(self):
        first = self.proposal()
        second = replace(first, attempt_id="attempt-2")
        self.authorize(first)
        barrier = Barrier(2)

        def send(attempt):
            barrier.wait(timeout=5)
            return self.core.consume_send_permit(attempt, self.now)

        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes = list(pool.map(send, [first, second]))
        self.assertEqual(1, sum(isinstance(item, SendPermit) for item in outcomes))
        self.assertIn(SendDenied("already_consumed"), outcomes)
        self.assertEqual(BudgetSnapshot(100, 60, 0), self.core.budget("c5"))
        self.assertEqual(BudgetSnapshot(100, 60, 0), self.core.budget("project-1"))
        self.assertEqual(WalletSnapshot(40, 25, 0), self.core.wallet("student"))

    def test_concurrent_executions_cannot_overcommit_shared_budget(self):
        self.core.seed_wallet("another", 40)
        first = self.proposal()
        second = self.proposal("exec-2", "attempt-2", "another")
        self.authorize(first)
        self.authorize(second)
        barrier = Barrier(2)

        def send(attempt):
            barrier.wait(timeout=5)
            return self.core.consume_send_permit(attempt, self.now)

        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes = list(pool.map(send, [first, second]))
        self.assertEqual(1, sum(isinstance(item, SendPermit) for item in outcomes))
        self.assertIn(SendDenied("insufficient_platform_budget"), outcomes)
        self.assertEqual(BudgetSnapshot(100, 60, 0), self.core.budget("c5"))
        self.assertEqual(BudgetSnapshot(100, 60, 0), self.core.budget("project-1"))
        self.assertEqual(25, self.core.wallet("student").held_yc + self.core.wallet("another").held_yc)

    def test_partial_budget_and_insufficient_yc_roll_back_reservations(self):
        self.core.seed_budget("second", 10)
        quote = self.proposal()
        self.authorize(quote, budget_ids=("c5", "second"))
        self.assertEqual(SendDenied("insufficient_platform_budget"), self.core.consume_send_permit(quote, self.now))
        self.assertEqual(BudgetSnapshot(100, 0, 0), self.core.budget("c5"))
        self.assertEqual(BudgetSnapshot(10, 0, 0), self.core.budget("second"))
        self.assertEqual(WalletSnapshot(40, 0, 0), self.core.wallet("student"))
        self.assertIsNone(self.core.execution("exec-1"))

        quote = self.proposal("exec-2", "attempt-2")
        self.authorize(quote, max_yc=41)
        self.assertEqual(SendDenied("insufficient_yc"), self.core.consume_send_permit(quote, self.now))
        self.assertEqual(BudgetSnapshot(100, 0, 0), self.core.budget("c5"))
        self.assertEqual(BudgetSnapshot(100, 0, 0), self.core.budget("project-1"))
        self.assertEqual(WalletSnapshot(40, 0, 0), self.core.wallet("student"))
        self.assertIsNone(self.core.execution("exec-2"))

    def test_amounts_remain_held_for_unknown_usage_and_terminal_replays_are_idempotent(self):
        proposal = self.proposal()
        self.authorize(proposal)
        permit = self.core.consume_send_permit(proposal, self.now)
        self.assertIsInstance(permit, SendPermit)
        self.assertFalse(self.core.record_attempt(AttemptEvidence(permit, None, AttemptStatus.AWAIT_RECONCILIATION)))
        self.assertEqual(ExecutionSnapshot("AWAIT_RECONCILIATION", None, None), self.core.execution("exec-1"))
        self.assertEqual(BudgetSnapshot(100, 60, 0), self.core.budget("c5"))
        self.assertEqual(WalletSnapshot(40, 25, 0), self.core.wallet("student"))
        with self.assertRaises(ValueError):
            self.core.record_attempt(self.evidence(permit))
        self.assertTrue(self.core.reconcile_attempt(self.evidence(permit)))
        self.assertTrue(self.core.reconcile_attempt(self.evidence(permit)))
        self.assertTrue(self.core.record_attempt(self.evidence(permit)))
        with self.assertRaises(ValueError):
            self.core.record_attempt(self.evidence(permit, ChatTextCounters(7, None, 2, None)))
        self.assertEqual(ExecutionSnapshot("SETTLED", 22, 12), self.core.execution("exec-1"))
        self.assertEqual(BudgetSnapshot(100, 0, 22), self.core.budget("c5"))
        self.assertEqual(BudgetSnapshot(100, 0, 22), self.core.budget("project-1"))
        self.assertEqual(WalletSnapshot(28, 0, 12), self.core.wallet("student"))

    def test_reconciliation_requires_previously_observed_provider_identity(self):
        proposal = self.proposal()
        self.authorize(proposal)
        permit = self.core.consume_send_permit(proposal, self.now)
        partial = ChatStreamEvidence(
            "provider-result", None, ChatUsageEvidence("normalizer-1", None, UsageIssue.INCOMPLETE_RESPONSE),
            StreamIssue.TRUNCATED,
        )
        self.assertFalse(self.core.record_attempt(
            AttemptEvidence(permit, "upstream-request", AttemptStatus.AWAIT_RECONCILIATION, partial)
        ))
        with self.assertRaises(ValueError):
            self.core.reconcile_attempt(replace(self.evidence(permit), provider_request_id="different-request"))
        complete = self.evidence(permit)
        with self.assertRaises(ValueError):
            self.core.reconcile_attempt(replace(complete, stream=replace(complete.stream, response_id="different")))
        self.assertEqual(BudgetSnapshot(100, 60, 0), self.core.budget("c5"))
        self.assertTrue(self.core.reconcile_attempt(complete))
        self.assertEqual(BudgetSnapshot(100, 0, 22), self.core.budget("c5"))

    def test_owner_skips_yc_without_skipping_platform_cost(self):
        proposal = self.proposal(actor="owner")
        self.authorize(proposal, owner=True)
        permit = self.core.consume_send_permit(proposal, self.now)
        self.assertIsInstance(permit, SendPermit)
        self.assertEqual(BudgetSnapshot(100, 60, 0), self.core.budget("c5"))
        self.core.record_attempt(self.evidence(permit))
        self.assertEqual(ExecutionSnapshot("SETTLED", 22, 0), self.core.execution("exec-1"))
        self.assertEqual(BudgetSnapshot(100, 0, 22), self.core.budget("c5"))
        self.assertEqual(WalletSnapshot(40, 0, 0), self.core.wallet("student"))

    def test_permit_binds_execution_identity_canonical_body_and_compiled_payload(self):
        proposal = self.proposal()
        self.authorize(proposal)
        changed_request = replace(proposal.route.request, actor_id="another", payload_sha256="c" * 64)
        for changed in (
            replace(proposal, wire_payload_sha256="e" * 64),
            replace(proposal, route=replace(proposal.route, request=changed_request)),
            replace(proposal, normalizer_revision="otherwise"),
        ):
            self.assertEqual(SendDenied("unauthorized_attempt"), self.core.consume_send_permit(changed, self.now))
        self.assertEqual(
            SendDenied("expired_authorization"),
            self.core.consume_send_permit(proposal, self.now + timedelta(minutes=5)),
        )
        self.assertEqual(BudgetSnapshot(100, 0, 0), self.core.budget("c5"))
        self.assertIsNone(self.core.execution("exec-1"))

    def test_charge_over_quote_stays_pending_and_has_no_partial_settlement(self):
        proposal = self.proposal()
        self.authorize(proposal)
        permit = self.core.consume_send_permit(proposal, self.now)
        self.assertFalse(self.core.record_attempt(self.evidence(permit, ChatTextCounters(20, None, 12, None))))
        self.assertEqual(ExecutionSnapshot("AWAIT_RECONCILIATION", None, None), self.core.execution("exec-1"))
        self.assertEqual(BudgetSnapshot(100, 60, 0), self.core.budget("c5"))
        self.assertEqual(WalletSnapshot(40, 25, 0), self.core.wallet("student"))


if __name__ == "__main__":
    unittest.main()
