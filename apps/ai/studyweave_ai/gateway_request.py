"""Coordinate one approved Chat attempt through the Core send authority."""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from contextlib import AbstractContextManager
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from hashlib import sha256
from threading import Lock
from typing import Protocol

from .chat_stream import ChatStreamEvidence, ChatTextDelta, iter_chat_text_stream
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
    FINALIZED_WITHOUT_DELIVERY = "FINALIZED_WITHOUT_DELIVERY"


class CoreEvidenceReceipt(StrEnum):
    FINAL_WITHOUT_DELIVERY = "FINAL_WITHOUT_DELIVERY"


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


class CoreSendAdmission(Protocol):
    def consume_send_permit(self, proposal: AttemptProposal, now: datetime) -> SendPermit | SendDenied:
        """Atomically reauthorize, reserve and consume one send using authoritative state."""
        ...


class CoreSendAuthority(CoreSendAdmission, Protocol):
    def record_attempt(self, evidence: AttemptEvidence) -> bool | CoreEvidenceReceipt:
        """Idempotently confirm settlement; normalize missing replies to OSError."""
        ...


class AttemptEvidenceOutbox(Protocol):
    def register(self, permit: SendPermit) -> None:
        """Durably register the grant before entering transport."""
        ...

    def stage(self, evidence: AttemptEvidence) -> None:
        """Durably record an immutable provider observation."""
        ...

    def deliver(self, attempt_id: str, permit_ref: str, authority: CoreSendAuthority) -> bool | CoreEvidenceReceipt:
        """Deliver staged evidence without touching provider transport."""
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

    def __init__(
        self, authority: CoreSendAuthority, transport: ChatTextTransport, *, outbox: AttemptEvidenceOutbox,
        admission: CoreSendAdmission | None = None,
    ) -> None:
        self._authority = authority
        self._transport = transport
        self._outbox = outbox
        self._admission = authority if admission is None else admission

    def collect_text_stream(
        self, route: RouteDecision, canonical_payload: bytes, *, attempt_id: str, now: datetime
    ) -> AttemptResult:
        attempt = self.open_text_attempt(route, canonical_payload, attempt_id=attempt_id, now=now)
        if isinstance(attempt, AttemptResult):
            return attempt
        for item in attempt.events():
            if isinstance(item, AttemptResult):
                return item
        raise RuntimeError("Chat attempt did not produce a terminal result")

    def open_text_attempt(
        self, route: RouteDecision, canonical_payload: bytes, *, attempt_id: str, now: datetime
    ) -> AttemptResult | OpenTextAttempt:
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
        grant = self._admission.consume_send_permit(proposal, now)
        if isinstance(grant, SendDenied):
            return AttemptResult(AttemptStatus.SEND_DENIED, grant.reason)
        if not grant.permit_ref or grant.proposal != proposal:
            raise ValueError("Send authority returned a permit bound to a different attempt")
        self._outbox.register(grant)
        return OpenTextAttempt(
            self._authority, self._transport, self._outbox, grant, prepared, candidate.deployment.model_id
        )


class OpenTextAttempt:
    """One consumed send permit, owned by a single response iterator."""

    def __init__(
        self, authority: CoreSendAuthority, transport: ChatTextTransport, outbox: AttemptEvidenceOutbox,
        grant: SendPermit, prepared: PreparedTextStream, expected_model: str,
    ) -> None:
        self._authority = authority
        self._transport = transport
        self._outbox = outbox
        self._grant = grant
        self._prepared = prepared
        self._expected_model = expected_model
        self._started = False
        self._abandoned = False
        self._provider_request_id: str | None = None
        self._lock = Lock()

    def events(self) -> Iterator[ChatTextDelta | AttemptResult]:
        with self._lock:
            if self._started or self._abandoned:
                raise RuntimeError("A consumed send permit cannot start another stream")
            self._started = True
        outcome = AttemptResult(AttemptStatus.AWAIT_RECONCILIATION)
        try:
            with self._transport.send_stream(self._grant, self._prepared.wire_payload) as response:
                self._provider_request_id = response.provider_request_id
                for item in iter_chat_text_stream(
                    response.chunks, self._prepared.usage_profile, expected_model=self._expected_model
                ):
                    if isinstance(item, ChatStreamEvidence):
                        status = (
                            AttemptStatus.USAGE_RECORDED if item.usage.status is UsageStatus.KNOWN
                            else AttemptStatus.AWAIT_RECONCILIATION
                        )
                        outcome = AttemptResult(status, evidence=item)
                        # Preserve verified evidence even if resource close fails
                        # or the worker stops before the Core receipt arrives.
                        self._outbox.stage(self._observation(outcome))
                    else:
                        yield item
        except OSError:
            pass
        finally:
            settled = self._record(outcome)
        if settled is CoreEvidenceReceipt.FINAL_WITHOUT_DELIVERY:
            outcome = AttemptResult(AttemptStatus.FINALIZED_WITHOUT_DELIVERY, evidence=outcome.evidence)
        elif outcome.status is AttemptStatus.USAGE_RECORDED and not settled:
            outcome = AttemptResult(AttemptStatus.AWAIT_RECONCILIATION, evidence=outcome.evidence)
        yield outcome

    def abandon(self) -> None:
        """Keep the hold unresolved if the response body never started."""
        with self._lock:
            if self._started:
                # The stream iterator is the owner of the final observation.
                # Its close path will either retain usage or record interruption.
                return
            if self._abandoned:
                return
            self._abandoned = True
        self._record(AttemptResult(AttemptStatus.AWAIT_RECONCILIATION))

    def _observation(self, outcome: AttemptResult) -> AttemptEvidence:
        return AttemptEvidence(self._grant, self._provider_request_id, outcome.status, outcome.evidence)

    def _record(self, outcome: AttemptResult) -> bool | CoreEvidenceReceipt:
        self._outbox.stage(self._observation(outcome))
        return self._outbox.deliver(self._grant.proposal.attempt_id, self._grant.permit_ref, self._authority)
