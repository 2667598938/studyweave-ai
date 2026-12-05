import multiprocessing
import os
import sqlite3
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing, contextmanager, nullcontext
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
from unittest.mock import Mock

from isolated_core import IsolatedCore
from studyweave_ai.attempt_outbox import EvidenceReceipt, ReceiptState, SQLiteAttemptOutbox
from studyweave_ai.chat_stream import inspect_chat_text_stream
from studyweave_ai.chat_usage import CacheReadMode, ChatTextUsageProfile
from studyweave_ai.gateway_request import (
    AttemptEvidence, AttemptProposal, AttemptStatus, ChatTextTransport, CoreSendAuthority, GatewayRequestEngine,
    PreparedTextStream, ProviderStream, SendDenied, SendPermit,
)
from studyweave_ai.routing import (
    Deployment, ExecutionKind, ModelRouter, PriceCeiling, Qualification, RoutePolicy, RouteRequest,
    RouteScope, RoutingOffer,
)


def _terminate_after_core_commit(database, outbox_database, attempt_id, permit_ref):
    class CrashAfterCommit:
        def record_attempt(self, evidence):
            settled = IsolatedCore(database).record_attempt(evidence)
            os._exit(23 if settled else 29)

    SQLiteAttemptOutbox(outbox_database).deliver(attempt_id, permit_ref, CrashAfterCommit())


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
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.outbox_database = self.root / "outbox.sqlite"
        self.outbox = SQLiteAttemptOutbox(self.outbox_database)
        self.engine = GatewayRequestEngine(self.api, self.transport, outbox=self.outbox)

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
        self.api.consume_send_permit.side_effect = lambda proposal, now: SendPermit("permit-2", proposal)
        result = self.engine.collect_text_stream(self.route(), self.canonical, attempt_id="attempt-2", now=self.now)
        self.assertEqual(AttemptStatus.AWAIT_RECONCILIATION, result.status)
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

    def test_unknown_receipt_recovers_identical_evidence_with_no_provider_resend(self):
        self.api.record_attempt.side_effect = [TimeoutError("response lost"), True]
        self.transport.send_stream.return_value = nullcontext(ProviderStream("provider-request-1", self.frames()))
        outcome = self.execute()
        self.assertEqual(AttemptStatus.AWAIT_RECONCILIATION, outcome.status)
        self.assertEqual(6, outcome.evidence.usage.counters.uncached_input + outcome.evidence.usage.counters.output)
        reopened = SQLiteAttemptOutbox(self.outbox_database)
        pending = EvidenceReceipt("attempt-1", "permit-1", ReceiptState.UNKNOWN)
        self.assertEqual(pending, reopened.receipt("attempt-1", "permit-1"))
        self.assertEqual((replace(pending, state=ReceiptState.CONFIRMED),), reopened.recover(self.api))
        self.assertEqual((), reopened.recover(self.api))
        attempts = self.api.record_attempt.call_args_list
        self.assertEqual(2, len(attempts))
        self.assertEqual(attempts[0], attempts[1])
        self.transport.send_stream.assert_called_once()
        self.api.consume_send_permit.assert_called_once()
        with closing(sqlite3.connect(self.outbox_database)) as db:
            grant_json, evidence_json = db.execute(
                "SELECT permit_json, evidence_json FROM gateway_attempt_outbox"
            ).fetchone()
        self.assertNotIn(self.canonical.decode(), grant_json)
        self.assertNotIn(self.wire.decode(), grant_json)
        self.assertNotIn('"content"', evidence_json)

    def test_process_crash_after_core_commit_replays_without_double_settlement(self):
        database = self.root / "core.sqlite"
        authority = IsolatedCore(database)
        authority.seed_budget("project", 150)
        authority.seed_wallet("service-1", 10)
        proposal = AttemptProposal("attempt-r11", self.route(), "adapter-r1", "normalizer-r1",
                                   sha256(self.wire).hexdigest())
        authority.authorize(proposal, budget_ids=("project",), max_yc=8)
        permit = authority.consume_send_permit(proposal, self.now)
        self.assertIsInstance(permit, SendPermit)
        self.outbox.register(permit)
        key = proposal.attempt_id, permit.permit_ref
        self.assertEqual(ReceiptState.AWAIT_EVIDENCE, self.outbox.receipt(*key).state)
        evidence = inspect_chat_text_stream(
            self.frames(), self.transport.prepare.return_value.usage_profile, expected_model="model-1"
        )
        observation = AttemptEvidence(permit, "provider-request-1", AttemptStatus.USAGE_RECORDED, evidence)
        self.outbox.stage(observation)
        process = multiprocessing.get_context("spawn").Process(
            target=_terminate_after_core_commit, args=(database, self.outbox_database, *key),
        )
        process.start()
        try:
            process.join(timeout=10)
            self.assertEqual(23, process.exitcode)
        finally:
            if process.is_alive():
                process.terminate()
                process.join(timeout=2)
            process.close()
        self.assertEqual(6, authority.wallet("service-1").charged_yc)
        self.assertEqual(6, authority.budget("project").spent_micros)
        restarted = SQLiteAttemptOutbox(self.outbox_database)
        self.assertEqual(ReceiptState.PENDING, restarted.receipt(*key).state)
        self.assertEqual((EvidenceReceipt(*key, ReceiptState.CONFIRMED),), restarted.recover(authority))
        self.assertEqual(6, authority.wallet("service-1").charged_yc)
        self.assertEqual(6, authority.budget("project").spent_micros)
        self.transport.send_stream.assert_not_called()

    def test_active_abandon_cannot_overwrite_verified_evidence_even_when_close_fails(self):
        at_close = Event()
        release_close = Event()

        @contextmanager
        def response():
            yield ProviderStream("provider-request-1", self.frames())
            at_close.set()
            if not release_close.wait(5):
                raise AssertionError("Test did not release provider close")
            raise OSError("fixture close failure after verified usage")

        self.transport.send_stream.return_value = response()
        attempt = self.engine.open_text_attempt(self.route(), self.canonical, attempt_id="attempt-1", now=self.now)
        self.assertEqual(ReceiptState.AWAIT_EVIDENCE, self.outbox.receipt("attempt-1", "permit-1").state)
        with ThreadPoolExecutor(max_workers=1) as pool:
            worker = pool.submit(lambda: list(attempt.events())[-1])
            try:
                self.assertTrue(at_close.wait(5))
                self.assertEqual(ReceiptState.PENDING, self.outbox.receipt("attempt-1", "permit-1").state)
                attempt.abandon()
                self.api.record_attempt.assert_not_called()
            finally:
                release_close.set()
            self.assertEqual(AttemptStatus.USAGE_RECORDED, worker.result().status)
        self.assertEqual(ReceiptState.CONFIRMED, self.outbox.receipt("attempt-1", "permit-1").state)
        self.api.record_attempt.assert_called_once()
        self.assertEqual(AttemptStatus.USAGE_RECORDED, self.api.record_attempt.call_args.args[0].status)

    def test_durable_observation_cannot_be_rewritten_or_provider_sent_again(self):
        self.api.record_attempt.side_effect = TimeoutError
        self.transport.send_stream.return_value = nullcontext(ProviderStream("provider-request-1", self.frames()))
        self.assertEqual(AttemptStatus.AWAIT_RECONCILIATION, self.execute().status)
        evidence = self.api.record_attempt.call_args.args[0]
        with self.assertRaisesRegex(ValueError, "immutable"):
            self.outbox.stage(replace(evidence, status=AttemptStatus.AWAIT_RECONCILIATION))
        with self.assertRaisesRegex(ValueError, "already registered"):
            self.execute()
        self.transport.send_stream.assert_called_once()


if __name__ == "__main__":
    unittest.main()
