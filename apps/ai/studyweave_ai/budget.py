"""Check current Core budget projections before ranking a C5 model offer.

Holds and cost facts are owned and updated by Core. This module only compares
known outstanding commitments and the next quote to the configured ceilings.
"""

from dataclasses import dataclass, replace
from datetime import UTC, datetime, time, timedelta, tzinfo
from enum import StrEnum
from typing import Iterable

from .routing import RoutingOffer


MICROS_PER_YUAN = 1_000_000


class Dimension(StrEnum):
    C5 = "C5"
    PROJECT = "PROJECT"
    TASK = "TASK"
    MODEL = "MODEL"
    PROVIDER = "PROVIDER"


class Period(StrEnum):
    DAY = "DAY"
    MONTH = "MONTH"
    LIFETIME = "LIFETIME"


@dataclass(frozen=True)
class BudgetScope:
    dimension: Dimension
    environment: str | None = None
    project_id: str | None = None
    task_id: str | None = None
    provider_id: str | None = None
    model_id: str | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "dimension", Dimension(self.dimension))
        required = {
            Dimension.C5: (),
            Dimension.PROJECT: ("environment", "project_id"),
            Dimension.TASK: ("environment", "project_id", "task_id"),
            Dimension.MODEL: ("environment", "provider_id", "model_id"),
            Dimension.PROVIDER: ("environment", "provider_id"),
        }[self.dimension]
        fields = ("environment", "project_id", "task_id", "provider_id", "model_id")
        for name in fields:
            value = getattr(self, name)
            if name in required and (not isinstance(value, str) or not value.strip()):
                raise ValueError(f"{self.dimension} budget requires {name}")
            if name not in required and value is not None:
                raise ValueError(f"{name} does not belong to a {self.dimension} budget")


def _require_amount(value: int) -> None:
    if type(value) is not int or value < 0:
        raise ValueError("Budget amounts must be nonnegative integer microcurrency")


@dataclass(frozen=True)
class BudgetLimit:
    scope: BudgetScope
    period: Period
    currency: str
    cap_micros: int
    warning_micros: int | None = None

    def __post_init__(self) -> None:
        _require_amount(self.cap_micros)
        if self.warning_micros is not None:
            _require_amount(self.warning_micros)
            if self.warning_micros > self.cap_micros:
                raise ValueError("Budget warning exceeds its cap")
        if not self.currency:
            raise ValueError("Budget currency is required")


C5_MODEL_USAGE = BudgetLimit(
    BudgetScope(Dimension.C5), Period.LIFETIME, "CNY", 300 * MICROS_PER_YUAN, 240 * MICROS_PER_YUAN
)


@dataclass(frozen=True)
class BudgetSnapshot:
    scope: BudgetScope
    period: Period
    period_key: str
    currency: str
    observed_at: datetime
    expires_at: datetime
    spent_micros: int | None
    held_micros: int | None
    unbounded_pending: bool = False

    def __post_init__(self) -> None:
        if not self.period_key or not self.currency or not (
            self.observed_at.utcoffset() is not None and self.expires_at.utcoffset() is not None
            and self.observed_at < self.expires_at
        ):
            raise ValueError("Budget snapshot requires a currency, period and validity window")
        for amount in (self.spent_micros, self.held_micros):
            if amount is not None:
                _require_amount(amount)


class BudgetReason(StrEnum):
    WITHIN_LIMIT = "WITHIN_LIMIT"
    WARNING = "WARNING"
    LIMIT_EXCEEDED = "LIMIT_EXCEEDED"
    PRICE_UNKNOWN = "PRICE_UNKNOWN"
    CURRENCY_MISMATCH = "CURRENCY_MISMATCH"
    SNAPSHOT_NOT_CURRENT = "SNAPSHOT_NOT_CURRENT"
    SNAPSHOT_CONFLICT = "SNAPSHOT_CONFLICT"
    COST_UNBOUNDED = "COST_UNBOUNDED"


@dataclass(frozen=True)
class BudgetCheck:
    limit: BudgetLimit
    reason: BudgetReason
    projected_micros: int | None = None
    expires_at: datetime | None = None


@dataclass(frozen=True)
class BudgetResult:
    checks: tuple[BudgetCheck, ...]

    @property
    def allowed(self) -> bool:
        return all(check.reason in {BudgetReason.WITHIN_LIMIT, BudgetReason.WARNING} for check in self.checks)


class C5BudgetEvaluator:
    def __init__(self, limits: Iterable[BudgetLimit] = (), *, window_timezone: tzinfo = UTC) -> None:
        self._limits = (C5_MODEL_USAGE, *limits)
        self._window_timezone = window_timezone
        keys = {(limit.scope, limit.period) for limit in self._limits}
        if len(keys) != len(self._limits) or any(
            limit.scope.dimension is Dimension.C5 for limit in self._limits[1:]
        ):
            raise ValueError("Duplicate limits and C5 overrides are not allowed")

    def check_offer(
        self, offer: RoutingOffer, snapshots: Iterable[BudgetSnapshot], now: datetime
    ) -> tuple[RoutingOffer, BudgetResult]:
        """Return an offer with additional restrictions and a per-bucket explanation."""
        if now.utcoffset() is None:
            raise ValueError("Budget admission requires a timezone")
        project = offer.request.scope
        task_id = offer.request.task_id
        deployment = offer.qualification.deployment
        scopes = {
            C5_MODEL_USAGE.scope,
            BudgetScope(Dimension.PROJECT, project.environment, project_id=project.project_id),
            BudgetScope(Dimension.MODEL, project.environment, provider_id=deployment.provider_id,
                        model_id=deployment.model_id),
            BudgetScope(Dimension.PROVIDER, project.environment, provider_id=deployment.provider_id),
        }
        if task_id is not None:
            scopes.add(BudgetScope(Dimension.TASK, project.environment, project.project_id, task_id))

        local_date = now.astimezone(self._window_timezone).date()
        period_keys = {
            Period.DAY: local_date.isoformat(),
            Period.MONTH: local_date.isoformat()[:7],
            Period.LIFETIME: "lifetime",
        }
        next_day = local_date + timedelta(days=1)
        next_month = (local_date.replace(day=28) + timedelta(days=4)).replace(day=1)
        period_ends = {
            Period.DAY: datetime.combine(next_day, time.min, self._window_timezone),
            Period.MONTH: datetime.combine(next_month, time.min, self._window_timezone),
            Period.LIFETIME: None,
        }
        by_key: dict[tuple[BudgetScope, Period], list[BudgetSnapshot]] = {}
        for snapshot in snapshots:
            if snapshot.scope in scopes and snapshot.period_key == period_keys[snapshot.period]:
                by_key.setdefault((snapshot.scope, snapshot.period), []).append(snapshot)
        result = BudgetResult(tuple(
            self._check_limit(offer, limit, by_key.get((limit.scope, limit.period), []),
                              now, period_ends[limit.period])
            for limit in self._limits if limit.scope in scopes
        ))
        checked_until = min(
            (offer.expires_at, *(check.expires_at for check in result.checks if check.expires_at is not None))
        )
        return replace(offer, expires_at=checked_until,
                       budget_eligible=offer.budget_eligible and result.allowed), result

    @staticmethod
    def _check_limit(
        offer: RoutingOffer, limit: BudgetLimit, snapshots: list[BudgetSnapshot], now: datetime,
        period_end: datetime | None,
    ) -> BudgetCheck:
        if offer.price is None:
            return BudgetCheck(limit, BudgetReason.PRICE_UNKNOWN)
        if offer.price.currency != limit.currency:
            return BudgetCheck(limit, BudgetReason.CURRENCY_MISMATCH)
        if len(snapshots) > 1:
            return BudgetCheck(limit, BudgetReason.SNAPSHOT_CONFLICT)
        if not snapshots or not snapshots[0].observed_at <= now < snapshots[0].expires_at:
            return BudgetCheck(limit, BudgetReason.SNAPSHOT_NOT_CURRENT)
        snapshot = snapshots[0]
        if snapshot.currency != limit.currency:
            return BudgetCheck(limit, BudgetReason.CURRENCY_MISMATCH)
        if snapshot.unbounded_pending or snapshot.spent_micros is None or snapshot.held_micros is None:
            return BudgetCheck(limit, BudgetReason.COST_UNBOUNDED)
        projected = snapshot.spent_micros + snapshot.held_micros + offer.price.micros
        if projected > limit.cap_micros:
            reason = BudgetReason.LIMIT_EXCEEDED
        elif limit.warning_micros is not None and projected >= limit.warning_micros:
            reason = BudgetReason.WARNING
        else:
            reason = BudgetReason.WITHIN_LIMIT
        expires_at = min(snapshot.expires_at, period_end) if period_end is not None else snapshot.expires_at
        return BudgetCheck(limit, reason, projected, expires_at)
