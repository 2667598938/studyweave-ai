"""Resolve project metadata within current access grants, without fetching context."""

import re
from dataclasses import dataclass, field
from enum import Enum


class ReferenceKind(str, Enum):
    ID = "id"
    ALIAS = "alias"
    REPOSITORY = "repo"


class ResolutionStatus(str, Enum):
    RESOLVED = "RESOLVED"
    REFERENCE_REQUIRED = "REFERENCE_REQUIRED"
    INVALID_REFERENCE = "INVALID_REFERENCE"
    UNAVAILABLE = "UNAVAILABLE"
    AMBIGUOUS = "AMBIGUOUS"
    CONFLICTING_REFERENCES = "CONFLICTING_REFERENCES"
    TASK_AUTHORIZATION_REQUIRED = "TASK_AUTHORIZATION_REQUIRED"


class EvidenceScope(str, Enum):
    GLOBAL_PUBLIC = "GLOBAL_PUBLIC"
    PROJECT = "PROJECT"
    PROJECT_PRIVATE = "PROJECT_PRIVATE"
    TASK = "TASK"


@dataclass(frozen=True, slots=True)
class ProjectScope:
    environment: str
    project_id: str
    revision: str

    def __post_init__(self) -> None:
        if not (self.environment.strip() and self.project_id.strip() and self.revision.strip()):
            raise ValueError("project environment, identity and revision are required")


@dataclass(frozen=True, slots=True)
class TaskScope:
    project: ProjectScope
    task_id: str
    revision: str

    def __post_init__(self) -> None:
        if not (self.task_id.strip() and self.revision.strip()):
            raise ValueError("task identity and revision are required")


@dataclass(frozen=True, slots=True)
class ProjectProfile:
    scope: ProjectScope
    name: str
    repository_url: str
    technology_stack: tuple[str, ...]
    aliases: tuple[str, ...] = ()
    repository_aliases: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not (self.name.strip() and self.repository_url.strip()):
            raise ValueError("project name and repository are required")
        for field in ("technology_stack", "aliases", "repository_aliases"):
            values = getattr(self, field)
            if isinstance(values, str):
                raise TypeError(f"{field} requires a collection of strings")
            entries = tuple(values)
            if any(not entry.strip() for entry in entries):
                raise ValueError(f"{field} cannot contain empty values")
            object.__setattr__(self, field, entries)


@dataclass(frozen=True, slots=True)
class ContextEvidence:
    """An opaque source reference, with no source content or access credential."""

    source_id: str
    version: str
    scope: EvidenceScope
    environment: str
    project: ProjectScope | None = None
    task: TaskScope | None = None
    active: bool = True

    def __post_init__(self) -> None:
        if not (self.source_id.strip() and self.version.strip() and self.environment.strip()):
            raise ValueError("source identity, version and environment are required")
        if not isinstance(self.scope, EvidenceScope):
            raise ValueError("evidence scope is invalid")
        if self.scope is EvidenceScope.GLOBAL_PUBLIC:
            if self.project is not None or self.task is not None:
                raise ValueError("public evidence cannot have a project or task owner")
            return
        if self.project is None or self.project.environment != self.environment:
            raise ValueError("project evidence requires a project in the same environment")
        if self.scope is EvidenceScope.TASK:
            if self.task is None or self.task.project != self.project:
                raise ValueError("task evidence requires a task in the same project revision")
        elif self.task is not None:
            raise ValueError("only task evidence can have a task owner")


@dataclass(frozen=True, slots=True)
class PrivateEvidenceGrant:
    project: ProjectScope
    source_id: str
    version: str


@dataclass(frozen=True, slots=True)
class ProjectAccess:
    """Access resolved by the caller's trusted authorization layer for this request."""

    environment: str
    project_ids: frozenset[str]
    actor_id: str = field(kw_only=True)
    private_evidence: frozenset[PrivateEvidenceGrant] = frozenset()
    task: TaskScope | None = None

    def __post_init__(self) -> None:
        if not self.actor_id.strip() or not self.environment.strip():
            raise ValueError("Actor identity and environment are required")
        if isinstance(self.project_ids, str) or isinstance(self.private_evidence, str):
            raise TypeError("access grants require collections")
        object.__setattr__(self, "project_ids", frozenset(self.project_ids))
        object.__setattr__(self, "private_evidence", frozenset(self.private_evidence))


@dataclass(frozen=True, slots=True)
class ProjectReference:
    kind: ReferenceKind
    value: str


@dataclass(frozen=True, slots=True)
class ProjectResolution:
    status: ResolutionStatus
    profile: ProjectProfile | None = None
    evidence: tuple[ContextEvidence, ...] = ()


_ANNOTATION = re.compile(r"\[\[(id|alias|repo):([^\[\]\r\n]+)\]\]")


def _matches(profile: ProjectProfile, reference: ProjectReference) -> bool:
    if reference.kind is ReferenceKind.ID:
        return reference.value == profile.scope.project_id
    if reference.kind is ReferenceKind.ALIAS:
        return reference.value in (profile.name, *profile.aliases)
    if reference.kind is ReferenceKind.REPOSITORY:
        return reference.value in (profile.repository_url, *profile.repository_aliases)
    return False


@dataclass(frozen=True, slots=True)
class ProjectContextResolver:
    _profiles: tuple[ProjectProfile, ...]
    _evidence: tuple[ContextEvidence, ...] = ()

    def __post_init__(self) -> None:
        profiles = tuple(self._profiles)
        evidence = tuple(self._evidence)
        profile_keys = {(profile.scope.environment, profile.scope.project_id) for profile in profiles}
        if len(profile_keys) != len(profiles):
            raise ValueError("one current profile is required per project and environment")
        active_sources = [
            (item.environment, item.scope, item.project, item.task, item.source_id)
            for item in evidence
            if item.active
        ]
        if len(set(active_sources)) != len(active_sources):
            raise ValueError("one current version is required per scoped evidence source")
        object.__setattr__(self, "_profiles", profiles)
        object.__setattr__(self, "_evidence", evidence)

    def resolve(
        self,
        access: ProjectAccess,
        *,
        references: tuple[ProjectReference, ...] = (),
        request_text: str = "",
    ) -> ProjectResolution:
        """Match exact supplied references or complete ``[[kind:value]]`` annotations.

        A request consisting only of a project reference also matches exactly. The
        caller can supply structured hints extracted upstream. Missing, inaccessible
        and conflicting hints leave the request unresolved for the caller to handle.
        """
        visible = {
            profile.scope.project_id: profile
            for profile in self._profiles
            if profile.scope.environment == access.environment
            and profile.scope.project_id in access.project_ids
        }
        annotations = tuple(
            ProjectReference(ReferenceKind(match.group(1)), match.group(2))
            for match in _ANNOTATION.finditer(request_text)
        )
        other_text = _ANNOTATION.sub("", request_text)
        if "[[" in other_text or "]]" in other_text:
            return ProjectResolution(ResolutionStatus.INVALID_REFERENCE)
        refs = (*references, *annotations)
        if any(not ref.value.strip() for ref in refs):
            return ProjectResolution(ResolutionStatus.INVALID_REFERENCE)
        matches = [
            {project_id for project_id, profile in visible.items() if _matches(profile, ref)}
            for ref in refs
        ]
        if any(not candidate_set for candidate_set in matches):
            return ProjectResolution(ResolutionStatus.UNAVAILABLE)
        if other_text.strip() and not annotations:
            whole_text = other_text.strip()
            whole_text_matches = {
                project_id
                for project_id, profile in visible.items()
                if any(_matches(profile, ProjectReference(kind, whole_text)) for kind in ReferenceKind)
            }
            if whole_text_matches:
                matches.append(whole_text_matches)
        if not matches:
            return ProjectResolution(ResolutionStatus.REFERENCE_REQUIRED)
        candidates = set.intersection(*matches)
        if not candidates:
            return ProjectResolution(ResolutionStatus.CONFLICTING_REFERENCES)
        if len(candidates) > 1:
            return ProjectResolution(ResolutionStatus.AMBIGUOUS)

        profile = visible[candidates.pop()]
        evidence = tuple(sorted(
            (item for item in self._evidence if self._allows_evidence(item, profile.scope, access)),
            key=lambda item: (item.scope.value, item.source_id, item.version),
        ))
        return ProjectResolution(ResolutionStatus.RESOLVED, profile, evidence)

    @staticmethod
    def _allows_evidence(item: ContextEvidence, project: ProjectScope, access: ProjectAccess) -> bool:
        if not item.active or item.environment != access.environment:
            return False
        if item.scope is EvidenceScope.GLOBAL_PUBLIC:
            return True
        if item.project != project:
            return False
        if item.scope is EvidenceScope.PROJECT:
            return True
        if item.scope is EvidenceScope.PROJECT_PRIVATE:
            return PrivateEvidenceGrant(project, item.source_id, item.version) in access.private_evidence
        return item.scope is EvidenceScope.TASK and item.task == access.task
