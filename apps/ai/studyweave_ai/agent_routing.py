"""Build an agent-stage route from the resolved server-side project context."""

from dataclasses import dataclass
from datetime import datetime
from typing import Callable, Iterable

from .project_context import (
    ProjectAccess, ProjectContextResolver, ProjectReference, ProjectResolution, ResolutionStatus,
)
from .routing import Deployment, ModelRouter, RouteDecision, RoutePolicy, RouteRequest, RouteScope, RoutingOffer


@dataclass(frozen=True, kw_only=True)
class AgentStage:
    """Server-side task projection produced after authorization and classification."""

    task_id: str
    task_revision: str
    execution_id: str
    payload_sha256: str
    task_kind: str
    stage: str
    risk: str
    required_capabilities: frozenset[str]
    input_tokens: int
    max_output_tokens: int
    requested_deployment: Deployment | None = None
    allow_fallback: bool = False
    allow_external: bool = False


@dataclass(frozen=True)
class AgentRoutePlan:
    project: ProjectResolution
    route: RouteDecision | None = None


class AgentTaskRouter:
    def __init__(
        self,
        context: ProjectContextResolver,
        load_routes: Callable[[RouteRequest], tuple[RoutePolicy, Iterable[RoutingOffer]]],
    ) -> None:
        self._context = context
        self._load_routes = load_routes
        self._router = ModelRouter()

    def plan(
        self, access: ProjectAccess, stage: AgentStage, now: datetime, *,
        request_text: str = "", references: tuple[ProjectReference, ...] = (),
    ) -> AgentRoutePlan:
        project = self._context.resolve(access, references=references, request_text=request_text)
        if project.profile is None:
            return AgentRoutePlan(project)
        scope = project.profile.scope
        if access.task is None:
            return AgentRoutePlan(ProjectResolution(ResolutionStatus.TASK_AUTHORIZATION_REQUIRED))
        if (access.task.project, access.task.task_id, access.task.revision) != (
            scope, stage.task_id, stage.task_revision
        ):
            return AgentRoutePlan(ProjectResolution(ResolutionStatus.CONFLICTING_REFERENCES))
        request = RouteRequest(
            scope=RouteScope(scope.environment, scope.project_id, scope.revision,
                             stage.task_kind, stage.stage, stage.risk),
            execution_id=stage.execution_id,
            payload_sha256=stage.payload_sha256,
            required_capabilities=stage.required_capabilities,
            input_tokens=stage.input_tokens,
            max_output_tokens=stage.max_output_tokens,
            actor_id=access.actor_id,
            task_id=stage.task_id,
            task_revision=stage.task_revision,
            requested_deployment=stage.requested_deployment,
            allow_fallback=stage.allow_fallback,
            allow_external=stage.allow_external,
        )
        policy, offers = self._load_routes(request)
        return AgentRoutePlan(project, self._router.select(request, policy, offers, now))
