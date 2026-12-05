"""Isolated OpenAI-compatible text gateway over trusted Core and transport ports."""

import json
import re
from collections.abc import Callable, Iterator, Sequence
from contextlib import asynccontextmanager
from dataclasses import dataclass
from datetime import UTC, datetime
from functools import partial
from typing import Literal, Protocol
from uuid import uuid4

from anyio import CancelScope, to_thread
from fastapi import FastAPI, Request
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from starlette.responses import JSONResponse, StreamingResponse

from .chat_stream import ChatTextDelta, _unique_object
from .chat_usage import ChatTextCounters
from .gateway_request import (
    AttemptEvidenceOutbox, AttemptResult, AttemptStatus, ChatTextTransport, CoreSendAdmission, CoreSendAuthority,
    GatewayRequestEngine,
    OpenTextAttempt,
)
from .routing import ExecutionKind, RouteDecision


_REQUEST_BYTES = 262_144
_REQUEST_KEY = re.compile(r"[A-Za-z0-9._:-]{1,128}\Z")


@dataclass(frozen=True)
class GatewayPrincipal:
    actor_id: str
    key_ref: str
    environment: Literal["test"]

    def __post_init__(self) -> None:
        if not self.actor_id or not self.key_ref:
            raise ValueError("A gateway principal requires an actor and key reference")


@dataclass(frozen=True)
class PublicModel:
    id: str
    created: int


class IsolatedGatewayCore(CoreSendAuthority, Protocol):
    def authenticate_gateway_key(self, bearer_key: str) -> GatewayPrincipal | None: ...

    def visible_models(self, principal: GatewayPrincipal) -> Sequence[PublicModel]: ...

    def plan_chat(
        self, principal: GatewayPrincipal, model: str, request_key: str,
        canonical_payload: bytes, now: datetime,
    ) -> RouteDecision | None: ...


class _StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class _Message(_StrictModel):
    role: Literal["system", "user", "assistant"]
    content: str = Field(min_length=1, max_length=65_536)


class _StreamOptions(_StrictModel):
    include_usage: bool = False


class _ChatRequest(_StrictModel):
    model: str = Field(min_length=1, max_length=128)
    messages: list[_Message] = Field(min_length=1, max_length=128)
    max_completion_tokens: int | None = Field(default=None, ge=1, le=65_536)
    stream: bool = False
    stream_options: _StreamOptions | None = None


class _GatewayError(Exception):
    def __init__(self, status: int, code: str) -> None:
        self.status = status
        self.code = code


def _error(code: str) -> dict:
    return {"error": {"message": code.replace("_", " "), "type": "gateway_error", "code": code}}


def _denied(result: AttemptResult) -> _GatewayError:
    if result.status is AttemptStatus.SEND_DENIED:
        reason = (result.reason or "").lower()
        if reason in {"insufficient_platform_budget", "budget_exceeded", "insufficient_yc"}:
            return _GatewayError(429, "quota_exceeded")
        if reason in {"already_consumed", "execution_consumed", "idempotency_conflict", "duplicate_execution"}:
            return _GatewayError(409, "request_already_consumed")
        if reason in {"tariff_unavailable", "yc_authority_unavailable"}:
            return _GatewayError(503, reason)
        return _GatewayError(403, "send_not_authorized")
    return _GatewayError(503, "no_current_route")


def _usage(counters: ChatTextCounters) -> dict:
    prompt = counters.uncached_input + (counters.cached_input or 0)
    usage = {"prompt_tokens": prompt, "completion_tokens": counters.output, "total_tokens": prompt + counters.output}
    if counters.cached_input is not None:
        usage["prompt_tokens_details"] = {"cached_tokens": counters.cached_input}
    if counters.reasoning_in_output is not None:
        usage["completion_tokens_details"] = {"reasoning_tokens": counters.reasoning_in_output}
    return usage


def _delta(item: ChatTextDelta) -> dict:
    return {key: value for key, value in (
        ("role", item.role), ("content", item.content), ("refusal", item.refusal)
    ) if value is not None}


def _success(result: AttemptResult) -> tuple[str, dict]:
    if result.status is AttemptStatus.FINALIZED_WITHOUT_DELIVERY:
        raise _GatewayError(502, "delivery_unavailable")
    if result.status is not AttemptStatus.USAGE_RECORDED or result.evidence is None:
        raise _GatewayError(502, "attempt_requires_reconciliation")
    evidence = result.evidence
    if evidence.finish_reason is None or evidence.usage.counters is None:
        raise _GatewayError(502, "attempt_requires_reconciliation")
    return evidence.finish_reason, _usage(evidence.usage.counters)


def _canonical_chat(body: _ChatRequest) -> bytes:
    return json.dumps(
        body.model_dump(mode="json", exclude_none=True),
        ensure_ascii=True, sort_keys=True, separators=(",", ":"),
    ).encode("utf-8")


async def _read_chat(request: Request) -> _ChatRequest:
    if request.headers.get("content-type", "").split(";", 1)[0].strip().lower() != "application/json":
        raise _GatewayError(415, "json_required")
    data = bytearray()
    async for chunk in request.stream():
        if len(data) + len(chunk) > _REQUEST_BYTES:
            raise _GatewayError(413, "request_too_large")
        data.extend(chunk)
    try:
        value = _ChatRequest.model_validate(json.loads(data.decode("utf-8"), object_pairs_hook=_unique_object))
        if not value.stream and value.stream_options is not None:
            raise ValueError
        return value
    except (ValidationError, ValueError, RecursionError):
        raise _GatewayError(422, "invalid_chat_request") from None


def _sse(payload: dict) -> bytes:
    return b"data: " + json.dumps(payload, ensure_ascii=True, separators=(",", ":")).encode("utf-8") + b"\n\n"


async def _before_response(operation, *args):
    try:
        return await to_thread.run_sync(operation, *args)
    except OSError:
        raise _GatewayError(503, "core_unavailable") from None


class _ChatResponseStream(StreamingResponse):
    def __init__(self, attempt: OpenTextAttempt, base: dict, *, include_usage: bool) -> None:
        self._attempt = attempt
        self._events = attempt.events()
        self._body = self._frames(base, include_usage)
        super().__init__(self._body, media_type="text/event-stream", headers={
            "Cache-Control": "no-store", "X-Accel-Buffering": "no",
        })

    async def _frames(self, base: dict, include_usage: bool):
        try:
            while (item := await to_thread.run_sync(next, self._events, None)) is not None:
                if isinstance(item, ChatTextDelta):
                    yield _sse({**base, "choices": [{"index": 0, "delta": _delta(item), "finish_reason": None}]})
                    continue
                finish_reason, usage = _success(item)
                yield _sse({**base, "choices": [{"index": 0, "delta": {}, "finish_reason": finish_reason}]})
                if include_usage:
                    yield _sse({**base, "choices": [], "usage": usage})
                yield b"data: [DONE]\n\n"
                return
            yield _sse(_error("attempt_requires_reconciliation"))
        except _GatewayError as exc:
            yield _sse(_error(exc.code))
        except OSError:
            yield _sse(_error("accounting_unavailable"))

    async def __call__(self, scope, receive, send) -> None:
        try:
            await super().__call__(scope, receive, send)
        finally:
            with CancelScope(shield=True):
                try:
                    await self._body.aclose()
                    await to_thread.run_sync(self._events.close)
                finally:
                    await to_thread.run_sync(self._attempt.abandon)


def _full_completion(events: Iterator[ChatTextDelta | AttemptResult], base: dict) -> dict:
    content: list[str] = []
    refusal: list[str] = []
    for item in events:
        if isinstance(item, ChatTextDelta):
            if item.content is not None:
                content.append(item.content)
            if item.refusal is not None:
                refusal.append(item.refusal)
            continue
        finish_reason, usage = _success(item)
        message = {"role": "assistant", "content": "".join(content) if content else None}
        if refusal:
            message["refusal"] = "".join(refusal)
        return {**base, "choices": [{"index": 0, "message": message, "finish_reason": finish_reason}], "usage": usage}
    raise _GatewayError(502, "attempt_requires_reconciliation")


def create_isolated_gateway(
    core: IsolatedGatewayCore, transport: ChatTextTransport,
    *, outbox: AttemptEvidenceOutbox, clock: Callable[[], datetime] = partial(datetime.now, UTC),
    admission: CoreSendAdmission | None = None,
    dispatch_authority: CoreSendAuthority | None = None,
) -> FastAPI:
    """Supply explicitly isolated dependencies. No global app, live adapter or default credentials."""
    if admission is not None and dispatch_authority is not None:
        raise ValueError("Supply one isolated dispatch authority")
    authority = core if dispatch_authority is None else dispatch_authority

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        await to_thread.run_sync(outbox.recover, authority)
        yield

    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan)
    engine = GatewayRequestEngine(authority, transport, outbox=outbox, admission=admission)

    @app.exception_handler(_GatewayError)
    async def request_error(request: Request, error: _GatewayError):
        headers = {"WWW-Authenticate": "Bearer"} if error.status == 401 else {}
        return JSONResponse(_error(error.code), status_code=error.status, headers=headers)

    async def authenticate(request: Request) -> GatewayPrincipal:
        values = request.headers.getlist("authorization")
        scheme, _, token = values[0].partition(" ") if len(values) == 1 else ("", "", "")
        if scheme.lower() != "bearer" or not token or len(token) > 512 or any(char.isspace() for char in token):
            raise _GatewayError(401, "invalid_gateway_key")
        principal = await _before_response(core.authenticate_gateway_key, token)
        if principal is None or principal.environment != "test":
            raise _GatewayError(401, "invalid_gateway_key")
        return principal

    @app.get("/v1/models")
    async def list_models(request: Request):
        principal = await authenticate(request)
        models = await _before_response(core.visible_models, principal)
        return {"object": "list", "data": [
            {"id": card.id, "object": "model", "created": card.created, "owned_by": "studyweave"}
            for card in models
        ]}

    @app.post("/v1/chat/completions")
    async def chat(request: Request):
        principal = await authenticate(request)
        keys = request.headers.getlist("idempotency-key")
        if len(keys) != 1 or not _REQUEST_KEY.fullmatch(keys[0]):
            raise _GatewayError(400, "idempotency_key_required")
        body = await _read_chat(request)
        canonical = _canonical_chat(body)
        now = clock()
        with CancelScope(shield=True):
            route = await _before_response(core.plan_chat, principal, body.model, keys[0], canonical, now)
            if route is None:
                raise _GatewayError(404, "model_not_found")
            if (route.request.actor_id, route.request.scope.environment) != (principal.actor_id, principal.environment):
                raise _GatewayError(403, "route_scope_mismatch")
            if route.selected is not None and route.selected.deployment.kind is not ExecutionKind.LOCAL:
                raise _GatewayError(403, "isolated_model_required")
            if body.max_completion_tokens is not None and route.request.max_output_tokens > body.max_completion_tokens:
                raise _GatewayError(403, "route_token_limit_mismatch")
            run = await _before_response(partial(
                engine.open_text_attempt, route, canonical, attempt_id=uuid4().hex, now=clock()
            ))
        if isinstance(run, AttemptResult):
            raise _denied(run)
        base = {"id": "chatcmpl-" + uuid4().hex, "model": body.model, "created": int(now.timestamp())}
        if body.stream:
            return _ChatResponseStream(
                run, {**base, "object": "chat.completion.chunk"},
                include_usage=body.stream_options is not None and body.stream_options.include_usage,
            )
        events = run.events()
        try:
            return await _before_response(_full_completion, events, {**base, "object": "chat.completion"})
        finally:
            with CancelScope(shield=True):
                try:
                    await to_thread.run_sync(events.close)
                finally:
                    await to_thread.run_sync(run.abandon)

    return app
