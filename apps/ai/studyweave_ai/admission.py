"""Process-local admission leases for shared worker capacity and write scopes."""

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path, PurePath, PurePosixPath
from threading import Lock
from types import MappingProxyType
from typing import Mapping
from unicodedata import normalize
from uuid import UUID, uuid4


DEFAULT_MAX_CONCURRENT_AGENTS = 3


def _require_identifier(value: str) -> None:
    if not isinstance(value, str) or not value or value != value.strip():
        raise ValueError("Identifiers must be nonempty strings without outer whitespace")


def _require_limit(value: int) -> None:
    if type(value) is not int or value < 0:
        raise ValueError("Admission limits must be nonnegative integers")


def _write_path(value: str) -> PurePosixPath:
    if not isinstance(value, str):
        raise ValueError("Write scopes must be repository-relative paths")
    parts = value.replace("\\", "/").split("/")
    if any(
        not part
        or part.endswith((".", " "))
        or ":" in part
        or any(ord(char) < 32 for char in part)
        for part in parts
    ):
        raise ValueError("Write scopes must be canonical repository-relative paths")
    # Treat aliases on case-insensitive and Unicode-normalizing volumes as conflicts.
    return PurePosixPath(normalize("NFC", value.replace("\\", "/")).casefold())


def _paths_overlap(first: PurePath, second: PurePath) -> bool:
    return first.is_relative_to(second) or second.is_relative_to(first)


@dataclass(frozen=True, kw_only=True)
class AdmissionRequest:
    """Describe one task attempt using the worker's registered repository ID."""

    project_id: str
    task_id: str
    repository_id: str
    worktree: Path
    write_paths: tuple[str, ...] = ()
    _write_scope: frozenset[PurePosixPath] = field(init=False, repr=False)

    def __post_init__(self) -> None:
        for identifier in (self.project_id, self.task_id, self.repository_id):
            _require_identifier(identifier)
        worktree = Path(self.worktree)
        if not worktree.is_absolute():
            raise ValueError("The worktree must be an absolute local path")
        if isinstance(self.write_paths, str):
            raise ValueError("Write paths must be a collection of paths")
        write_paths = tuple(self.write_paths)
        object.__setattr__(self, "worktree", worktree.resolve())
        object.__setattr__(self, "write_paths", write_paths)
        object.__setattr__(self, "_write_scope", frozenset(map(_write_path, write_paths)))


@dataclass(frozen=True, kw_only=True)
class AdmissionLimits:
    """Hard capacity ceilings supplied by the worker and project policy."""

    max_concurrent_agents: int = DEFAULT_MAX_CONCURRENT_AGENTS
    resource_limit: int | None = None
    project_limits: Mapping[str, int] = field(default_factory=dict)

    def __post_init__(self) -> None:
        _require_limit(self.max_concurrent_agents)
        if self.resource_limit is not None:
            _require_limit(self.resource_limit)
        project_limits = dict(self.project_limits)
        for project_id, limit in project_limits.items():
            _require_identifier(project_id)
            _require_limit(limit)
        object.__setattr__(self, "project_limits", MappingProxyType(project_limits))


class BlockedReason(str, Enum):
    TASK_ACTIVE = "task_active"
    WORKTREE_IN_USE = "worktree_in_use"
    WRITE_SCOPE_CONFLICT = "write_scope_conflict"
    PROJECT_CAPACITY = "project_capacity"
    WORKER_CAPACITY = "worker_capacity"
    RESOURCE_CAPACITY = "resource_capacity"


@dataclass(frozen=True)
class AdmissionLease:
    lease_id: UUID
    request: AdmissionRequest


@dataclass(frozen=True)
class AdmissionBlocked:
    reason: BlockedReason


class AdmissionController:
    """Share one instance across the worker's threads and hold leases until execution stops."""

    def __init__(self, limits: AdmissionLimits | None = None) -> None:
        self._limits = limits if limits is not None else AdmissionLimits()
        self._active: dict[UUID, AdmissionLease] = {}
        self._lock = Lock()

    def set_limits(self, limits: AdmissionLimits) -> None:
        """Apply new ceilings to subsequent attempts while existing leases drain."""
        with self._lock:
            self._limits = limits

    def acquire(self, request: AdmissionRequest) -> AdmissionLease | AdmissionBlocked:
        with self._lock:
            project_active = 0
            for lease in self._active.values():
                other = lease.request
                if request.project_id == other.project_id:
                    project_active += 1
                    if request.task_id == other.task_id:
                        return AdmissionBlocked(BlockedReason.TASK_ACTIVE)
                if _paths_overlap(request.worktree, other.worktree):
                    return AdmissionBlocked(BlockedReason.WORKTREE_IN_USE)
                if request.repository_id == other.repository_id and any(
                    _paths_overlap(path, other_path)
                    for path in request._write_scope
                    for other_path in other._write_scope
                ):
                    return AdmissionBlocked(BlockedReason.WRITE_SCOPE_CONFLICT)

            limits = self._limits
            project_limit = limits.project_limits.get(request.project_id)
            if project_limit is not None and project_active >= project_limit:
                return AdmissionBlocked(BlockedReason.PROJECT_CAPACITY)
            active = len(self._active)
            if limits.resource_limit is not None and active >= limits.resource_limit:
                return AdmissionBlocked(BlockedReason.RESOURCE_CAPACITY)
            if active >= limits.max_concurrent_agents:
                return AdmissionBlocked(BlockedReason.WORKER_CAPACITY)

            lease = AdmissionLease(uuid4(), request)
            self._active[lease.lease_id] = lease
            return lease

    def release(self, lease: AdmissionLease) -> bool:
        """Release exactly the issued lease, even if its task has since been retried."""
        with self._lock:
            if self._active.get(lease.lease_id) is not lease:
                return False
            del self._active[lease.lease_id]
            return True
