"""Validate a task handoff before the executor can resume a saved checkpoint."""

from dataclasses import dataclass
from enum import StrEnum
from string import hexdigits

from .project_context import TaskScope
from .routing import Deployment, Reason, RouteDecision


def _digest(value: str, sizes: set[int]) -> bool:
    return len(value) in sizes and all(char in hexdigits for char in value)


@dataclass(frozen=True)
class GitCheckpoint:
    repository_id: str
    branch: str
    commit_sha: str
    modified_files: tuple[str, ...]
    diff_ref: str
    diff_sha256: str

    def __post_init__(self) -> None:
        if not all((self.repository_id, self.branch, self.diff_ref)) or not (
            _digest(self.commit_sha, {40, 64}) and _digest(self.diff_sha256, {64})
        ):
            raise ValueError("A checkpoint requires a repository, branch, SHA and verified diff reference")
        if isinstance(self.modified_files, str):
            raise ValueError("Modified files require separate repository-relative paths")
        files = tuple(self.modified_files)
        if len(files) != len(set(files)) or any(
            "\\" in path or ":" in path
            or any(not part or part.endswith((".", " ")) for part in path.split("/"))
            or any(ord(char) < 32 for char in path) for path in files
        ):
            raise ValueError("Modified files must be distinct repository-relative paths")
        object.__setattr__(self, "modified_files", tuple(sorted(files)))
        object.__setattr__(self, "commit_sha", self.commit_sha.lower())
        object.__setattr__(self, "diff_sha256", self.diff_sha256.lower())


@dataclass(frozen=True, kw_only=True)
class TaskCheckpoint:
    scope: TaskScope
    checkpoint_revision: int
    authorized_actor: str
    execution_id: str
    payload_sha256: str
    phase: str
    status: str
    current_agent: str
    current_model: Deployment
    git: GitCheckpoint
    requirement_ref: str
    contract_refs: tuple[str, ...]
    acceptance_criteria_refs: tuple[str, ...]
    completed_steps: tuple[str, ...]
    pending_steps: tuple[str, ...]
    test_evidence_refs: tuple[str, ...]
    unresolved_issue_refs: tuple[str, ...]
    context_ref: str
    permission_policy_ref: str
    budget_ref: str
    authorized_next_phase: str | None = None

    def __post_init__(self) -> None:
        if type(self.checkpoint_revision) is not int or self.checkpoint_revision < 1:
            raise ValueError("Checkpoint revision must be a positive integer")
        if not all((
            self.authorized_actor, self.execution_id, self.phase, self.status, self.current_agent,
            self.requirement_ref, self.context_ref, self.permission_policy_ref, self.budget_ref,
        )):
            raise ValueError("A checkpoint requires task, context, permission and budget references")
        if not _digest(self.payload_sha256, {64}):
            raise ValueError("The checkpoint requires the execution payload digest")
        object.__setattr__(self, "payload_sha256", self.payload_sha256.lower())
        for name in (
            "contract_refs", "acceptance_criteria_refs", "completed_steps", "pending_steps",
            "test_evidence_refs", "unresolved_issue_refs",
        ):
            values = getattr(self, name)
            if isinstance(values, str):
                raise ValueError(f"{name} requires separate references")
            refs = tuple(values)
            if any(not isinstance(ref, str) or not ref.strip() for ref in refs) or len(set(refs)) != len(refs):
                raise ValueError(f"{name} requires distinct references")
            object.__setattr__(self, name, refs)
        if not self.contract_refs or not self.acceptance_criteria_refs:
            raise ValueError("Contract and acceptance criteria references are required")
        if set(self.completed_steps) & set(self.pending_steps):
            raise ValueError("Completed steps cannot be queued again during handoff")


class HandoffStatus(StrEnum):
    READY_TO_RESTORE = "READY_TO_RESTORE"
    ROUTE_UNAVAILABLE = "ROUTE_UNAVAILABLE"
    CHECKPOINT_NOT_RESUMABLE = "CHECKPOINT_NOT_RESUMABLE"
    TASK_SCOPE_MISMATCH = "TASK_SCOPE_MISMATCH"
    INVALID_FAILOVER = "INVALID_FAILOVER"
    PHASE_TRANSITION_NOT_AUTHORIZED = "PHASE_TRANSITION_NOT_AUTHORIZED"
    INDEPENDENT_REVIEWER_REQUIRED = "INDEPENDENT_REVIEWER_REQUIRED"
    STALE_CHECKPOINT = "STALE_CHECKPOINT"
    RESTORE_MISMATCH = "RESTORE_MISMATCH"
    READY_TO_CLAIM = "READY_TO_CLAIM"


@dataclass(frozen=True)
class PendingHandoff:
    handoff_id: str
    checkpoint: TaskCheckpoint
    target_agent: str
    route: RouteDecision


@dataclass(frozen=True)
class RestoreReceipt:
    """Trusted executor observation after reading the isolated worktree."""

    handoff_id: str
    scope: TaskScope
    checkpoint_revision: int
    restoring_agent: str
    git: GitCheckpoint
    context_ref: str
    test_evidence_refs: tuple[str, ...]


def prepare_handoff(
    checkpoint: TaskCheckpoint, route: RouteDecision, *, handoff_id: str, target_agent: str,
    require_independent_agent: bool = False,
) -> tuple[HandoffStatus, PendingHandoff | None]:
    if not handoff_id or not target_agent or type(require_independent_agent) is not bool:
        raise ValueError("The handoff requires an identity and target execution agent")
    if route.selected is None:
        return HandoffStatus.ROUTE_UNAVAILABLE, None
    if checkpoint.status not in {"PAUSED", "INTERRUPTED", "STAGE_COMPLETE", "FAILED_CONFIRMED"}:
        return HandoffStatus.CHECKPOINT_NOT_RESUMABLE, None
    request = route.request
    project = checkpoint.scope.project
    if (
        (request.scope.environment, request.scope.project_id, request.scope.project_revision)
        != (project.environment, project.project_id, project.revision)
        or (request.task_id, request.task_revision, request.actor_id)
        != (checkpoint.scope.task_id, checkpoint.scope.revision, checkpoint.authorized_actor)
    ):
        return HandoffStatus.TASK_SCOPE_MISMATCH, None
    if request.scope.stage != checkpoint.phase:
        if (
            checkpoint.status != "STAGE_COMPLETE" or request.scope.stage != checkpoint.authorized_next_phase
            or request.execution_id == checkpoint.execution_id or route.failure_history
        ):
            return HandoffStatus.PHASE_TRANSITION_NOT_AUTHORIZED, None
    else:
        if (
            checkpoint.status == "STAGE_COMPLETE" or request.execution_id != checkpoint.execution_id
            or request.payload_sha256 != checkpoint.payload_sha256
        ):
            return HandoffStatus.INVALID_FAILOVER, None
        needs_failure_evidence = checkpoint.status in {"INTERRUPTED", "FAILED_CONFIRMED"}
        if needs_failure_evidence or route.reason is Reason.APPROVED_BACKUP_SELECTED:
            if (
                route.reason is not Reason.APPROVED_BACKUP_SELECTED or not route.failure_history
                or route.failure_history[-1].deployment != checkpoint.current_model
                or route.failure_history[-1].execution_id != checkpoint.execution_id
            ):
                return HandoffStatus.INVALID_FAILOVER, None
        elif route.selected.deployment != checkpoint.current_model and route.reason is not Reason.EXPLICIT_SELECTION:
            return HandoffStatus.INVALID_FAILOVER, None
    if require_independent_agent and target_agent == checkpoint.current_agent:
        return HandoffStatus.INDEPENDENT_REVIEWER_REQUIRED, None
    return HandoffStatus.READY_TO_RESTORE, PendingHandoff(handoff_id, checkpoint, target_agent, route)


def verify_restore(
    handoff: PendingHandoff, receipt: RestoreReceipt, current_checkpoint: TaskCheckpoint
) -> HandoffStatus:
    """Check restore evidence before the Core dispatcher atomically claims the next attempt."""
    checkpoint = handoff.checkpoint
    if current_checkpoint != checkpoint:
        return HandoffStatus.STALE_CHECKPOINT
    if (
        (receipt.handoff_id, receipt.scope, receipt.checkpoint_revision, receipt.restoring_agent)
        != (handoff.handoff_id, checkpoint.scope, checkpoint.checkpoint_revision, handoff.target_agent)
        or receipt.git != checkpoint.git
        or receipt.context_ref != checkpoint.context_ref
        or receipt.test_evidence_refs != checkpoint.test_evidence_refs
    ):
        return HandoffStatus.RESTORE_MISMATCH
    return HandoffStatus.READY_TO_CLAIM
