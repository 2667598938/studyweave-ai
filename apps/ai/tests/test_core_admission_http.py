import json
import unittest
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from unittest.mock import patch

from studyweave_ai.chat_stream import ChatStreamEvidence
from studyweave_ai.chat_usage import ChatTextCounters, ChatUsageEvidence
from studyweave_ai.core_admission_http import LoopbackCoreAdmission, dispatch_digest
from studyweave_ai.gateway_request import AttemptEvidence, AttemptProposal, AttemptStatus, CoreEvidenceReceipt, SendDenied, SendPermit
from studyweave_ai.routing import Candidate, Deployment, ExecutionKind, PriceCeiling, Reason, RouteDecision, RouteRequest, RouteScope


_NOW = datetime(2026, 12, 5, tzinfo=UTC)
_KEY = "isolated_gateway_service_key_0123456789"


def _proposal():
    request = RouteRequest(RouteScope("test", "project", "r1", "chat", "inference", "low"),
                           "execution", "a" * 64, {"text"}, 100, 25, actor_id="fixture-work")
    deployment = Deployment("provider", "channel", "model", "r1", ExecutionKind.LOCAL)
    candidate = Candidate(deployment, "qualification", PriceCeiling("quote", "CNY", 100),
                          9000, 9000, 1, _NOW + timedelta(minutes=1))
    return AttemptProposal("attempt", RouteDecision(request, "r1", Reason.QUALITY_FIRST, (candidate,)),
                           "adapter", "normalizer", "b" * 64)


class HttpAdmissionTest(unittest.TestCase):
    def test_claim_binds_hashes_and_exact_echo_over_loopback(self):
        proposal = _proposal()
        port = LoopbackCoreAdmission(18082, _KEY, lambda _: "permit")
        with patch("studyweave_ai.core_admission_http.HTTPConnection") as connection:
            wire = connection.return_value
            response = wire.getresponse.return_value
            response.status = 200
            response.read.return_value = b'{"decision":"SEND_STARTED","permit_ref":"permit","attempt_id":"attempt"}'
            self.assertEqual(SendPermit("permit", proposal), port.consume_send_permit(proposal, _NOW))
            connection.assert_called_once_with("127.0.0.1", 18082, timeout=5)
            method, path, body, headers = wire.request.call_args.args
            self.assertEqual(("POST", "/internal/model-dispatch/permits/permit/claim"), (method, path))
            self.assertEqual(f"Bearer {_KEY}", headers["Authorization"])
            self.assertEqual({
                "execution_id": "execution", "attempt_id": "attempt", "actor_id": "fixture-work",
                "environment": "test", "canonical_payload_sha256": "a" * 64, "wire_payload_sha256": "b" * 64,
                "dispatch_sha256": dispatch_digest(proposal), "provider_model": "model", "normalizer_revision": "normalizer",
            }, json.loads(body))

    def test_replay_mismatched_echo_and_lost_reply_never_issue_a_new_grant(self):
        proposal = _proposal()
        port = LoopbackCoreAdmission(18082, _KEY, lambda _: "permit")
        with patch("studyweave_ai.core_admission_http.HTTPConnection") as connection:
            wire = connection.return_value
            response = wire.getresponse.return_value
            response.status = 409
            response.read.return_value = b'{"decision":"ALREADY_CONSUMED"}'
            self.assertEqual(SendDenied("already_consumed"), port.consume_send_permit(proposal, _NOW))
            response.status = 200
            response.read.return_value = b'{"decision":"SEND_STARTED","permit_ref":"permit","attempt_id":"other"}'
            with self.assertRaises(OSError):
                port.consume_send_permit(proposal, _NOW)
            wire.getresponse.side_effect = TimeoutError()
            with self.assertRaises(TimeoutError):
                port.consume_send_permit(proposal, _NOW)
            self.assertEqual(3, wire.request.call_count)

    def test_digest_changes_for_wire_scope_or_qualification_but_not_attempt(self):
        proposal = _proposal()
        baseline = dispatch_digest(proposal)
        self.assertEqual(baseline, dispatch_digest(replace(proposal, attempt_id="later")))
        self.assertNotEqual(baseline, dispatch_digest(replace(proposal, wire_payload_sha256="c" * 64)))
        changed_request = replace(proposal.route.request, scope=replace(proposal.route.request.scope, stage="review"))
        self.assertNotEqual(baseline, dispatch_digest(replace(proposal, route=replace(proposal.route, request=changed_request))))
        changed_candidate = replace(proposal.route.selected, evidence_ref="new-qualification")
        self.assertNotEqual(baseline, dispatch_digest(replace(proposal, route=replace(proposal.route, ranked=(changed_candidate,)))))

    def test_usage_requires_a_cost_receipt_bound_to_the_original_attempt(self):
        proposal = _proposal()
        evidence = AttemptEvidence(
            SendPermit("permit", proposal), "opaque provider/id with spaces", AttemptStatus.USAGE_RECORDED,
            ChatStreamEvidence("upstream-response", "stop", ChatUsageEvidence("normalizer", ChatTextCounters(2, 3, 4, 1)), None),
        )
        port = LoopbackCoreAdmission(18082, _KEY, lambda _: "permit")
        with patch("studyweave_ai.core_admission_http.HTTPConnection") as connection:
            wire = connection.return_value
            response = wire.getresponse.return_value
            receipt = {"permit_ref": "permit", "attempt_id": "attempt", "currency": "CNY",
                       "user_charge_state": "NOT_REQUIRED"}
            response.status = 200
            response.read.return_value = json.dumps({**receipt, "decision": "SETTLED", "actual_cost": "0.70000000"}).encode()
            self.assertTrue(port.record_attempt(evidence))
            _, path, body, _ = wire.request.call_args.args
            self.assertEqual("/internal/billing/usage-evidence", path)
            sent = json.loads(body)
            self.assertEqual({"uncached_input": 2, "cached_input": 3, "output": 4, "reasoning_in_output": 1}, sent["counters"])
            self.assertNotIn("actual_cost", sent)
            self.assertRegex(sent["provider_request_ref"], r"^sha256:[0-9a-f]{64}$")
            self.assertEqual(dispatch_digest(proposal), sent["dispatch_sha256"])

            response.read.return_value = json.dumps({
                **receipt, "decision": "SETTLED", "actual_cost": "0.70000000", "user_charge_state": "HELD",
            }).encode()
            self.assertFalse(port.record_attempt(evidence))

            response.read.return_value = json.dumps({
                **receipt, "decision": "SETTLED", "actual_cost": "0.70000000", "user_charge_state": "SETTLED",
                "user_charged_yc": "3", "user_quality_outcome": "VERIFIED_DELIVERY",
            }).encode()
            self.assertTrue(port.record_attempt(evidence))
            response.read.return_value = json.dumps({
                **receipt, "decision": "SETTLED", "actual_cost": "0.70000000", "user_charge_state": "SETTLED",
                "user_charged_yc": "0", "user_quality_outcome": "PLATFORM_NO_USABLE_RESULT",
            }).encode()
            self.assertIs(CoreEvidenceReceipt.FINAL_WITHOUT_DELIVERY, port.record_attempt(evidence))

            response.status = 202
            response.read.return_value = json.dumps({**receipt, "decision": "AWAIT_RECONCILIATION", "actual_cost": None}).encode()
            self.assertFalse(port.record_attempt(evidence))
            response.status = 200
            response.read.return_value = json.dumps({
                **receipt, "decision": "SETTLED", "actual_cost": "0.70000000", "attempt_id": "wrong",
            }).encode()
            with self.assertRaises(OSError):
                port.record_attempt(evidence)
            response.status = 409
            response.read.return_value = b'{"decision":"EVIDENCE_CONFLICT"}'
            with self.assertRaises(ValueError):
                port.record_attempt(evidence)
