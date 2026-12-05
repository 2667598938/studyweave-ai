"""Parse and compare scoped model discovery observations without updating a catalog."""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from hashlib import sha256
from json import dumps
from string import hexdigits


_MAX_MODELS = 10_000
_MAX_TEXT = 1_024


def _opaque_text(value: object) -> bool:
    return (
        isinstance(value, str) and bool(value.strip()) and len(value) <= _MAX_TEXT
        and not any(ord(char) < 32 or 127 <= ord(char) <= 159 for char in value)
    )


@dataclass(frozen=True, kw_only=True)
class DiscoveryScope:
    environment: str
    provider_id: str
    endpoint_profile_id: str
    endpoint_revision: str
    credential_scope_id: str
    credential_revision: str

    def __post_init__(self) -> None:
        fields = (
            self.environment, self.provider_id, self.endpoint_profile_id, self.endpoint_revision,
            self.credential_scope_id, self.credential_revision,
        )
        if not all(map(_opaque_text, fields)):
            raise ValueError("Discovery requires an exact environment and credentialed endpoint scope")


@dataclass(frozen=True)
class ModelObservation:
    """Upstream-reported identity and metadata, with no capability or eligibility claim."""

    model_id: str
    metadata_sha256: str
    reported_revision: str | None = None

    def __post_init__(self) -> None:
        if not _opaque_text(self.model_id):
            raise ValueError("Invalid upstream model ID")
        if self.reported_revision is not None and not _opaque_text(self.reported_revision):
            raise ValueError("Invalid reported model revision")
        if len(self.metadata_sha256) != 64 or any(char not in hexdigits for char in self.metadata_sha256):
            raise ValueError("Invalid metadata digest")
        object.__setattr__(self, "metadata_sha256", self.metadata_sha256.lower())


class SnapshotStatus(StrEnum):
    COMPLETE = "COMPLETE"
    PARTIAL = "PARTIAL"
    FAILED = "FAILED"
    EMPTY = "EMPTY"
    INVALID = "INVALID"


def _distinct_models(models: tuple[ModelObservation, ...]) -> bool:
    return len(models) == len({model.model_id for model in models})


@dataclass(frozen=True)
class DiscoverySnapshot:
    scope: DiscoveryScope
    sequence: int
    observed_at: datetime
    source_ref: str
    status: SnapshotStatus
    models: tuple[ModelObservation, ...] = ()

    def __post_init__(self) -> None:
        models = tuple(self.models)
        object.__setattr__(self, "models", models)
        if type(self.sequence) is not int or self.sequence <= 0:
            raise ValueError("Discovery sequence must be a positive integer")
        if self.observed_at.utcoffset() is None or not _opaque_text(self.source_ref):
            raise ValueError("Discovery requires a timestamp and an opaque evidence reference")
        if not _distinct_models(models) or (self.status is SnapshotStatus.COMPLETE and not models):
            raise ValueError("A complete snapshot requires distinct, nonempty model observations")
        if models and self.status not in {SnapshotStatus.COMPLETE, SnapshotStatus.PARTIAL}:
            raise ValueError("An unusable provider response cannot supply observations")


def _model_observation(row: object) -> ModelObservation:
    if not isinstance(row, Mapping) or row.get("object") != "model" or not _opaque_text(row.get("id")):
        raise ValueError("Invalid model object")
    revision = row.get("revision")
    owner = row.get("owned_by")
    created = row.get("created")
    if revision is not None and not _opaque_text(revision):
        raise ValueError("Invalid model revision")
    if owner is not None and not _opaque_text(owner):
        raise ValueError("Invalid model owner")
    if created is not None and (type(created) is not int or not 0 <= created < 2**63):
        raise ValueError("Invalid model creation time")
    canonical = dumps([created, owner, revision], ensure_ascii=True, separators=(",", ":"))
    return ModelObservation(row["id"], sha256(canonical.encode("ascii")).hexdigest(), revision)


def parse_models_snapshot(
    scope: DiscoveryScope, sequence: int, observed_at: datetime, source_ref: str,
    payload: Mapping[str, object] | None, *, complete: bool,
) -> DiscoverySnapshot:
    """Parse an OpenAI-compatible aggregate collected by a trusted discovery worker.

    The worker decides completeness after validating transport and pagination. A
    provider's indication of more pages can further restrict that decision.
    """
    if type(complete) is not bool:
        raise ValueError("Discovery completeness must be supplied by the collector")
    if payload is None:
        return DiscoverySnapshot(scope, sequence, observed_at, source_ref, SnapshotStatus.FAILED)
    if not isinstance(payload, Mapping) or payload.get("object") != "list":
        return DiscoverySnapshot(scope, sequence, observed_at, source_ref, SnapshotStatus.INVALID)
    rows = payload.get("data")
    has_more = payload.get("has_more", False)
    if not isinstance(rows, list) or len(rows) > _MAX_MODELS or type(has_more) is not bool:
        return DiscoverySnapshot(scope, sequence, observed_at, source_ref, SnapshotStatus.INVALID)
    complete = complete and not has_more
    if not rows:
        status = SnapshotStatus.EMPTY if complete else SnapshotStatus.PARTIAL
        return DiscoverySnapshot(scope, sequence, observed_at, source_ref, status)
    try:
        observations = tuple(_model_observation(row) for row in rows)
        if not _distinct_models(observations):
            raise ValueError("Duplicate model IDs")
    except ValueError:
        return DiscoverySnapshot(scope, sequence, observed_at, source_ref, SnapshotStatus.INVALID)
    status = SnapshotStatus.COMPLETE if complete else SnapshotStatus.PARTIAL
    return DiscoverySnapshot(scope, sequence, observed_at, source_ref, status, observations)


@dataclass(frozen=True)
class CatalogProjection:
    """Trusted catalog read model and latest recorded discovery sequence for the active scope."""

    scope: DiscoveryScope
    latest_sequence: int
    models: tuple[ModelObservation, ...] = ()

    def __post_init__(self) -> None:
        models = tuple(self.models)
        object.__setattr__(self, "models", models)
        if type(self.latest_sequence) is not int or self.latest_sequence < 0:
            raise ValueError("Catalog sequence must be a nonnegative integer")
        if not _distinct_models(models):
            raise ValueError("Catalog projection contains duplicate model IDs")


class DiffKind(StrEnum):
    ADDED = "ADDED"
    CHANGED = "CHANGED"
    UNCHANGED = "UNCHANGED"
    MISSING = "MISSING"


class CandidateState(StrEnum):
    DRAFT = "DRAFT"


@dataclass(frozen=True)
class DiscoveryChange:
    kind: DiffKind
    model_id: str
    previous: ModelObservation | None
    observed: ModelObservation | None
    proposed_state: CandidateState | None = None


class DiffStatus(StrEnum):
    READY = "READY"
    SNAPSHOT_NOT_COMPLETE = "SNAPSHOT_NOT_COMPLETE"
    SCOPE_MISMATCH = "SCOPE_MISMATCH"
    STALE_OR_REPLAY = "STALE_OR_REPLAY"


@dataclass(frozen=True)
class DiscoveryDiff:
    status: DiffStatus
    snapshot: DiscoverySnapshot
    expected_catalog_sequence: int
    changes: tuple[DiscoveryChange, ...] = ()


def compare_catalog(snapshot: DiscoverySnapshot, catalog: CatalogProjection) -> DiscoveryDiff:
    """Return deterministic observation changes for review and compare-and-set integration."""
    expected = catalog.latest_sequence
    if snapshot.scope != catalog.scope:
        return DiscoveryDiff(DiffStatus.SCOPE_MISMATCH, snapshot, expected)
    if snapshot.sequence <= expected:
        return DiscoveryDiff(DiffStatus.STALE_OR_REPLAY, snapshot, expected)
    if snapshot.status is not SnapshotStatus.COMPLETE:
        return DiscoveryDiff(DiffStatus.SNAPSHOT_NOT_COMPLETE, snapshot, expected)

    previous = {model.model_id: model for model in catalog.models}
    observed = {model.model_id: model for model in snapshot.models}
    changes = []
    for model_id in sorted(previous.keys() | observed.keys()):
        old = previous.get(model_id)
        new = observed.get(model_id)
        if old is None:
            changes.append(DiscoveryChange(DiffKind.ADDED, model_id, None, new, CandidateState.DRAFT))
        elif new is None:
            changes.append(DiscoveryChange(DiffKind.MISSING, model_id, old, None))
        else:
            kind = DiffKind.UNCHANGED if new == old else DiffKind.CHANGED
            changes.append(DiscoveryChange(kind, model_id, old, new))
    return DiscoveryDiff(DiffStatus.READY, snapshot, expected, tuple(changes))
