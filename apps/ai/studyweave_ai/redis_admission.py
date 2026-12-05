"""Shared admission for isolated workers using one authoritative Redis namespace."""

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol
from unicodedata import normalize
from uuid import UUID

from .admission import AdmissionBlocked, AdmissionLimits, AdmissionRequest, BlockedReason


_SCRIPT = Path(__file__).with_suffix(".lua").read_text(encoding="utf-8")


class RedisEvaluator(Protocol):
    def eval(self, script: str, numkeys: int, *keys_and_args: str) -> bytes | str: ...


class AdmissionStateUnavailable(RuntimeError):
    """Admission state is absent, unverified or unreachable."""


class ClaimConflict(ValueError):
    """A committed claim ID already belongs to a different request or was retired."""


@dataclass(frozen=True)
class RedisAdmissionLease:
    claim_id: UUID
    fence: int
    scheduler_id: str
    generation: UUID
    request: AdmissionRequest


class RedisAdmissionController:
    """Run all changes atomically on a trusted primary with one scheduler keyspace.

    Bootstrap only a confirmed-empty deployment and keep its generation in the
    authoritative worker configuration. Acquire never reinitializes missing
    state. Production needs durable primary state, a recovery procedure and
    executor-side fence enforcement. Neither a timeout nor the loss of a worker
    retires a lease automatically. Retired claim IDs survive retry/replay.
    """

    def __init__(self, redis: RedisEvaluator, *, scheduler_id: str, generation: UUID) -> None:
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}", scheduler_id):
            raise ValueError("Invalid scheduler ID")
        if not isinstance(generation, UUID):
            raise ValueError("Scheduler generation must be a UUID")
        self._redis = redis
        self._scheduler_id = scheduler_id
        self._generation = generation
        self._key = "studyweave:{" + scheduler_id + "}:admission"

    def initialize_empty(self, limits: AdmissionLimits | None = None) -> bool:
        """Bootstrap a confirmed-empty namespace once, before starting workers."""
        result = self._run("initialize", self._limits_json(limits if limits is not None else AdmissionLimits()))
        if result not in {"initialized", "already_initialized"}:
            raise AdmissionStateUnavailable("Unexpected response initializing admission policy")
        return result == "initialized"

    def set_limits(self, limits: AdmissionLimits) -> None:
        """Update ceilings for new leases while current leases drain."""
        if self._run("set_limits", self._limits_json(limits)) != "limits_applied":
            raise AdmissionStateUnavailable("Unexpected response updating admission policy")

    def acquire(
        self, request: AdmissionRequest, *, claim_id: UUID, worktree_namespace: str,
    ) -> RedisAdmissionLease | AdmissionBlocked:
        """Use a stable claim ID and a shared namespace for the same physical workspace.

        A repeated request for an active claim is blocked. Losing a reply cannot
        grant another worker permission to start from a replayed claim.
        """
        if not isinstance(claim_id, UUID):
            raise ValueError("Claim identity must be a UUID")
        if not worktree_namespace or worktree_namespace != worktree_namespace.strip():
            raise ValueError("Worktree requires a trusted physical namespace")
        request_json = json.dumps(
            {
                "project_id": request.project_id,
                "task_id": request.task_id,
                "repository_id": request.repository_id,
                "worktree_namespace": worktree_namespace,
                "worktree": normalize("NFC", request.worktree.as_posix()).casefold(),
                "write_paths": sorted(path.as_posix() for path in request._write_scope),
            },
            separators=(",", ":"), sort_keys=True,
        )
        result = self._run("acquire", str(claim_id), request_json)
        if result.startswith("lease:") and re.fullmatch(r"[1-9][0-9]*", result[6:]):
            return RedisAdmissionLease(claim_id, int(result[6:]), self._scheduler_id, self._generation, request)
        if result in {"retired_claim", "claim_conflict"}:
            raise ClaimConflict("Admission cannot reuse this claim identity")
        try:
            return AdmissionBlocked(BlockedReason(result))
        except ValueError as exc:
            raise AdmissionStateUnavailable("Unexpected response acquiring admission lease") from exc

    def release(self, lease: RedisAdmissionLease) -> bool:
        """Retire an exact lease after the trusted executor has stopped its work."""
        if lease.scheduler_id != self._scheduler_id or lease.generation != self._generation:
            return False
        result = self._run("release", str(lease.claim_id), str(lease.fence))
        if result not in {"released", "not_held"}:
            raise AdmissionStateUnavailable("Unexpected response releasing admission lease")
        return result == "released"

    def _run(self, action: str, *args: str) -> str:
        reply = self._redis.eval(_SCRIPT, 1, self._key, action, str(self._generation), *args)
        if isinstance(reply, bytes):
            reply = reply.decode("ascii")
        if not isinstance(reply, str) or reply == "unavailable":
            raise AdmissionStateUnavailable("The configured Redis admission generation is unavailable")
        return reply

    @staticmethod
    def _limits_json(limits: AdmissionLimits) -> str:
        ceilings = [limits.max_concurrent_agents, *limits.project_limits.values()]
        fields = {"agents": limits.max_concurrent_agents, "projects": dict(limits.project_limits)}
        if limits.resource_limit is not None:
            ceilings.append(limits.resource_limit)
            fields["resources"] = limits.resource_limit
        if any(ceiling > 2**31 - 1 for ceiling in ceilings):
            raise ValueError("Redis worker ceilings exceed the supported integer range")
        return json.dumps(fields, separators=(",", ":"), sort_keys=True)
