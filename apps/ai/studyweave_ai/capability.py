"""Select current capability evidence for an exact environment and model deployment."""

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from typing import Iterable

from .routing import Deployment


class EvidenceSource(StrEnum):
    PROVIDER_DECLARATION = "PROVIDER_DECLARATION"
    API_METADATA = "API_METADATA"
    SYNTHETIC_TEST = "SYNTHETIC_TEST"
    REAL_API_TEST = "REAL_API_TEST"
    HUMAN_EVALUATION = "HUMAN_EVALUATION"
    PRODUCTION_OBSERVATION = "PRODUCTION_OBSERVATION"


_OBSERVED = {
    EvidenceSource.REAL_API_TEST,
    EvidenceSource.HUMAN_EVALUATION,
    EvidenceSource.PRODUCTION_OBSERVATION,
}


class Observation(StrEnum):
    PASS = "PASS"
    FAIL = "FAIL"
    UNKNOWN = "UNKNOWN"


class CapabilityState(StrEnum):
    VERIFIED = "VERIFIED"
    FAILED = "FAILED"
    REPORTED_ONLY = "REPORTED_ONLY"
    UNKNOWN = "UNKNOWN"
    CONFLICT = "CONFLICT"


@dataclass(frozen=True)
class CapabilityEvidence:
    environment: str
    deployment: Deployment
    capability: str
    source: EvidenceSource
    observation: Observation
    evidence_ref: str
    observed_at: datetime
    expires_at: datetime

    def __post_init__(self) -> None:
        if not all((self.environment, self.capability, self.evidence_ref)) or not (
            self.observed_at.utcoffset() is not None and self.expires_at.utcoffset() is not None
            and self.observed_at < self.expires_at
        ):
            raise ValueError("Capability evidence requires an exact scope, source reference and validity window")
        object.__setattr__(self, "source", EvidenceSource(self.source))
        object.__setattr__(self, "observation", Observation(self.observation))


@dataclass(frozen=True)
class CapabilityDecision:
    capability: str
    state: CapabilityState
    evidence_refs: tuple[str, ...] = ()


class CapabilityRegistry:
    """Read an immutable evidence projection from the approved qualification store."""

    def __init__(self, records: Iterable[CapabilityEvidence]) -> None:
        self._records: dict[tuple[str, Deployment, str], list[CapabilityEvidence]] = {}
        identities: dict[str, CapabilityEvidence] = {}
        for record in records:
            existing = identities.get(record.evidence_ref)
            if existing is not None:
                if existing != record:
                    raise ValueError("A capability evidence reference cannot describe conflicting observations")
                continue
            identities[record.evidence_ref] = record
            key = (record.environment, record.deployment, record.capability)
            self._records.setdefault(key, []).append(record)

    def assess(
        self, environment: str, deployment: Deployment, required: Iterable[str], now: datetime
    ) -> tuple[CapabilityDecision, ...]:
        if now.utcoffset() is None or isinstance(required, str):
            raise ValueError("Assessment requires a timezone and explicit capability identifiers")
        return tuple(
            self._assess_one(
                capability,
                [record for record in self._records.get((environment, deployment, capability), ())
                 if record.observed_at <= now < record.expires_at],
            )
            for capability in sorted(set(required))
        )

    @staticmethod
    def _assess_one(capability: str, current: list[CapabilityEvidence]) -> CapabilityDecision:
        observed = [record for record in current if record.source in _OBSERVED]
        if not observed:
            refs = tuple(sorted(record.evidence_ref for record in current))
            reported = any(record.observation is not Observation.UNKNOWN for record in current)
            return CapabilityDecision(
                capability, CapabilityState.REPORTED_ONLY if reported else CapabilityState.UNKNOWN, refs
            )
        latest_at = max(record.observed_at for record in observed)
        latest = [record for record in observed if record.observed_at == latest_at]
        results = {record.observation for record in latest}
        if len(results) > 1:
            state = CapabilityState.CONFLICT
        else:
            state = {
                Observation.PASS: CapabilityState.VERIFIED,
                Observation.FAIL: CapabilityState.FAILED,
                Observation.UNKNOWN: CapabilityState.UNKNOWN,
            }[latest[0].observation]
        return CapabilityDecision(capability, state, tuple(sorted(record.evidence_ref for record in latest)))
