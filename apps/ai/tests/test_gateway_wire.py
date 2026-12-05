import asyncio
import json
import socket
import threading
import time
import unittest
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from http.client import HTTPConnection
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory

if find_spec("fastapi") is None:
    raise unittest.SkipTest("FastAPI fixture dependencies are unavailable")

from starlette.requests import ClientDisconnect

from studyweave_ai.attempt_outbox import SQLiteAttemptOutbox
from studyweave_ai.chat_usage import CacheReadMode, ChatTextUsageProfile
from studyweave_ai.gateway_http import GatewayPrincipal, PublicModel, create_isolated_gateway
from studyweave_ai.gateway_request import AttemptStatus, CoreEvidenceReceipt, PreparedTextStream, ProviderStream, SendPermit
from studyweave_ai.routing import (
    Deployment, ExecutionKind, ModelRouter, PriceCeiling, Qualification, RoutePolicy,
    RouteRequest, RouteScope, RoutingOffer,
)


_TEST_KEY = "loopback-fixture-key"
_PUBLIC_MODEL = "fixture-text"
_PROVIDER_MODEL = "fixture-provider-model"
_NOW = datetime(2026, 12, 5, tzinfo=UTC)
_STREAM_BODY = json.dumps({
    "model": _PUBLIC_MODEL,
    "messages": [{"role": "user", "content": "fixture prompt"}],
    "stream": True,
    "stream_options": {"include_usage": True},
}).encode()


class _Core:
    def __init__(self, *, allow_settlement=True):
        self.allow_settlement = allow_settlement
        self.claims = []
        self.recordings = []
        self.principal = GatewayPrincipal("wire-actor", "wire-key-ref", "test")

    def authenticate_gateway_key(self, bearer_key):
        return self.principal if bearer_key == _TEST_KEY else None

    def visible_models(self, principal):
        return [PublicModel(_PUBLIC_MODEL, int(_NOW.timestamp()))]

    def plan_chat(self, principal, model, request_key, canonical_payload, now):
        if model != _PUBLIC_MODEL:
            return None
        scope = RouteScope("test", "wire-project", "r1", "gateway", "inference", "low")
        deployment = Deployment("fixture-provider", "fixture-channel", _PROVIDER_MODEL, "r1", ExecutionKind.LOCAL)
        request = RouteRequest(scope, request_key, sha256(canonical_payload).hexdigest(), {"text"},
                               10, 20, actor_id=principal.actor_id)
        policy = RoutePolicy(scope, "r1", {deployment}, set(), 1, "CNY")
        expires = now + timedelta(minutes=1)
        qualification = Qualification(scope, deployment, "wire-verified", now, expires, {"text"}, 9_000, 9_000,
                                      100, 20)
        offer = RoutingOffer(request, policy.revision, qualification, expires, True, True, True,
                             PriceCeiling("wire-quote", "CNY", 10), 1)
        return ModelRouter().select(request, policy, [offer], now)

    def consume_send_permit(self, proposal, now):
        self.claims.append(proposal)
        return SendPermit("wire-fixture-permit", proposal)

    def record_attempt(self, evidence):
        self.recordings.append(evidence)
        return self.allow_settlement and evidence.status is AttemptStatus.USAGE_RECORDED


class _ScriptedTransport:
    def __init__(self, core, *, pause_after_delta=False):
        self.core = core
        self.pause_after_delta = pause_after_delta
        self.waiting_for_finish = threading.Event()
        self.release_finish = threading.Event()
        self.opened = 0
        self.closed = 0

    def prepare(self, request, candidate, canonical_payload):
        profile = ChatTextUsageProfile("wire-fixture-normalizer", CacheReadMode.NOT_APPLICABLE, 500)
        return PreparedTextStream(canonical_payload, "wire-fixture-adapter", profile)

    @contextmanager
    def send_stream(self, permit, wire_payload):
        if self.core.claims != [permit.proposal] or sha256(wire_payload).hexdigest() != permit.proposal.wire_payload_sha256:
            raise AssertionError("Scripted transport requires exactly one matching authority claim")
        self.opened += 1
        try:
            yield ProviderStream("fixture-provider-request", self._chunks())
        finally:
            self.closed += 1

    @staticmethod
    def _frame(choices, **fields):
        data = {
            "object": "chat.completion.chunk", "id": "fixture-upstream-id",
            "model": _PROVIDER_MODEL, "choices": choices, **fields,
        }
        return b"data: " + json.dumps(data, ensure_ascii=False).encode("utf-8") + b"\n\n"

    def _chunks(self):
        first = self._frame([{"index": 0, "delta": {"content": "首帧"}, "finish_reason": None}])
        split = first.index("首".encode("utf-8")) + 1
        yield first[:split]
        yield first[split:]
        self.waiting_for_finish.set()
        if self.pause_after_delta and not self.release_finish.wait(timeout=10):
            raise TimeoutError("Scripted stream was never released by its test")
        yield self._frame([{"index": 0, "delta": {}, "finish_reason": "stop"}])
        yield self._frame([], usage={"prompt_tokens": 3, "completion_tokens": 2, "total_tokens": 5})
        yield b"data: [DONE]\n\n"


@contextmanager
def _loopback_server(app):
    import uvicorn

    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    with listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        host, port = listener.getsockname()
        server = uvicorn.Server(uvicorn.Config(
            app, loop="asyncio", http="h11", lifespan="on", log_config=None,
            access_log=False, timeout_graceful_shutdown=2,
        ))
        failures = []

        def run():
            try:
                server.run(sockets=[listener])
            except BaseException as error:
                failures.append(error)

        thread = threading.Thread(target=run, name="wire-fixture-uvicorn", daemon=True)
        thread.start()
        try:
            deadline = time.monotonic() + 5
            while thread.is_alive() and not server.started and time.monotonic() < deadline:
                time.sleep(0.01)
            if not server.started:
                raise RuntimeError("The loopback server did not start") from (failures[0] if failures else None)
            yield host, port
        finally:
            server.should_exit = True
            thread.join(timeout=5)
            if thread.is_alive():
                raise RuntimeError("The loopback server did not stop")
            if failures:
                raise RuntimeError("The loopback server failed") from failures[0]


class GatewayWireTest(unittest.TestCase):
    def _gateway(self, core, transport):
        directory = Path(self.enterContext(TemporaryDirectory()))
        return create_isolated_gateway(
            core, transport, outbox=SQLiteAttemptOutbox(directory / "outbox.sqlite"), clock=lambda: _NOW
        )

    @unittest.skipUnless(find_spec("uvicorn") is not None, "Uvicorn fixture dependencies are unavailable")
    def test_real_http_models_and_progressive_sse(self):
        core = _Core()
        transport = _ScriptedTransport(core, pause_after_delta=True)
        app = self._gateway(core, transport)

        with _loopback_server(app) as address:
            connection = HTTPConnection(*address, timeout=4)
            headers = {"Authorization": f"Bearer {_TEST_KEY}"}
            try:
                connection.request("GET", "/v1/models", headers=headers)
                models = connection.getresponse()
                self.assertEqual(models.status, 200)
                self.assertEqual([model["id"] for model in json.loads(models.read())["data"]], [_PUBLIC_MODEL])

                connection.request("POST", "/v1/chat/completions", _STREAM_BODY, {
                    **headers, "Content-Type": "application/json", "Idempotency-Key": "wire-http",
                })
                response = connection.getresponse()
                self.assertEqual(response.status, 200)
                self.assertEqual(response.getheader("Content-Type").split(";", 1)[0], "text/event-stream")
                first = response.readline()
                self.assertTrue(first.startswith(b"data: "), first)
                self.assertEqual(response.readline(), b"\n")
                event = json.loads(first.removeprefix(b"data: "))
                self.assertEqual(event["model"], _PUBLIC_MODEL)
                self.assertEqual(event["choices"][0]["delta"], {"content": "首帧"})
                self.assertTrue(transport.waiting_for_finish.wait(timeout=2))
                self.assertFalse(transport.release_finish.is_set())
                self.assertEqual(core.recordings, [])

                transport.release_finish.set()
                tail = response.read()
                self.assertTrue(tail.endswith(b"data: [DONE]\n\n"), tail)
                self.assertNotIn(_PROVIDER_MODEL.encode(), first + tail)
                self.assertNotIn(b"fixture-upstream-id", first + tail)
                self.assertEqual(len(core.recordings), 1)
                self.assertEqual(core.recordings[0].status, AttemptStatus.USAGE_RECORDED)
                self.assertEqual(core.recordings[0].stream.usage.counters.output, 2)
                self.assertEqual((len(core.claims), transport.opened, transport.closed), (1, 1, 1))
            finally:
                transport.release_finish.set()
                connection.close()

    def test_asgi_send_disconnect_records_claim_once_and_closes_open_transport(self):
        for failing_message, expected_opened in (("http.response.start", 0), ("http.response.body", 1)):
            with self.subTest(failing_message=failing_message):
                messages, core, transport = asyncio.run(self._send_disconnect(failing_message))
                self.assertEqual(len(core.claims), 1)
                self.assertEqual(len(core.recordings), 1)
                evidence = core.recordings[0]
                self.assertEqual(evidence.status, AttemptStatus.AWAIT_RECONCILIATION)
                self.assertIsNone(evidence.stream)
                self.assertEqual(evidence.provider_request_id, "fixture-provider-request" if expected_opened else None)
                self.assertEqual((transport.opened, transport.closed), (expected_opened, expected_opened))
                self.assertNotIn(b"[DONE]", b"".join(message.get("body", b"") for message in messages))

    def test_asgi_done_requires_positive_settlement_receipt(self):
        for allowed in (True, False):
            with self.subTest(settlement_allowed=allowed):
                core = _Core(allow_settlement=allowed)
                transport = _ScriptedTransport(core)
                messages = asyncio.run(self._asgi_exchange(core, transport))
                body = b"".join(message.get("body", b"") for message in messages)
                self.assertEqual(len(core.recordings), 1)
                self.assertEqual(core.recordings[0].status, AttemptStatus.USAGE_RECORDED)
                self.assertEqual((len(core.claims), transport.opened, transport.closed), (1, 1, 1))
                if allowed:
                    self.assertTrue(body.endswith(b"data: [DONE]\n\n"))
                else:
                    self.assertNotIn(b"[DONE]", body)
                    self.assertIn(b"attempt_requires_reconciliation", body)

    def test_quality_waiver_finishes_accounting_without_a_success_event(self):
        class WaivedCore(_Core):
            def record_attempt(self, evidence):
                self.recordings.append(evidence)
                return CoreEvidenceReceipt.FINAL_WITHOUT_DELIVERY

        core = WaivedCore()
        transport = _ScriptedTransport(core)
        messages = asyncio.run(self._asgi_exchange(core, transport))
        body = b"".join(message.get("body", b"") for message in messages)
        self.assertIn(b"delivery_unavailable", body)
        self.assertNotIn(b"[DONE]", body)
        self.assertEqual((len(core.recordings), transport.opened, transport.closed), (1, 1, 1))

    async def _send_disconnect(self, failing_message):
        core = _Core()
        transport = _ScriptedTransport(core)
        messages = await self._asgi_exchange(core, transport, failing_message=failing_message)
        return messages, core, transport

    async def _asgi_exchange(self, core, transport, *, failing_message=None):
        app = self._gateway(core, transport)
        path = "/v1/chat/completions"
        scope = {
            "type": "http", "asgi": {"version": "3.0", "spec_version": "2.4"},
            "http_version": "1.1", "method": "POST", "scheme": "http",
            "path": path, "raw_path": path.encode(), "query_string": b"", "root_path": "",
            "headers": [
                (b"authorization", f"Bearer {_TEST_KEY}".encode()),
                (b"content-type", b"application/json"), (b"idempotency-key", b"wire-asgi"),
            ],
            "client": ("127.0.0.1", 40123), "server": ("127.0.0.1", 40124),
        }
        received_body = False
        messages = []

        async def receive():
            nonlocal received_body
            if received_body:
                await asyncio.Future()
            received_body = True
            return {"type": "http.request", "body": _STREAM_BODY, "more_body": False}

        async def send(message):
            messages.append(message)
            if message["type"] == failing_message:
                raise OSError("fixture simulated local disconnect")
            if b"[DONE]" in message.get("body", b""):
                self.assertTrue(core.allow_settlement)
                self.assertEqual(len(core.recordings), 1)
                self.assertEqual(core.recordings[0].status, AttemptStatus.USAGE_RECORDED)

        if failing_message is None:
            await asyncio.wait_for(app(scope, receive, send), timeout=4)
        else:
            with self.assertRaises((ClientDisconnect, OSError)):
                await asyncio.wait_for(app(scope, receive, send), timeout=4)
        return messages


if __name__ == "__main__":
    unittest.main()
