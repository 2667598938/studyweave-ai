"""Coordinate one approved Chat attempt through the Core send authority."""

from collections.abc import Iterable
from contextlib import AbstractContextManager
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from hashlib import sha256
from typing import Protocol

from .chat_stream import ChatStreamEvidence, inspect_chat_text_stream
from .chat_usage import ChatTextUsageProfile, UsageStatus
from .routing import Candidate, RouteDecision, RouteRequest


@dataclass(frozen=True)
class PreparedTextStream:
    wire_payload: bytes
    adapter_revision: str
    usage_profile: ChatTextUsageProfile


@dataclass(frozen=True)
class AttemptProposal:
    attempt_id: str
    route: RouteDecision
    adapter_revision: str
    normalizer_revision: str
    wire_payload_sha256: str


@dataclass(frozen=True)
class SendPermit:
    permit_ref: str
    proposal: AttemptProposal


@dataclass(frozen=True)
class SendDenied:
    reason: str


@dataclass(frozen=True)
class ProviderStream:
    provider_request_id: str | None
    chunks: Iterable[bytes]


class AttemptStatus(StrEnum):
    NO_CANDIDATE = "NO_CANDIDATE"
    EXPIRED_DECISION = "EXPIRED_DECISION"
    SEND_DENIED = "SEND_DENIED"
    AWAIT_RECONCILIATION = "AWAIT_RECONCILIATION"
    USAGE_RECORDED = "USAGE_RECORDED"


@dataclass(frozen=True)
class AttemptResult:
    status: AttemptStatus
    reason: str | None = None
    evidence: ChatStreamEvidence | None = None


@dataclass(frozen=True)
class AttemptEvidence:
    permit: SendPermit
    provider_request_id: str | None
    status: AttemptStatus
    stream: ChatStreamEvidence | None = None


class CoreSendAuthority(Protocol):
    def consume_send_permit(self, proposal: AttemptProposal, now: datetime) -> SendPermit | SendDenied:
        """Atomically reauthorize, reserve and consume one send using authoritative state."""
        ...

    def record_attempt(self, evidence: AttemptEvidence) -> None:
        """Record provider usage evidence or keep the existing reservation under reconciliation."""
        ...


class ChatTextTransport(Protocol):
    def prepare(self, request: RouteRequest, candidate: Candidate, canonical_payload: bytes) -> PreparedTextStream:
        """Compile the payload without performing any I/O."""
        ...

    def send_stream(self, permit: SendPermit, wire_payload: bytes) -> AbstractContextManager[ProviderStream]:
        """Send once; report transport failures as OSError and close the response on exit."""
        ...


class GatewayRequestEngine:
    """Execute the evidence path for a single attempt using trusted service ports."""

    def __init__(self, authority: CoreSendAuthority, transport: ChatTextTransport) -> None:
        self._authority = authority
        self._transport = transport

    def collect_text_stream(
        self, route: RouteDecision, canonical_payload: bytes, *, attempt_id: str, now: datetime
    ) -> AttemptResult:
        if not attempt_id or now.utcoffset() is None or type(canonical_payload) is not bytes:
            raise ValueError("An attempt requires an ID, timezone and canonical byte payload")
        candidate = route.selected
        if candidate is None:
            return AttemptResult(AttemptStatus.NO_CANDIDATE, route.reason.value)
        if now >= candidate.expires_at:
            return AttemptResult(AttemptStatus.EXPIRED_DECISION)
        if sha256(canonical_payload).hexdigest() != route.request.payload_sha256:
            raise ValueError("Payload does not match the authorized route")
        prepared = self._transport.prepare(route.request, candidate, canonical_payload)
        if type(prepared.wire_payload) is not bytes or not prepared.adapter_revision:
            raise ValueError("Transport must supply immutable bytes and a registered adapter revision")
        proposal = AttemptProposal(
            attempt_id, route, prepared.adapter_revision, prepared.usage_profile.normalizer_revision,
            sha256(prepared.wire_payload).hexdigest(),
        )
        grant = self._authority.consume_send_permit(proposal, now)
        if isinstance(grant, SendDenied):
            return AttemptResult(AttemptStatus.SEND_DENIED, grant.reason)
        if not grant.permit_ref or grant.proposal != proposal:
            raise ValueError("Send authority returned a permit bound to a different attempt")

        try:
            with self._transport.send_stream(grant, prepared.wire_payload) as response:
                evidence = inspect_chat_text_stream(
                    response.chunks, prepared.usage_profile, expected_model=candidate.deployment.model_id
                )
                provider_request_id = response.provider_request_id
        except OSError:
            self._authority.record_attempt(AttemptEvidence(grant, None, AttemptStatus.AWAIT_RECONCILIATION))
            return AttemptResult(AttemptStatus.AWAIT_RECONCILIATION)

        status = (
            AttemptStatus.USAGE_RECORDED if evidence.usage.status is UsageStatus.KNOWN
            else AttemptStatus.AWAIT_RECONCILIATION
        )
        self._authority.record_attempt(AttemptEvidence(grant, provider_request_id, status, evidence))
        return AttemptResult(status, evidence=evidence)
