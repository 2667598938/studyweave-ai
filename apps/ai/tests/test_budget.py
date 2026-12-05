import unittest
from dataclasses import replace
from datetime import UTC, datetime, timedelta, timezone

from studyweave_ai.budget import (
    C5_MODEL_USAGE, MICROS_PER_YUAN, BudgetLimit, BudgetReason, BudgetScope, BudgetSnapshot,
    C5BudgetEvaluator, Dimension, Period,
)
from studyweave_ai.routing import (
    Deployment, ExecutionKind, ModelRouter, PriceCeiling, Qualification, Reason, RoutePolicy, RouteRequest,
    RouteScope, RoutingOffer,
)


class BudgetEvaluatorTest(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 4, 17, tzinfo=UTC)
        self.day_start = self.now - timedelta(hours=1)
        self.expires = self.now + timedelta(minutes=10)
        self.project_scope = RouteScope("test", "studyweave", "r1", "gateway", "design", "high")
        self.deployment = Deployment("provider-a", "channel-a", "model-a", "revision-a", ExecutionKind.LOCAL)
        self.request = RouteRequest(
            self.project_scope, "execution-1", "a" * 64, frozenset({"code"}), 100, 100,
            actor_id="actor-1", task_id="task-1", task_revision="task-r1"
        )
        self.offer = RoutingOffer(
            self.request, "route-r1",
            Qualification(
                self.project_scope, self.deployment, "eval-ref", self.day_start, self.expires,
                {"code"}, 9_000, 9_000, 1_000, 200
            ),
            self.expires, True, True, True, PriceCeiling("quote-a", "CNY", 2 * MICROS_PER_YUAN), 100
        )

    def snapshot(self, limit=C5_MODEL_USAGE, *, spent=0, held=0, key="lifetime", **changes):
        return replace(BudgetSnapshot(
            limit.scope, limit.period, key, limit.currency, self.day_start, self.expires,
            None if spent is None else spent * MICROS_PER_YUAN,
            None if held is None else held * MICROS_PER_YUAN,
        ), **changes)

    def test_c5_cap_and_warning_apply_across_projects(self):
        evaluator = C5BudgetEvaluator()
        for spent, reason, allowed in [
            (237, BudgetReason.WITHIN_LIMIT, True),
            (238, BudgetReason.WARNING, True),
            (298, BudgetReason.WARNING, True),
            (299, BudgetReason.LIMIT_EXCEEDED, False),
        ]:
            with self.subTest(spent=spent):
                offer, result = evaluator.check_offer(self.offer, [self.snapshot(spent=spent)], self.now)
                self.assertEqual(reason, result.checks[0].reason)
                self.assertEqual((spent + 2) * MICROS_PER_YUAN, result.checks[0].projected_micros)
                self.assertEqual(allowed, offer.budget_eligible)
        self.assertIsNone(C5_MODEL_USAGE.scope.project_id)
        with self.assertRaises(ValueError):
            C5BudgetEvaluator([replace(C5_MODEL_USAGE, cap_micros=600 * MICROS_PER_YUAN)])

    def test_project_task_model_provider_caps_are_independent(self):
        project = BudgetLimit(BudgetScope(Dimension.PROJECT, "test", "studyweave"), Period.DAY,
                              "CNY", 20 * MICROS_PER_YUAN)
        task = BudgetLimit(BudgetScope(Dimension.TASK, "test", "studyweave", "task-1"), Period.LIFETIME,
                           "CNY", 3 * MICROS_PER_YUAN)
        model = BudgetLimit(BudgetScope(Dimension.MODEL, "test", provider_id="provider-a", model_id="model-a"),
                            Period.MONTH, "CNY", 15 * MICROS_PER_YUAN)
        provider = BudgetLimit(BudgetScope(Dimension.PROVIDER, "test", provider_id="provider-a"), Period.MONTH,
                               "CNY", 40 * MICROS_PER_YUAN)
        unrelated = replace(project, scope=replace(project.scope, project_id="another"))
        evaluator = C5BudgetEvaluator([project, task, model, provider, unrelated],
                                      window_timezone=timezone(timedelta(hours=8)))
        snapshots = [self.snapshot(), self.snapshot(project, spent=18, key="2026-12-05"),
                     self.snapshot(task, held=2), self.snapshot(model, spent=10, key="2026-12"),
                     self.snapshot(provider, spent=30, key="2026-12")]
        checked, result = evaluator.check_offer(self.offer, snapshots, self.now)
        self.assertFalse(result.allowed)
        self.assertFalse(checked.budget_eligible)
        self.assertEqual([Dimension.C5, Dimension.PROJECT, Dimension.TASK, Dimension.MODEL, Dimension.PROVIDER],
                         [check.limit.scope.dimension for check in result.checks])
        self.assertEqual(BudgetReason.LIMIT_EXCEEDED, result.checks[2].reason)
        self.assertEqual(20 * MICROS_PER_YUAN, result.checks[1].projected_micros)
        snapshots[2] = self.snapshot(task, held=1)
        self.assertTrue(evaluator.check_offer(self.offer, snapshots, self.now)[0].budget_eligible)

    def test_old_window_and_other_project_cannot_satisfy_snapshot(self):
        project = BudgetLimit(BudgetScope(Dimension.PROJECT, "test", "studyweave"),
                              Period.DAY, "CNY", 20 * MICROS_PER_YUAN)
        evaluator = C5BudgetEvaluator([project])
        snapshots = [self.snapshot(), self.snapshot(project, key="2026-12-03"),
                     self.snapshot(project, key="2026-12-04", scope=replace(project.scope, project_id="another"))]
        _, result = evaluator.check_offer(self.offer, snapshots, self.now)
        self.assertEqual(BudgetReason.SNAPSHOT_NOT_CURRENT, result.checks[1].reason)

    def test_missing_stale_unknown_and_currency_mismatch_fail_closed(self):
        evaluator = C5BudgetEvaluator()
        for snapshots, reason in [
            ([], BudgetReason.SNAPSHOT_NOT_CURRENT),
            ([self.snapshot(expires_at=self.now)], BudgetReason.SNAPSHOT_NOT_CURRENT),
            ([self.snapshot(currency="USD")], BudgetReason.CURRENCY_MISMATCH),
            ([self.snapshot(spent=None)], BudgetReason.COST_UNBOUNDED),
            ([self.snapshot(held=None)], BudgetReason.COST_UNBOUNDED),
            ([self.snapshot(unbounded_pending=True)], BudgetReason.COST_UNBOUNDED),
            ([self.snapshot(), self.snapshot(held=1)], BudgetReason.SNAPSHOT_CONFLICT),
        ]:
            with self.subTest(reason=reason, snapshots=snapshots):
                checked, result = evaluator.check_offer(self.offer, snapshots, self.now)
                self.assertEqual(reason, result.checks[0].reason)
                self.assertIsNone(result.checks[0].projected_micros)
                self.assertFalse(checked.budget_eligible)

    def test_router_obeys_budget_result_and_existing_core_denial(self):
        evaluator = C5BudgetEvaluator()
        blocked = replace(self.offer, budget_eligible=False)
        checked, result = evaluator.check_offer(blocked, [self.snapshot()], self.now)
        self.assertTrue(result.allowed)
        self.assertFalse(checked.budget_eligible)
        policy = RoutePolicy(self.project_scope, "route-r1", {self.deployment}, set(), 8_000, "CNY")
        checked, _ = evaluator.check_offer(self.offer, [self.snapshot(spent=299)], self.now)
        decision = ModelRouter().select(self.request, policy, [checked], self.now)
        self.assertIsNone(decision.selected)
        self.assertEqual(((self.deployment, Reason.BUDGET_BLOCKED),), decision.excluded)

    def test_checked_offer_expires_at_snapshot_or_calendar_boundary(self):
        policy = RoutePolicy(self.project_scope, "route-r1", {self.deployment}, set(), 8_000, "CNY")
        shortly = self.now + timedelta(minutes=1)
        checked, result = C5BudgetEvaluator().check_offer(
            self.offer, [self.snapshot(expires_at=shortly)], self.now
        )
        self.assertTrue(result.allowed)
        self.assertEqual(shortly, checked.expires_at)
        decision = ModelRouter().select(self.request, policy, [checked], shortly)
        self.assertEqual(((self.deployment, Reason.OFFER_EXPIRED),), decision.excluded)

        window_timezone = timezone(timedelta(hours=6, minutes=58))
        project = BudgetLimit(BudgetScope(Dimension.PROJECT, "test", "studyweave"), Period.DAY,
                              "CNY", 20 * MICROS_PER_YUAN)
        checked, result = C5BudgetEvaluator([project], window_timezone=window_timezone).check_offer(
            self.offer, [self.snapshot(), self.snapshot(project, key="2026-12-04")], self.now
        )
        self.assertTrue(result.allowed)
        self.assertEqual(self.now + timedelta(minutes=2), checked.expires_at)


if __name__ == "__main__":
    unittest.main()
