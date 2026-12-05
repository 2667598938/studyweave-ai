import unittest
from contextlib import contextmanager, nullcontext
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from unittest.mock import Mock

from studyweave_ai.chat_usage import CacheReadMode, ChatTextUsageProfile
from studyweave_ai.gateway_request import (
    AttemptStatus, CoreSendAuthority, ChatTextTransport, GatewayRequestEngine, PreparedTextStream,
    ProviderStream, SendDenied, SendPermit,
)
from studyweave_ai.routing import (
    Deployment, ExecutionKind, ModelRouter, PriceCeiling, Qualification, RoutePolicy, RouteRequest,
    RouteScope, RoutingOffer,
)


class GatewayRequestEngineTest(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 5, tzinfo=UTC)
        self.scope = RouteScope("test", "studyweave", "profile-1", "gateway", "inference", "high")
        self.canonical = b'{"text":"fixture"}'
        self.wire = b'{"model":"model-1","stream":true}'
        self.deployment = Deployment("provider-test", "channel-test", "model-1", "r1", ExecutionKind.EXTERNAL)
        self.request = RouteRequest(
            self.scope, "execution-1", sha256(self.canonical).hexdigest(), {"text"}, 20, 80,
            actor_id="service-1", allow_external=True,
        )
        self.policy = RoutePolicy(self.scope, "r1", {self.deployment}, set(), 8_000, "CNY")
        self.expires = self.now + timedelta(minutes=1)
        self.offer = RoutingOffer(
            self.request, "r1",
            Qualification(self.scope, self.deployment, "quality-ref", self.now, self.expires,
                          {"text"}, 9_000, 9_000, 2_000, 100),
            self.expires, True, True, True, PriceCeiling("quote-ref", "CNY", 150), 100
        )
        self.router = ModelRouter()
        self.api = Mock(spec=CoreSendAuthority)
        self.api.record_attempt.side_effect = lambda evidence: evidence.status is AttemptStatus.USAGE_RECORDED
        self.transport = Mock(spec=ChatTextTransport)
        self.transport.prepare.return_value = PreparedTextStream(
            self.wire, "adapter-r1", ChatTextUsageProfile("normalizer-r1", CacheReadMode.NOT_APPLICABLE, 1_000),
        )
        self.api.consume_send_permit.side_effect = lambda proposal, now: SendPermit("permit-1", proposal)
        self.engine = GatewayRequestEngine(self.api, self.transport)

    def route(self):
        return self.router.select(self.request, self.policy, [self.offer], self.now)

    def execute(self, route=None, *, canonical=None, now=None):
        return self.engine.collect_text_stream(route or self.route(),
                                               self.canonical if canonical is None else canonical,
                                               attempt_id="attempt-1", now=now or self.now)

    @staticmethod
    def frames(*, done=True):
        chunks = [
            b'data: {"object":"chat.completion.chunk","id":"response-1","model":"model-1",'
            b'"choices":[{"index":0,"finish_reason":"stop","delta":{"content":"ok"}}]}\n\n',
            b'data: {"object":"chat.completion.chunk","id":"response-1","model":"model-1",'
            b'"choices":[],"usage":{"prompt_tokens":4,"completion_tokens":2,"total_tokens":6}}\n\n',
        ]
        if done:
            chunks.append(b"data: [DONE]\n\n")
        return chunks

    def test_exact_permit_precedes_single_send_and_usage_evidence(self):
        closed = []

        @contextmanager
        def response():
            try:
                yield ProviderStream("provider-request-1", self.frames())
            finally:
                closed.append(True)

        self.transport.send_stream.return_value = response()
        result = self.execute()
        self.assertEqual(AttemptStatus.USAGE_RECORDED, result.status)
        proposal, now = self.api.consume_send_permit.call_args.args
        permit, wire = self.transport.send_stream.call_args.args
        self.assertEqual(self.now, now)
        self.assertEqual(proposal, permit.proposal)
        self.assertEqual("attempt-1", proposal.attempt_id)
        self.assertEqual(sha256(wire).hexdigest(), proposal.wire_payload_sha256)
        self.assertEqual("normalizer-r1", proposal.normalizer_revision)
        self.assertEqual(1, self.transport.send_stream.call_count)
        self.assertEqual([True], closed)
        recorded = self.api.record_attempt.call_args.args[0]
        self.assertEqual("provider-request-1", recorded.provider_request_id)
        self.assertEqual("response-1", recorded.stream.response_id)
        self.assertEqual(4, recorded.stream.usage.counters.uncached_input)

    def test_expired_or_changed_decision_never_claims_or_sends(self):
        with self.assertRaises(ValueError):
            self.execute(canonical=b"other")
        self.assertEqual(AttemptStatus.EXPIRED_DECISION, self.execute(now=self.expires).status)
        self.assertEqual(AttemptStatus.NO_CANDIDATE, self.execute(
            self.router.select(self.request, self.policy, [], self.now)
        ).status)
        self.transport.prepare.assert_not_called()
        self.api.consume_send_permit.assert_not_called()
        self.transport.send_stream.assert_not_called()

    def test_refused_or_mismatched_permit_never_reaches_transport(self):
        self.api.consume_send_permit.side_effect = None
        self.api.consume_send_permit.return_value = SendDenied("budget-revoked")
        self.assertEqual(AttemptStatus.SEND_DENIED, self.execute().status)
        self.api.consume_send_permit.side_effect = lambda proposal, now: SendPermit(
            "bad", replace(proposal, attempt_id="other")
        )
        with self.assertRaises(ValueError):
            self.execute()
        self.transport.send_stream.assert_not_called()
        self.api.record_attempt.assert_not_called()

    def test_truncation_or_timeout_retains_unresolved_attempt_and_no_retry(self):
        self.transport.send_stream.return_value = nullcontext(ProviderStream("provider-request-1", self.frames(done=False)))
        result = self.execute()
        self.assertEqual(AttemptStatus.AWAIT_RECONCILIATION, result.status)
        self.assertIsNone(result.evidence.usage.counters)
        self.assertEqual(1, self.transport.send_stream.call_count)
        self.transport.send_stream.reset_mock(side_effect=True)
        self.transport.send_stream.side_effect = TimeoutError()
        self.assertEqual(AttemptStatus.AWAIT_RECONCILIATION, self.execute().status)
        self.assertEqual(1, self.transport.send_stream.call_count)
        self.assertEqual(AttemptStatus.AWAIT_RECONCILIATION, self.api.record_attempt.call_args.args[0].status)

    def test_duplicate_attempt_is_rejected_by_send_authority(self):
        self.transport.send_stream.return_value = nullcontext(ProviderStream("provider-request-1", self.frames()))
        consumed = set()

        def consume(proposal, now):
            if proposal.attempt_id in consumed:
                return SendDenied("already-consumed")
            consumed.add(proposal.attempt_id)
            return SendPermit("permit-1", proposal)

        self.api.consume_send_permit.side_effect = consume
        self.assertEqual(AttemptStatus.USAGE_RECORDED, self.execute().status)
        self.assertEqual("already-consumed", self.execute().reason)
        self.assertEqual(1, self.transport.send_stream.call_count)


if __name__ == "__main__":
    unittest.main()
