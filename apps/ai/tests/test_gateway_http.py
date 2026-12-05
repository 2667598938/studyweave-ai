"""Exercise the FastAPI ports against isolated Core transactions."""

import json
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Lock
from unittest.mock import patch

if any(find_spec(module) is None for module in ("fastapi", "httpx", "uvicorn")):
    raise unittest.SkipTest("Install requirements-http-test.txt to run gateway HTTP checks")

from httpx import Client
from isolated_core import BudgetSnapshot, ExecutionSnapshot, IsolatedCore, WalletSnapshot
from test_gateway_wire import _loopback_server
from studyweave_ai.attempt_outbox import ReceiptState, SQLiteAttemptOutbox
from studyweave_ai.chat_usage import CacheReadMode, ChatTextUsageProfile
from studyweave_ai.gateway_http import GatewayPrincipal, PublicModel, create_isolated_gateway
from studyweave_ai.gateway_request import AttemptProposal, PreparedTextStream, ProviderStream
from studyweave_ai.routing import (
    Deployment, ExecutionKind, ModelRouter, PriceCeiling, Qualification, RoutePolicy, RouteRequest,
    RouteScope, RoutingOffer,
)


NOW = datetime(2026, 12, 5, tzinfo=UTC)
PUBLIC_ALIAS = "studyweave-demo"
UPSTREAM = "synthetic-upstream-r1"
PROFILE = ChatTextUsageProfile("text-r1", CacheReadMode.NOT_APPLICABLE, 1000)
AUTH = {"Authorization": "Bearer test-student-key"}


def encoded(body):
    return json.dumps(body, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode()


def compile_fixture(payload):
    body = json.loads(payload)
    body.update(model=UPSTREAM, stream=True, stream_options={"include_usage": True})
    return PreparedTextStream(encoded(body), "chat-adapter-r1", PROFILE)


def fixture_execution(actor, request_key):
    return sha256(encoded([actor, request_key])).hexdigest()


class GatewayFixture(IsolatedCore):
    def __init__(self, database, ceiling):
        super().__init__(database)
        self.ceiling = ceiling
        self.kind = ExecutionKind.LOCAL
        self.student = GatewayPrincipal("student", "test-key-1", "test")
        self.owner = GatewayPrincipal("owner", "test-key-2", "test")

    def authenticate_gateway_key(self, token):
        return {"test-student-key": self.student, "test-owner-key": self.owner}.get(token)

    def visible_models(self, principal):
        return (PublicModel(PUBLIC_ALIAS, int(NOW.timestamp())),)

    def plan_chat(self, principal, model, request_key, canonical_payload, now):
        if model != PUBLIC_ALIAS:
            return None
        scope = RouteScope("test", "fixture-project", "profile-r1", "chat", "inference", "ordinary")
        deployment = Deployment("fixture-provider", "fixture-channel", UPSTREAM, "deploy-r1", self.kind)
        expires = now + timedelta(minutes=1)
        request = RouteRequest(
            scope, fixture_execution(principal.actor_id, request_key), sha256(canonical_payload).hexdigest(),
            {"text"}, 100, 100, actor_id=principal.actor_id, allow_external=self.kind is ExecutionKind.EXTERNAL,
        )
        policy = RoutePolicy(scope, "policy-r1", {deployment}, set(), 8_000, "CNY")
        offer = RoutingOffer(
            request, policy.revision, Qualification(
                scope, deployment, "fixture-eval", now, expires, {"text"}, 9_000, 9_000, 1000, 100,
            ), expires, True, True, True,
            PriceCeiling("fixture-quote-" + request.execution_id, "CNY", self.ceiling), 0,
        )
        return ModelRouter().select(request, policy, [offer], now)


class SyntheticTransport:
    def __init__(self, core):
        self.core = core
        self.opened = []
        self.closed = 0
        self.truncated = False
        self._lock = Lock()

    def prepare(self, request, candidate, canonical_payload):
        return compile_fixture(canonical_payload)

    @contextmanager
    def send_stream(self, permit, wire_payload):
        execution = self.core.execution(permit.proposal.route.request.execution_id)
        if execution is None or execution.state != "SEND_CONSUMED":
            raise AssertionError("Transport entered without a committed permit")
        if sha256(wire_payload).hexdigest() != permit.proposal.wire_payload_sha256:
            raise AssertionError("Wire payload differs from the permit")
        with self._lock:
            self.opened.append(permit)
        metadata = {"object": "chat.completion.chunk", "id": "fixture-upstream-id", "model": UPSTREAM}
        chunks = [
            b"data: " + encoded({**metadata, "choices": [
                {"index": 0, "delta": {"content": "研时"}, "finish_reason": None},
            ]}) + b"\n\n",
            b"data: " + encoded({**metadata, "choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}]}) + b"\n\n",
            b"data: " + encoded({**metadata, "choices": [],
                                 "usage": {"prompt_tokens": 4, "completion_tokens": 2, "total_tokens": 6}}) + b"\n\n",
        ]
        if not self.truncated:
            chunks.append(b"data: [DONE]\n\n")
        try:
            yield ProviderStream("fixture-provider-request", chunks)
        finally:
            with self._lock:
                self.closed += 1


class GatewayHTTPIntegrationTest(unittest.TestCase):
    def prepare_http(self, *, ceiling=10, budget=100, wallet=50):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.core = GatewayFixture(Path(directory.name) / "core.sqlite", ceiling)
        self.core.seed_budget("c5", budget)
        self.core.seed_budget("project", 100)
        self.core.seed_wallet("student", wallet)
        self.transport = SyntheticTransport(self.core)
        self.outbox = SQLiteAttemptOutbox(Path(directory.name) / "outbox.sqlite")
        app = create_isolated_gateway(self.core, self.transport, outbox=self.outbox, clock=lambda: NOW)
        host, port = self.enterContext(_loopback_server(app))
        self.http = self.enterContext(Client(base_url=f"http://{host}:{port}", trust_env=False, timeout=5))

    @staticmethod
    def request(*, stream=False, text="fixture"):
        body = {"model": PUBLIC_ALIAS, "messages": [{"role": "user", "content": text}], "stream": stream}
        if stream:
            body["stream_options"] = {"include_usage": True}
        return body

    def approve(self, key, body, *, owner=False):
        principal = self.core.owner if owner else self.core.student
        canonical = encoded(body)
        route = self.core.plan_chat(principal, body["model"], key, canonical, NOW)
        compiled = compile_fixture(canonical)
        expected = AttemptProposal("ignored-fixture-attempt-id", route, compiled.adapter_revision,
                                   PROFILE.normalizer_revision, sha256(compiled.wire_payload).hexdigest())
        self.core.authorize(expected, budget_ids=("c5", "project"), max_yc=8, owner=owner)

    def post(self, key, body, *, headers=None):
        return self.http.post("/v1/chat/completions", json=body,
                              headers={**(AUTH if headers is None else headers), "Idempotency-Key": key})

    def test_model_list_authentication_and_strict_request(self):
        self.prepare_http()
        self.assertEqual(401, self.http.get("/v1/models").status_code)
        listing = self.http.get("/v1/models", headers=AUTH)
        self.assertEqual([PUBLIC_ALIAS], [card["id"] for card in listing.json()["data"]])
        self.assertNotIn(UPSTREAM, listing.text)
        body = self.request(text="private-fixture-message")
        self.assertEqual(400, self.http.post("/v1/chat/completions", json=body, headers=AUTH).status_code)
        malformed = self.post("unknown", {**body, "actor_id": "owner"})
        self.assertEqual(422, malformed.status_code)
        self.assertNotIn("private-fixture-message", malformed.text)
        unknown = self.post("unknown", {**body, "model": UPSTREAM})
        self.assertEqual(404, unknown.status_code)
        headers = {**AUTH, "Idempotency-Key": "unknown", "Content-Type": "application/json"}
        malformed = self.http.post("/v1/chat/completions", headers=headers,
                                   content=b'{"model":"demo","model":"duplicate","messages":[]}')
        self.assertEqual(422, malformed.status_code)
        oversized = self.http.post("/v1/chat/completions", headers=headers, content=b" " * 262_145)
        self.assertEqual(413, oversized.status_code)
        over_limit = self.post("unknown", {**body, "max_completion_tokens": 1})
        self.assertEqual("route_token_limit_mismatch", over_limit.json()["error"]["code"])
        self.assertEqual([], self.transport.opened)
        self.assertEqual(WalletSnapshot(50, 0, 0), self.core.wallet("student"))

    def test_nonstream_settles_once_and_replay_is_rejected(self):
        self.prepare_http()
        body = self.request()
        self.approve("one", body)
        response = self.post("one", body)
        self.assertEqual(200, response.status_code)
        self.assertEqual("研时", response.json()["choices"][0]["message"]["content"])
        self.assertEqual(6, response.json()["usage"]["total_tokens"])
        self.assertEqual(BudgetSnapshot(100, 0, 6), self.core.budget("c5"))
        self.assertEqual(WalletSnapshot(44, 0, 6), self.core.wallet("student"))
        self.assertEqual(409, self.post("one", body).status_code)
        self.assertEqual(409, self.post("one", self.request(text="different payload")).status_code)
        self.assertEqual((1, 1), (len(self.transport.opened), self.transport.closed))

    def test_concurrent_retries_of_one_body_open_only_one_transport(self):
        self.prepare_http()
        body = self.request()
        self.approve("replay-race", body)
        with ThreadPoolExecutor(max_workers=2) as pool:
            responses = [pool.submit(self.post, "replay-race", body) for _ in range(2)]
            self.assertEqual([200, 409], sorted(response.result().status_code for response in responses))
        self.assertEqual((1, 1), (len(self.transport.opened), self.transport.closed))
        self.assertEqual(WalletSnapshot(44, 0, 6), self.core.wallet("student"))

    def test_two_concurrent_requests_cannot_overspend_same_budget(self):
        self.prepare_http(budget=10)
        body = self.request()
        for key in ("race-a", "race-b"):
            self.approve(key, body)
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(lambda key: self.post(key, body).status_code, ("race-a", "race-b")))
        self.assertEqual([200, 429], sorted(results))
        self.assertEqual(BudgetSnapshot(10, 0, 6), self.core.budget("c5"))
        self.assertEqual(BudgetSnapshot(100, 0, 6), self.core.budget("project"))
        self.assertEqual(WalletSnapshot(44, 0, 6), self.core.wallet("student"))
        self.assertEqual(1, len(self.transport.opened))

    def test_wallet_rejection_rolls_back_all_platform_buckets(self):
        self.prepare_http(wallet=7)
        body = self.request()
        self.approve("insufficient-yc", body)
        self.assertEqual(429, self.post("insufficient-yc", body).status_code)
        self.assertEqual(BudgetSnapshot(100, 0, 0), self.core.budget("c5"))
        self.assertEqual(BudgetSnapshot(100, 0, 0), self.core.budget("project"))
        self.assertEqual(WalletSnapshot(7, 0, 0), self.core.wallet("student"))
        self.assertEqual([], self.transport.opened)

    def test_isolated_factory_refuses_external_deployment_before_claim(self):
        self.prepare_http()
        self.core.kind = ExecutionKind.EXTERNAL
        body = self.request()
        self.approve("external", body)
        denied = self.post("external", body)
        self.assertEqual(403, denied.status_code)
        self.assertEqual("isolated_model_required", denied.json()["error"]["code"])
        self.assertIsNone(self.core.execution(fixture_execution("student", "external")))
        self.assertEqual([], self.transport.opened)

    def test_stream_settles_owner_platform_cost_without_charging_yc(self):
        self.prepare_http()
        body = self.request(stream=True)
        self.approve("owner", body, owner=True)
        response = self.post("owner", body, headers={"Authorization": "Bearer test-owner-key"})
        self.assertEqual(200, response.status_code)
        self.assertTrue(response.headers["content-type"].startswith("text/event-stream"))
        self.assertTrue(response.content.endswith(b"data: [DONE]\n\n"))
        self.assertEqual(ExecutionSnapshot("SETTLED", 6, 0), self.core.execution(fixture_execution("owner", "owner")))
        self.assertEqual(BudgetSnapshot(100, 0, 6), self.core.budget("project"))
        self.assertEqual(WalletSnapshot(50, 0, 0), self.core.wallet("student"))

    def test_truncation_keeps_budget_and_yc_holds(self):
        self.prepare_http()
        self.transport.truncated = True
        body = self.request(stream=True)
        self.approve("truncated", body)
        response = self.post("truncated", body)
        self.assertIn("attempt_requires_reconciliation", response.text)
        self.assertNotIn("[DONE]", response.text)
        self.assertEqual(BudgetSnapshot(100, 10, 0), self.core.budget("c5"))
        self.assertEqual(WalletSnapshot(50, 8, 0), self.core.wallet("student"))
        self.assertEqual("AWAIT_RECONCILIATION", self.core.execution(fixture_execution("student", "truncated")).state)

    def test_complete_upstream_stream_without_settlement_receipt_has_no_done(self):
        self.prepare_http(ceiling=5)
        body = self.request(stream=True)
        self.approve("over-reserved-amount", body)
        response = self.post("over-reserved-amount", body)
        self.assertIn("attempt_requires_reconciliation", response.text)
        self.assertNotIn("[DONE]", response.text)
        self.assertEqual(BudgetSnapshot(100, 5, 0), self.core.budget("c5"))
        self.assertEqual(WalletSnapshot(50, 8, 0), self.core.wallet("student"))
        receipts = self.outbox.recover(self.core)
        self.assertEqual([ReceiptState.PENDING], [receipt.state for receipt in receipts])
        self.assertEqual(1, len(self.transport.opened))

    def test_gateway_startup_recovers_lost_receipt_without_sending_again(self):
        self.prepare_http()
        body = self.request(stream=True)
        self.approve("restart", body)
        record = self.core.record_attempt

        def settle_then_lose_receipt(evidence):
            self.assertTrue(record(evidence))
            raise OSError("synthetic lost Core receipt")

        with patch.object(self.core, "record_attempt", side_effect=settle_then_lose_receipt):
            response = self.post("restart", body)
        self.assertNotIn("[DONE]", response.text)
        self.assertEqual(WalletSnapshot(44, 0, 6), self.core.wallet("student"))
        permit = self.transport.opened[0]
        key = (permit.proposal.attempt_id, permit.permit_ref)
        self.assertEqual(ReceiptState.UNKNOWN, self.outbox.receipt(*key).state)
        restarted = create_isolated_gateway(self.core, self.transport, outbox=self.outbox, clock=lambda: NOW)
        with _loopback_server(restarted):
            self.assertEqual(ReceiptState.CONFIRMED, self.outbox.receipt(*key).state)
            self.assertEqual(WalletSnapshot(44, 0, 6), self.core.wallet("student"))
            self.assertEqual(1, len(self.transport.opened))
