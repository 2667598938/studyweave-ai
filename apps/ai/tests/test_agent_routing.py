import unittest
from dataclasses import replace
from datetime import UTC, datetime, timedelta

from studyweave_ai.agent_routing import AgentStage, AgentTaskRouter
from studyweave_ai.project_context import (
    ProjectAccess, ProjectContextResolver, ProjectProfile, ProjectScope, ResolutionStatus, TaskScope,
)
from studyweave_ai.routing import Deployment, ExecutionKind, PriceCeiling, Qualification, RoutePolicy, RoutingOffer


class AgentTaskRouterTest(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 5, tzinfo=UTC)
        self.studyweave = ProjectScope("test", "studyweave", "profile-7")
        self.analytics = ProjectScope("test", "analytics", "profile-1")
        self.access = ProjectAccess("test", {"studyweave", "analytics"}, actor_id="actor-1")
        self.stage = AgentStage(
            task_id="task-1", task_revision="task-r1", execution_id="execution-1", payload_sha256="a" * 64,
            task_kind="gateway", stage="design", risk="high",
            required_capabilities=frozenset({"code"}), input_tokens=200, max_output_tokens=100
        )
        self.loaded = []
        self.router = AgentTaskRouter(ProjectContextResolver((
            ProjectProfile(self.studyweave, "StudyWeave", "https://example.invalid/studyweave", ("Vue", "Python")),
            ProjectProfile(self.analytics, "Analytics", "https://example.invalid/analytics", ("R", "SQL")),
        )), self.load_policy)

    def load_policy(self, request):
        self.loaded.append(request)
        scope = request.scope
        model = Deployment("local", "worker", f"{scope.project_id}-{scope.stage}", "v1", ExecutionKind.LOCAL)
        expires = self.now + timedelta(minutes=1)
        policy = RoutePolicy(scope, "route-r1", {model}, set(), 8_000, "CNY")
        evidence = Qualification(
            scope, model, "quality-ref", self.now, expires, {"code"}, 9_000, 9_500, 1_000, 500
        )
        return policy, [RoutingOffer(
            request, policy.revision, evidence, expires, True, True, True,
            PriceCeiling("quote-ref", "CNY", 100), 100
        )]

    def test_resolves_separate_project_profiles_and_stage_policies(self):
        study_access = replace(self.access, task=TaskScope(self.studyweave, "task-1", "task-r1"))
        analytics_access = replace(self.access, task=TaskScope(self.analytics, "task-1", "task-r1"))
        design = self.router.plan(study_access, self.stage, self.now, request_text="Design [[id:studyweave]]")
        review = self.router.plan(
            study_access, replace(self.stage, execution_id="execution-2", stage="review"), self.now,
            request_text="Review [[id:studyweave]]"
        )
        analytics = self.router.plan(
            analytics_access, replace(self.stage, execution_id="execution-3"), self.now, request_text="Analytics"
        )
        self.assertEqual(("Vue", "Python"), design.project.profile.technology_stack)
        self.assertEqual(("R", "SQL"), analytics.project.profile.technology_stack)
        self.assertEqual("studyweave-design", design.route.selected.deployment.model_id)
        self.assertEqual("studyweave-review", review.route.selected.deployment.model_id)
        self.assertEqual("analytics-design", analytics.route.selected.deployment.model_id)
        self.assertEqual("profile-7", self.loaded[0].scope.project_revision)

    def test_unavailable_or_conflicting_project_never_loads_model_policy(self):
        restricted = ProjectAccess("test", {"studyweave"}, actor_id="actor-1")
        unknown = self.router.plan(restricted, self.stage, self.now, request_text="Analyze [[id:analytics]]")
        self.assertEqual(ResolutionStatus.UNAVAILABLE, unknown.project.status)
        self.assertIsNone(unknown.route)
        no_task = self.router.plan(self.access, self.stage, self.now, request_text="StudyWeave")
        self.assertEqual(ResolutionStatus.TASK_AUTHORIZATION_REQUIRED, no_task.project.status)
        task_scoped = replace(self.access, task=TaskScope(self.studyweave, "task-1", "task-r1"))
        conflict = self.router.plan(task_scoped, self.stage, self.now, request_text="[[id:analytics]]")
        self.assertEqual(ResolutionStatus.CONFLICTING_REFERENCES, conflict.project.status)
        self.assertIsNone(conflict.project.profile)
        conflict = self.router.plan(task_scoped, replace(self.stage, task_id="task-2"), self.now,
                                    request_text="StudyWeave")
        self.assertEqual(ResolutionStatus.CONFLICTING_REFERENCES, conflict.project.status)
        stale = self.router.plan(task_scoped, replace(self.stage, task_revision="old"), self.now,
                                 request_text="StudyWeave")
        self.assertEqual(ResolutionStatus.CONFLICTING_REFERENCES, stale.project.status)
        self.assertEqual([], self.loaded)


if __name__ == "__main__":
    unittest.main()
