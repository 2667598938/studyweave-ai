from dataclasses import FrozenInstanceError
import unittest

from studyweave_ai.project_context import (
    ContextEvidence,
    EvidenceScope,
    PrivateEvidenceGrant,
    ProjectAccess,
    ProjectContextResolver,
    ProjectProfile,
    ProjectReference,
    ProjectResolution,
    ProjectScope,
    ReferenceKind,
    ResolutionStatus,
    TaskScope,
)


class ProjectContextResolverTests(unittest.TestCase):
    def setUp(self) -> None:
        self.study = ProjectProfile(
            ProjectScope("test", "study", "p3"),
            "StudyWeave",
            "https://example.test/team/studyweave",
            ("Vue 3", "FastAPI"),
            ("研时", "Team"),
            ("team/studyweave",),
        )
        self.data = ProjectProfile(
            ProjectScope("test", "data", "p7"),
            "StudyWeave Data",
            "https://example.test/team/data",
            ("Python", "DuckDB"),
            ("数据项目", "Team"),
        )
        self.prod_study = ProjectProfile(
            ProjectScope("prod", "study", "p4"),
            "Production StudyWeave",
            "https://example.test/team/prod-studyweave",
            ("Production runtime",),
        )
        self.access = ProjectAccess("test", {"study", "data"}, actor_id="actor-1")
        self.resolver = ProjectContextResolver((self.study, self.data, self.prod_study))

    def test_two_projects_resolve_their_own_exact_profile_and_stack(self) -> None:
        study = self.resolver.resolve(self.access, request_text="请更新 [[alias:研时]] 的接口")
        data = self.resolver.resolve(self.access, request_text="请更新 [[repo:https://example.test/team/data]] 的接口")
        self.assertEqual(study, ProjectResolution(ResolutionStatus.RESOLVED, self.study))
        self.assertEqual(data, ProjectResolution(ResolutionStatus.RESOLVED, self.data))
        self.assertEqual(study.profile.technology_stack, ("Vue 3", "FastAPI"))
        self.assertEqual(data.profile.technology_stack, ("Python", "DuckDB"))

    def test_accepts_complete_registered_references(self) -> None:
        for reference in ("study", "StudyWeave", "研时", "team/studyweave", self.study.repository_url):
            with self.subTest(reference=reference):
                result = self.resolver.resolve(self.access, request_text=reference)
                self.assertEqual(result.profile, self.study)

    def test_overlapping_names_and_prefixes_do_not_guess_the_target(self) -> None:
        result = self.resolver.resolve(self.access, request_text="StudyWeave Data")
        self.assertEqual(result.profile, self.data)
        for text in ("StudyWeave Dat", "请在 StudyWeave Data 修复同步", "studyweave"):
            with self.subTest(text=text):
                self.assertEqual(
                    self.resolver.resolve(self.access, request_text=text),
                    ProjectResolution(ResolutionStatus.REFERENCE_REQUIRED),
                )

    def test_alias_ambiguity_requires_a_disambiguating_reference(self) -> None:
        ambiguous = self.resolver.resolve(self.access, request_text="[[alias:Team]]")
        exact = self.resolver.resolve(self.access, request_text="[[alias:Team]] [[id:data]]")
        self.assertEqual(ambiguous, ProjectResolution(ResolutionStatus.AMBIGUOUS))
        self.assertEqual(exact.profile, self.data)

    def test_conflicting_authorized_references_are_refused(self) -> None:
        explicit = (ProjectReference(ReferenceKind.ID, "study"),)
        for request in ("[[id:data]]", "[[repo:https://example.test/team/data]]", "StudyWeave Data"):
            with self.subTest(request=request):
                result = self.resolver.resolve(self.access, references=explicit, request_text=request)
                self.assertEqual(result, ProjectResolution(ResolutionStatus.CONFLICTING_REFERENCES))

    def test_bad_reference_never_falls_back_to_an_authorized_reference(self) -> None:
        for request in ("[[id:study]] [[repo:missing", "[[id:study]] [[id: ]]", "[[id:study]] [[branch:main]]"):
            with self.subTest(request=request):
                self.assertEqual(
                    self.resolver.resolve(self.access, request_text=request),
                    ProjectResolution(ResolutionStatus.INVALID_REFERENCE),
                )

    def test_unauthorized_wrong_environment_and_unknown_references_conceal_metadata(self) -> None:
        access = ProjectAccess("test", {"study"}, actor_id="actor-1")
        hidden = "https://example.test/team/data"
        wrong_environment = self.prod_study.repository_url
        absent = "https://example.test/team/absent"
        expected = ProjectResolution(ResolutionStatus.UNAVAILABLE)
        for url in (hidden, wrong_environment, absent):
            with self.subTest(url=url):
                result = self.resolver.resolve(access, request_text=f"[[id:study]] [[repo:{url}]]")
                self.assertEqual(result, expected)
        for text in ("StudyWeave Data", "Unknown Project", "Production StudyWeave"):
            with self.subTest(text=text):
                self.assertEqual(
                    self.resolver.resolve(access, request_text=text),
                    ProjectResolution(ResolutionStatus.REFERENCE_REQUIRED),
                )

    def test_same_project_id_cannot_cross_environment(self) -> None:
        test = self.resolver.resolve(self.access, request_text="[[id:study]]")
        prod = self.resolver.resolve(ProjectAccess("prod", {"study"}, actor_id="actor-1"),
                                     request_text="[[id:study]]")
        self.assertEqual(test.profile, self.study)
        self.assertEqual(prod.profile, self.prod_study)
        missing_access = self.resolver.resolve(ProjectAccess("test", set(), actor_id="actor-1"),
                                               request_text="[[id:study]]")
        self.assertEqual(missing_access.status, ResolutionStatus.UNAVAILABLE)

    def test_evidence_is_current_and_filtered_by_project_environment_and_task(self) -> None:
        task = TaskScope(self.study.scope, "work-item", "r2")
        old_task = TaskScope(self.study.scope, "work-item", "r1")
        other_task = TaskScope(self.study.scope, "other-work", "r2")
        public = ContextEvidence("public", "v1", EvidenceScope.GLOBAL_PUBLIC, "test")
        rules = ContextEvidence("rules", "v4", EvidenceScope.PROJECT, "test", self.study.scope)
        current = ContextEvidence("current", "v3", EvidenceScope.TASK, "test", self.study.scope, task)
        inactive = ContextEvidence("rules", "v3", EvidenceScope.PROJECT, "test", self.study.scope, active=False)
        old_profile = ContextEvidence("old-profile", "v1", EvidenceScope.PROJECT, "test", ProjectScope("test", "study", "p2"))
        other_project = ContextEvidence("data-rules", "v1", EvidenceScope.PROJECT, "test", self.data.scope)
        prod_public = ContextEvidence("prod-public", "v1", EvidenceScope.GLOBAL_PUBLIC, "prod")
        old_task_source = ContextEvidence("current", "v2", EvidenceScope.TASK, "test", self.study.scope, old_task)
        other_task_source = ContextEvidence("other-task", "v1", EvidenceScope.TASK, "test", self.study.scope, other_task)
        resolver = ProjectContextResolver(
            (self.study, self.data, self.prod_study),
            (current, old_profile, old_task_source, prod_public, inactive, rules, other_project, other_task_source, public),
        )
        access = ProjectAccess("test", {"study", "data"}, task=task, actor_id="actor-1")
        study = resolver.resolve(access, request_text="[[id:study]]")
        data = resolver.resolve(access, request_text="[[id:data]]")
        self.assertEqual(study.evidence, (public, rules, current))
        self.assertEqual(data.evidence, (public, other_project))
        self.assertEqual(resolver.resolve(self.access, request_text="[[id:study]]").evidence, (public, rules))

    def test_private_evidence_requires_the_exact_project_and_evidence_version_grant(self) -> None:
        private = ContextEvidence("secret-ref", "v2", EvidenceScope.PROJECT_PRIVATE, "test", self.study.scope)
        resolver = ProjectContextResolver((self.study, self.data), (private,))
        self.assertEqual(resolver.resolve(self.access, request_text="[[id:study]]").evidence, ())
        for grant in (
            PrivateEvidenceGrant(self.study.scope, "secret-ref", "v1"),
            PrivateEvidenceGrant(self.data.scope, "secret-ref", "v2"),
            PrivateEvidenceGrant(ProjectScope("test", "study", "p2"), "secret-ref", "v2"),
        ):
            with self.subTest(grant=grant):
                access = ProjectAccess("test", {"study", "data"}, {grant}, actor_id="actor-1")
                self.assertEqual(resolver.resolve(access, request_text="[[id:study]]").evidence, ())
        grant = PrivateEvidenceGrant(self.study.scope, "secret-ref", "v2")
        access = ProjectAccess("test", {"study"}, {grant}, actor_id="actor-1")
        self.assertEqual(resolver.resolve(access, request_text="[[id:study]]").evidence, (private,))

    def test_copies_inputs_and_freezes_the_resolved_snapshot(self) -> None:
        aliases = ["initial"]
        profiles = [ProjectProfile(self.study.scope, self.study.name, self.study.repository_url, ["FastAPI"], aliases)]
        allowed = {"study"}
        resolver = ProjectContextResolver(profiles)
        access = ProjectAccess("test", allowed, actor_id="actor-1")
        aliases.append("unregistered")
        allowed.clear()
        profiles.clear()
        result = resolver.resolve(access, request_text="initial")
        self.assertEqual(result.profile.technology_stack, ("FastAPI",))
        self.assertEqual(result.profile.aliases, ("initial",))
        self.assertEqual(resolver.resolve(access, request_text="unregistered").status, ResolutionStatus.REFERENCE_REQUIRED)
        with self.assertRaises(FrozenInstanceError):
            result.profile.name = "changed"

    def test_registry_refuses_duplicate_current_project_or_evidence_versions(self) -> None:
        with self.assertRaisesRegex(ValueError, "one current profile"):
            ProjectContextResolver((self.study, self.study))
        v1 = ContextEvidence("rules", "v1", EvidenceScope.PROJECT, "test", self.study.scope)
        v2 = ContextEvidence("rules", "v2", EvidenceScope.PROJECT, "test", self.study.scope)
        with self.assertRaisesRegex(ValueError, "one current version"):
            ProjectContextResolver((self.study,), (v1, v2))

    def test_task_evidence_cannot_be_mislabeled_as_public_or_attached_to_another_project(self) -> None:
        task = TaskScope(self.data.scope, "work", "r1")
        with self.assertRaisesRegex(ValueError, "public evidence"):
            ContextEvidence("private", "v1", EvidenceScope.GLOBAL_PUBLIC, "test", task=task)
        with self.assertRaisesRegex(ValueError, "same project revision"):
            ContextEvidence("private", "v1", EvidenceScope.TASK, "test", self.study.scope, task)


if __name__ == "__main__":
    unittest.main()
