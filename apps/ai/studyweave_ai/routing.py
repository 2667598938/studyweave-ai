"""Select qualified deployments from scoped Core projections without sending requests."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from string import hexdigits
from typing import Iterable


class ExecutionKind(StrEnum):
    LOCAL = "LOCAL"
    EXTERNAL = "EXTERNAL"


@dataclass(frozen=True, order=True)
class Deployment:
    provider_id: str
    channel_id: str
    model_id: str
    revision: str
    kind: ExecutionKind

    def __post_init__(self) -> None:
        if not all((self.provider_id, self.channel_id, self.model_id, self.revision)):
            raise ValueError("A deployment requires an exact provider, channel, model and revision")
        object.__setattr__(self, "kind", ExecutionKind(self.kind))


@dataclass(frozen=True)
class RouteScope:
    environment: str
    project_id: str
    project_revision: str
    task_kind: str
    stage: str
    risk: str

    def __post_init__(self) -> None:
        if not all((self.environment, self.project_id, self.project_revision, self.task_kind, self.stage, self.risk)):
            raise ValueError("A route scope requires a project revision and exact task stage")


@dataclass(frozen=True)
class RouteRequest:
    scope: RouteScope
    execution_id: str
    payload_sha256: str
    required_capabilities: frozenset[str]
    input_tokens: int
    max_output_tokens: int
    actor_id: str = field(kw_only=True)
    task_id: str | None = None
    task_revision: str | None = None
    requested_deployment: Deployment | None = None
    allow_fallback: bool = False
    allow_external: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, "required_capabilities", frozenset(self.required_capabilities))
        if not self.execution_id or not self.actor_id.strip() or not (
            _integer_between(self.input_tokens, 0) and _integer_between(self.max_output_tokens, 1)
        ):
            raise ValueError("A route requires an execution ID and valid token bounds")
        if self.task_id is not None or self.task_revision is not None:
            if not (self.task_id and self.task_id.strip() and self.task_revision and self.task_revision.strip()):
                raise ValueError("A provided task requires both identity and revision")
        if type(self.allow_external) is not bool or type(self.allow_fallback) is not bool:
            raise ValueError("Routing authorization flags must be booleans")
        if len(self.payload_sha256) != 64 or any(char not in hexdigits for char in self.payload_sha256):
            raise ValueError("A route requires a canonical payload SHA-256 digest")
        object.__setattr__(self, "payload_sha256", self.payload_sha256.lower())


@dataclass(frozen=True)
class RoutePolicy:
    scope: RouteScope
    revision: str
    allowed_deployments: frozenset[Deployment]
    approved_backups: frozenset[Deployment]
    min_quality_bps: int
    currency: str

    def __post_init__(self) -> None:
        object.__setattr__(self, "allowed_deployments", frozenset(self.allowed_deployments))
        object.__setattr__(self, "approved_backups", frozenset(self.approved_backups))
        if not self.approved_backups <= self.allowed_deployments:
            raise ValueError("Backup deployments must also be allowed in the route policy")
        if not _integer_between(self.min_quality_bps, 0, 10_000) or not self.revision or not self.currency:
            raise ValueError("A route policy requires valid quality, currency and revision")


@dataclass(frozen=True)
class Qualification:
    """Approved evaluation projection for the exact deployment and task scope."""

    scope: RouteScope
    deployment: Deployment
    evidence_ref: str
    valid_from: datetime
    expires_at: datetime
    capabilities: frozenset[str]
    quality_bps: int
    reliability_bps: int
    context_tokens: int
    max_output_tokens: int

    def __post_init__(self) -> None:
        object.__setattr__(self, "capabilities", frozenset(self.capabilities))
        if not self.evidence_ref or not (
            _aware(self.valid_from) and _aware(self.expires_at) and self.valid_from < self.expires_at
        ):
            raise ValueError("Qualification requires an evidence reference and validity window")
        if not (
            _integer_between(self.quality_bps, 0, 10_000) and _integer_between(self.reliability_bps, 0, 10_000)
            and _integer_between(self.context_tokens, 1)
            and _integer_between(self.max_output_tokens, 1, self.context_tokens)
        ):
            raise ValueError("Invalid qualification score or token capacity")


@dataclass(frozen=True)
class PriceCeiling:
    quote_ref: str
    currency: str
    micros: int

    def __post_init__(self) -> None:
        if not self.quote_ref or not self.currency or not _integer_between(self.micros, 0):
            raise ValueError("A cost ceiling requires a quote, currency and nonnegative amount")


@dataclass(frozen=True)
class RoutingOffer:
    """Core authorization, health and priced budget projection for one execution.

    This projection supports ranking. A separate current send permit and budget
    reservation are required at dispatch.
    """

    request: RouteRequest
    policy_revision: str
    qualification: Qualification
    expires_at: datetime
    authorized: bool
    available: bool
    budget_eligible: bool
    price: PriceCeiling | None
    latency_ms: int

    def __post_init__(self) -> None:
        if not _aware(self.expires_at) or not _integer_between(self.latency_ms, 0):
            raise ValueError("Invalid offer expiry or latency")
        if any(type(flag) is not bool for flag in (self.authorized, self.available, self.budget_eligible)):
            raise ValueError("Offer gates must be booleans")


class Reason(StrEnum):
    QUALITY_FIRST = "QUALITY_FIRST"
    EXPLICIT_SELECTION = "EXPLICIT_SELECTION"
    APPROVED_BACKUP_SELECTED = "APPROVED_BACKUP_SELECTED"
    POLICY_SCOPE_MISMATCH = "POLICY_SCOPE_MISMATCH"
    POLICY_CHANGED = "POLICY_CHANGED"
    NO_ELIGIBLE_DEPLOYMENT = "NO_ELIGIBLE_DEPLOYMENT"
    NO_ELIGIBLE_BACKUP = "NO_ELIGIBLE_BACKUP"
    FALLBACK_NOT_AUTHORIZED = "FALLBACK_NOT_AUTHORIZED"
    ATTEMPT_NOT_RETRYABLE = "ATTEMPT_NOT_RETRYABLE"
    AWAIT_RECONCILIATION = "AWAIT_RECONCILIATION"
    MISSING_OFFER = "MISSING_OFFER"
    CONFLICTING_OFFERS = "CONFLICTING_OFFERS"
    OFFER_EXPIRED = "OFFER_EXPIRED"
    NOT_AUTHORIZED = "NOT_AUTHORIZED"
    EXTERNAL_PROCESSING_NOT_ALLOWED = "EXTERNAL_PROCESSING_NOT_ALLOWED"
    NOT_AVAILABLE = "NOT_AVAILABLE"
    BUDGET_BLOCKED = "BUDGET_BLOCKED"
    PRICE_UNKNOWN = "PRICE_UNKNOWN"
    CURRENCY_MISMATCH = "CURRENCY_MISMATCH"
    QUALIFICATION_NOT_CURRENT = "QUALIFICATION_NOT_CURRENT"
    CAPABILITY_UNVERIFIED = "CAPABILITY_UNVERIFIED"
    QUALITY_BELOW_MINIMUM = "QUALITY_BELOW_MINIMUM"
    TOKEN_LIMIT = "TOKEN_LIMIT"


class FailureCode(StrEnum):
    TIMEOUT = "TIMEOUT"
    RATE_LIMIT = "RATE_LIMIT"
    QUOTA_EXHAUSTED = "QUOTA_EXHAUSTED"
    UNAVAILABLE = "UNAVAILABLE"
    OTHER = "OTHER"


class DispatchOutcome(StrEnum):
    CONFIRMED_NOT_SENT = "CONFIRMED_NOT_SENT"
    CONFIRMED_REJECTED = "CONFIRMED_REJECTED"
    UNKNOWN = "UNKNOWN"
    OUTPUT_STARTED = "OUTPUT_STARTED"


@dataclass(frozen=True)
class AttemptFailure:
    execution_id: str
    deployment: Deployment
    code: FailureCode
    outcome: DispatchOutcome
    evidence_ref: str


@dataclass(frozen=True)
class Candidate:
    deployment: Deployment
    evidence_ref: str
    price: PriceCeiling
    quality_bps: int
    reliability_bps: int
    latency_ms: int
    expires_at: datetime


@dataclass(frozen=True)
class RouteDecision:
    request: RouteRequest
    policy_revision: str
    reason: Reason
    ranked: tuple[Candidate, ...] = ()
    excluded: tuple[tuple[Deployment, Reason], ...] = ()
    failure_history: tuple[AttemptFailure, ...] = ()

    @property
    def selected(self) -> Candidate | None:
        return self.ranked[0] if self.ranked else None


def _aware(value: datetime) -> bool:
    return value.utcoffset() is not None


def _integer_between(value: int, minimum: int, maximum: int | None = None) -> bool:
    return type(value) is int and minimum <= value and (maximum is None or value <= maximum)


class ModelRouter:
    def select(
        self, request: RouteRequest, policy: RoutePolicy, offers: Iterable[RoutingOffer], now: datetime
    ) -> RouteDecision:
        return self._rank(request, policy, offers, now, ())

    def failover(
        self, prior: RouteDecision, failure: AttemptFailure, policy: RoutePolicy,
        offers: Iterable[RoutingOffer], now: datetime,
    ) -> RouteDecision:
        if (
            prior.selected is None or prior.selected.deployment != failure.deployment
            or prior.request.execution_id != failure.execution_id or not failure.evidence_ref
        ):
            raise ValueError("Failure evidence must identify the selected deployment and execution")
        request = prior.request
        history = (*prior.failure_history, failure)
        if failure.outcome is DispatchOutcome.UNKNOWN:
            return RouteDecision(request, prior.policy_revision, Reason.AWAIT_RECONCILIATION,
                                 failure_history=history)
        if failure.outcome not in {
            DispatchOutcome.CONFIRMED_NOT_SENT, DispatchOutcome.CONFIRMED_REJECTED
        } or failure.code not in {
            FailureCode.TIMEOUT, FailureCode.RATE_LIMIT, FailureCode.QUOTA_EXHAUSTED,
            FailureCode.UNAVAILABLE
        }:
            return RouteDecision(request, prior.policy_revision, Reason.ATTEMPT_NOT_RETRYABLE,
                                 failure_history=history)
        if not request.allow_fallback:
            return RouteDecision(request, prior.policy_revision, Reason.FALLBACK_NOT_AUTHORIZED,
                                 failure_history=history)
        if prior.policy_revision != policy.revision or request.scope != policy.scope:
            return RouteDecision(request, prior.policy_revision, Reason.POLICY_CHANGED,
                                 failure_history=history)
        return self._rank(request, policy, offers, now, history)

    def _rank(
        self, request: RouteRequest, policy: RoutePolicy, offers: Iterable[RoutingOffer],
        now: datetime, history: tuple[AttemptFailure, ...],
    ) -> RouteDecision:
        if not _aware(now):
            raise ValueError("Selection time requires a timezone")
        if request.scope != policy.scope:
            return RouteDecision(request, policy.revision, Reason.POLICY_SCOPE_MISMATCH)

        eligible = policy.allowed_deployments
        if history:
            eligible = policy.approved_backups - {attempt.deployment for attempt in history}
        elif request.requested_deployment is not None:
            eligible = eligible & {request.requested_deployment}

        matching: dict[Deployment, list[RoutingOffer]] = {}
        for offer in offers:
            evidence = offer.qualification
            if (
                offer.request == request and offer.policy_revision == policy.revision
                and evidence.scope == request.scope and evidence.deployment in eligible
            ):
                matching.setdefault(evidence.deployment, []).append(offer)

        ranked, excluded = [], []
        for deployment in sorted(eligible):
            entries = matching.get(deployment, ())
            if not entries:
                excluded.append((deployment, Reason.MISSING_OFFER))
                continue
            if len(entries) != 1:
                excluded.append((deployment, Reason.CONFLICTING_OFFERS))
                continue
            offer = entries[0]
            reason = self._exclude(request, policy, offer, now)
            if reason is not None:
                excluded.append((deployment, reason))
                continue
            evidence = offer.qualification
            assert offer.price is not None
            ranked.append(Candidate(
                deployment, evidence.evidence_ref, offer.price, evidence.quality_bps,
                evidence.reliability_bps, offer.latency_ms, min(evidence.expires_at, offer.expires_at)
            ))

        ranked.sort(key=lambda candidate: (
            candidate.deployment.kind is ExecutionKind.EXTERNAL,
            -candidate.quality_bps, -candidate.reliability_bps, candidate.price.micros,
            candidate.latency_ms, candidate.deployment
        ))
        if history:
            reason = Reason.APPROVED_BACKUP_SELECTED if ranked else Reason.NO_ELIGIBLE_BACKUP
        elif not ranked:
            reason = Reason.NO_ELIGIBLE_DEPLOYMENT
        else:
            reason = Reason.EXPLICIT_SELECTION if request.requested_deployment else Reason.QUALITY_FIRST
        return RouteDecision(request, policy.revision, reason, tuple(ranked), tuple(excluded), history)

    @staticmethod
    def _exclude(
        request: RouteRequest, policy: RoutePolicy, offer: RoutingOffer, now: datetime
    ) -> Reason | None:
        evidence = offer.qualification
        if now >= offer.expires_at:
            return Reason.OFFER_EXPIRED
        if not offer.authorized:
            return Reason.NOT_AUTHORIZED
        if evidence.deployment.kind is ExecutionKind.EXTERNAL and not request.allow_external:
            return Reason.EXTERNAL_PROCESSING_NOT_ALLOWED
        if not offer.available:
            return Reason.NOT_AVAILABLE
        if not offer.budget_eligible:
            return Reason.BUDGET_BLOCKED
        if offer.price is None:
            return Reason.PRICE_UNKNOWN
        if offer.price.currency != policy.currency:
            return Reason.CURRENCY_MISMATCH
        if not evidence.valid_from <= now < evidence.expires_at:
            return Reason.QUALIFICATION_NOT_CURRENT
        if not request.required_capabilities <= evidence.capabilities:
            return Reason.CAPABILITY_UNVERIFIED
        if evidence.quality_bps < policy.min_quality_bps:
            return Reason.QUALITY_BELOW_MINIMUM
        if (
            request.max_output_tokens > evidence.max_output_tokens
            or request.input_tokens + request.max_output_tokens > evidence.context_tokens
        ):
            return Reason.TOKEN_LIMIT
        return None
