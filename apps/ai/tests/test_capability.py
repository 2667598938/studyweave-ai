import unittest
from dataclasses import replace
from datetime import UTC, datetime, timedelta

from studyweave_ai.capability import (
    CapabilityEvidence, CapabilityRegistry, CapabilityState, EvidenceSource, Observation,
)
from studyweave_ai.routing import Deployment, ExecutionKind


class CapabilityRegistryTest(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 5, tzinfo=UTC)
        self.deployment = Deployment("provider", "channel", "actual-model", "r1", ExecutionKind.EXTERNAL)
        self.reference = CapabilityEvidence(
            "test", self.deployment, "tool_call", EvidenceSource.REAL_API_TEST, Observation.PASS, "real-ref",
            self.now - timedelta(hours=1), self.now + timedelta(hours=1)
        )

    def result(self, records, deployment=None):
        return CapabilityRegistry(records).assess("test", deployment or self.deployment, {"tool_call"}, self.now)[0]

    def test_declarations_and_fixture_tests_alone_do_not_verify_models(self):
        for source in (EvidenceSource.PROVIDER_DECLARATION, EvidenceSource.API_METADATA, EvidenceSource.SYNTHETIC_TEST):
            with self.subTest(source=source):
                result = self.result([replace(self.reference, source=source)])
                self.assertEqual(CapabilityState.REPORTED_ONLY, result.state)

    def test_verifies_exact_deployment_and_only_current_evidence(self):
        self.assertEqual(CapabilityState.VERIFIED, self.result([self.reference]).state)
        for record in (
            replace(self.reference, environment="prod"),
            replace(self.reference, deployment=replace(self.deployment, revision="r2")),
            replace(self.reference, expires_at=self.now),
            replace(self.reference, observed_at=self.now + timedelta(minutes=1)),
        ):
            self.assertEqual(CapabilityState.UNKNOWN, self.result([record]).state)

    def test_new_actual_unknown_or_failure_overrides_an_older_pass(self):
        for observation, state in (
            (Observation.FAIL, CapabilityState.FAILED),
            (Observation.UNKNOWN, CapabilityState.UNKNOWN),
        ):
            latest = replace(self.reference, source=EvidenceSource.PRODUCTION_OBSERVATION,
                             observation=observation, observed_at=self.now, evidence_ref="latest-ref")
            result = self.result([self.reference, latest])
            self.assertEqual(state, result.state)
            self.assertEqual(("latest-ref",), result.evidence_refs)

    def test_same_timestamp_conflict_and_evidence_reference_reuse_are_rejected(self):
        failed = replace(self.reference, observation=Observation.FAIL, evidence_ref="failed-ref")
        self.assertEqual(CapabilityState.CONFLICT, self.result([failed, self.reference]).state)
        self.assertEqual(CapabilityState.VERIFIED, self.result([self.reference, self.reference]).state)
        with self.assertRaises(ValueError):
            self.result([self.reference, replace(failed, evidence_ref=self.reference.evidence_ref)])


if __name__ == "__main__":
    unittest.main()
