import unittest
from dataclasses import replace
from datetime import UTC, datetime, timedelta

from studyweave_ai.routing import (
    AttemptFailure, Deployment, DispatchOutcome, ExecutionKind, FailureCode, ModelRouter,
    PriceCeiling, Qualification, Reason, RoutePolicy, RouteRequest, RouteScope, RoutingOffer,
)


class ModelRouterTest(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 5, tzinfo=UTC)
        self.scope = RouteScope("test", "studyweave", "r1", "gateway-architecture", "design", "high")
        self.primary = Deployment("provider-a", "channel-a", "architecture-a", "rev-1", ExecutionKind.LOCAL)
        self.backup = Deployment("provider-b", "channel-b", "architecture-b", "rev-1", ExecutionKind.LOCAL)
        self.other = Deployment("provider-b", "channel-b", "architecture-c", "rev-1", ExecutionKind.LOCAL)
        self.request = RouteRequest(
            self.scope, "execution-1", "a" * 64, {"tool_call"}, 4_000, 2_000,
            actor_id="actor-1", task_id="task-1", task_revision="r1", allow_fallback=True
        )
        self.policy = RoutePolicy(
            self.scope, "policy-1", {self.primary, self.backup, self.other}, {self.backup}, 8_000, "CNY"
        )
        self.router = ModelRouter()

    def offer(self, deployment, *, quality=9_500, reliability=9_500, cost=10, **changes):
        request = changes.get("request", self.request)
        policy_revision = changes.get("policy_revision", self.policy.revision)
        evidence = Qualification(
            request.scope, deployment, "eval-" + deployment.model_id, self.now - timedelta(hours=1),
            self.now + timedelta(days=1), {"tool_call"}, quality, reliability, 6_000, 2_000
        )
        default = RoutingOffer(
            request, policy_revision, evidence, self.now + timedelta(minutes=5), True, True, True,
            PriceCeiling("quote-" + deployment.model_id, "CNY", cost), 400
        )
        return replace(default, **changes)

    def select(self, *offers, request=None, policy=None):
        return self.router.select(request or self.request, policy or self.policy, offers, self.now)

    def failure(self, code=FailureCode.TIMEOUT, outcome=DispatchOutcome.CONFIRMED_NOT_SENT):
        return AttemptFailure(self.request.execution_id, self.primary, code, outcome, "attempt-receipt")

    def test_quality_and_reliability_precede_cost(self):
        decision = self.select(
            self.offer(self.primary, quality=9_900, reliability=9_000, cost=900),
            self.offer(self.backup, quality=9_900, reliability=9_200, cost=1_000),
            self.offer(self.other, quality=9_800, cost=1),
        )
        self.assertEqual(Reason.QUALITY_FIRST, decision.reason)
        self.assertEqual([self.backup, self.primary, self.other], [row.deployment for row in decision.ranked])
        self.assertEqual("eval-architecture-b", decision.selected.evidence_ref)
        self.assertEqual("quote-architecture-b", decision.selected.price.quote_ref)

    def test_project_and_execution_scope_are_exact(self):
        other_scope = replace(self.scope, project_id="other-project")
        other_request = replace(self.request, scope=other_scope)
        other_policy = RoutePolicy(other_scope, "policy-1", {self.backup}, set(), 8_000, "CNY")
        offers = [
            self.offer(self.primary),
            self.offer(self.backup, request=other_request),
            self.offer(self.other, request=replace(self.request, execution_id="different")),
        ]
        self.assertEqual(self.primary, self.select(*offers).selected.deployment)
        self.assertEqual(self.backup, self.select(*offers, request=other_request, policy=other_policy).selected.deployment)
        self.assertEqual(Reason.POLICY_SCOPE_MISMATCH, self.select(*offers, policy=other_policy).reason)

    def test_payload_change_and_unapproved_external_processing_are_rejected(self):
        external = replace(self.primary, kind=ExecutionKind.EXTERNAL)
        policy = replace(self.policy, allowed_deployments={external}, approved_backups=set())
        offer = self.offer(external)
        decision = self.select(offer, policy=policy)
        self.assertIn((external, Reason.EXTERNAL_PROCESSING_NOT_ALLOWED), decision.excluded)
        approved = replace(self.request, allow_external=True)
        offer = self.offer(external, request=approved)
        self.assertEqual(external, self.select(offer, request=approved, policy=policy).selected.deployment)
        changed = replace(approved, payload_sha256="b" * 64)
        self.assertIsNone(self.select(offer, request=changed, policy=policy).selected)

    def test_offer_cannot_cross_actor_or_task_revision(self):
        offer = self.offer(self.primary)
        for changes in ({"actor_id": "actor-2"}, {"task_id": "task-2"}, {"task_revision": "r2"}):
            with self.subTest(changes=changes):
                self.assertIsNone(self.select(offer, request=replace(self.request, **changes)).selected)

    def test_qualified_local_is_preferred_before_consented_external(self):
        external = replace(self.backup, kind=ExecutionKind.EXTERNAL)
        policy = replace(self.policy, allowed_deployments={self.primary, external}, approved_backups={external})
        request = replace(self.request, allow_external=True)
        decision = self.select(
            self.offer(external, request=request, quality=10_000),
            self.offer(self.primary, request=request, quality=9_000),
            request=request, policy=policy,
        )
        self.assertEqual(self.primary, decision.selected.deployment)
        chosen = self.select(
            self.offer(external, request=request, quality=10_000),
            self.offer(self.primary, request=request, quality=7_999),
            request=request, policy=policy,
        )
        self.assertEqual(external, chosen.selected.deployment)

    def test_malformed_numeric_and_boolean_fields_are_rejected(self):
        offer = self.offer(self.primary)
        for malformed in (True, 1.5, float("inf"), float("nan")):
            with self.subTest(malformed=malformed):
                with self.assertRaises(ValueError):
                    replace(self.request, input_tokens=malformed)
                with self.assertRaises(ValueError):
                    replace(self.policy, min_quality_bps=malformed)
                with self.assertRaises(ValueError):
                    replace(offer.qualification, quality_bps=malformed)
                with self.assertRaises(ValueError):
                    replace(offer.price, micros=malformed)
                with self.assertRaises(ValueError):
                    replace(offer, latency_ms=malformed)
        with self.assertRaises(ValueError):
            replace(self.request, allow_external="false")
        with self.assertRaises(ValueError):
            replace(offer, authorized="false")

    def test_task_kind_and_risk_qualifications_cannot_be_reused(self):
        eligible = self.offer(self.primary)
        for scope in (
            replace(self.scope, task_kind="tests"), replace(self.scope, risk="low"),
            replace(self.scope, stage="review"), replace(self.scope, project_revision="r2"),
        ):
            with self.subTest(scope=scope):
                offer = replace(eligible, qualification=replace(eligible.qualification, scope=scope))
                decision = self.select(offer)
                self.assertIsNone(decision.selected)
                self.assertIn((self.primary, Reason.MISSING_OFFER), decision.excluded)

    def test_gates_preserve_reason_and_do_not_rank_unqualified_models(self):
        good = self.offer(self.primary)
        evidence = good.qualification
        cases = [
            (Reason.NOT_AUTHORIZED, replace(good, authorized=False)),
            (Reason.NOT_AVAILABLE, replace(good, available=False)),
            (Reason.BUDGET_BLOCKED, replace(good, budget_eligible=False)),
            (Reason.PRICE_UNKNOWN, replace(good, price=None)),
            (Reason.CURRENCY_MISMATCH, replace(good, price=replace(good.price, currency="USD"))),
            (Reason.QUALIFICATION_NOT_CURRENT, replace(good, qualification=replace(evidence, expires_at=self.now))),
            (Reason.CAPABILITY_UNVERIFIED, replace(good, qualification=replace(evidence, capabilities=set()))),
            (Reason.QUALITY_BELOW_MINIMUM, replace(good, qualification=replace(evidence, quality_bps=7_999))),
            (Reason.TOKEN_LIMIT, replace(good, qualification=replace(evidence, context_tokens=5_999))),
            (Reason.OFFER_EXPIRED, replace(good, expires_at=self.now)),
        ]
        for reason, offer in cases:
            with self.subTest(reason=reason):
                decision = self.select(offer)
                self.assertIsNone(decision.selected)
                self.assertIn((self.primary, reason), decision.excluded)

    def test_order_is_stable_and_conflicting_offers_fail_closed(self):
        primary, backup = self.offer(self.primary), self.offer(self.backup)
        for offers in [(primary, backup), (backup, primary)]:
            self.assertEqual(self.primary, self.select(*offers).selected.deployment)
        decision = self.select(primary, backup, replace(primary, authorized=False))
        self.assertEqual(self.backup, decision.selected.deployment)
        self.assertIn((self.primary, Reason.CONFLICTING_OFFERS), decision.excluded)

    def test_explicit_selection_preserves_policy_and_task_gates(self):
        manual = replace(self.request, requested_deployment=self.backup)
        denied = self.select(self.offer(self.primary, request=manual), request=manual)
        self.assertEqual(Reason.NO_ELIGIBLE_DEPLOYMENT, denied.reason)
        decision = self.select(
            self.offer(self.primary, request=manual),
            self.offer(self.backup, request=manual, quality=8_000),
            request=manual,
        )
        self.assertEqual(Reason.EXPLICIT_SELECTION, decision.reason)
        self.assertEqual(self.backup, decision.selected.deployment)

    def test_failover_uses_fresh_approved_backup_and_keeps_attempt_evidence(self):
        primary, backup, other = self.offer(self.primary), self.offer(self.backup), self.offer(self.other)
        prior = self.select(primary)
        for code in (FailureCode.TIMEOUT, FailureCode.RATE_LIMIT, FailureCode.QUOTA_EXHAUSTED, FailureCode.UNAVAILABLE):
            with self.subTest(code=code):
                failure = self.failure(code, DispatchOutcome.CONFIRMED_REJECTED)
                decision = self.router.failover(prior, failure, self.policy, [primary, other, backup], self.now)
                self.assertEqual(Reason.APPROVED_BACKUP_SELECTED, decision.reason)
                self.assertEqual(self.backup, decision.selected.deployment)
                self.assertEqual((failure,), decision.failure_history)
                self.assertEqual(prior.request, decision.request)
        last_failure = replace(failure, deployment=self.backup)
        exhausted = self.router.failover(decision, last_failure, self.policy, [primary, other, backup], self.now)
        self.assertEqual(Reason.NO_ELIGIBLE_BACKUP, exhausted.reason)
        self.assertEqual((failure, last_failure), exhausted.failure_history)

    def test_failover_does_not_retry_unknown_or_visible_output(self):
        prior = self.select(self.offer(self.primary))
        for outcome, reason in [
            (DispatchOutcome.UNKNOWN, Reason.AWAIT_RECONCILIATION),
            (DispatchOutcome.OUTPUT_STARTED, Reason.ATTEMPT_NOT_RETRYABLE),
        ]:
            with self.subTest(outcome=outcome):
                failure = self.failure(outcome=outcome)
                decision = self.router.failover(prior, failure, self.policy, [self.offer(self.backup)], self.now)
                self.assertEqual(reason, decision.reason)
                self.assertIsNone(decision.selected)

    def test_failover_revalidates_qualification_price_budget_and_policy(self):
        prior = self.select(self.offer(self.primary))
        failure = self.failure()
        blocked = self.offer(self.backup, budget_eligible=False)
        decision = self.router.failover(prior, failure, self.policy, [blocked], self.now)
        self.assertEqual(Reason.NO_ELIGIBLE_BACKUP, decision.reason)
        self.assertIn((self.backup, Reason.BUDGET_BLOCKED), decision.excluded)
        revised = replace(self.policy, revision="policy-2")
        decision = self.router.failover(prior, failure, revised, [self.offer(self.backup)], self.now)
        self.assertEqual(Reason.POLICY_CHANGED, decision.reason)

    def test_failover_requires_authorization_and_matching_attempt_identity(self):
        request = replace(self.request, allow_fallback=False)
        prior = self.select(self.offer(self.primary, request=request), request=request)
        decision = self.router.failover(prior, self.failure(), self.policy, [], self.now)
        self.assertEqual(Reason.FALLBACK_NOT_AUTHORIZED, decision.reason)
        mismatch = replace(self.failure(), execution_id="different")
        with self.assertRaises(ValueError):
            self.router.failover(prior, mismatch, self.policy, [], self.now)


if __name__ == "__main__":
    unittest.main()
