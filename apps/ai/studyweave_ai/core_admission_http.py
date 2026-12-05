"""Loopback transport for the isolated Java Core's one-use send claim."""

import json
import re
from collections.abc import Callable
from dataclasses import asdict
from datetime import UTC, datetime
from hashlib import sha256
from http.client import HTTPConnection, HTTPException

from .gateway_request import AttemptProposal, SendDenied, SendPermit
from .routing import ExecutionKind


_REFERENCE = re.compile(r"[A-Za-z0-9._:-]{1,128}\Z")
_RECEIPT_LIMIT = 2048
_DENIALS = {
    400: {"INVALID_ATTEMPT"},
    403: {"UNAUTHORIZED_ATTEMPT", "EXPIRED_AUTHORIZATION"},
    409: {"ALREADY_CONSUMED", "IDEMPOTENCY_CONFLICT"},
    429: {"INSUFFICIENT_PLATFORM_BUDGET"},
}


def dispatch_digest(proposal: AttemptProposal) -> str:
    """Bind the approved route and exact canonical and compiled payloads, apart from the one-use attempt ID."""
    route = proposal.route
    request, selected = route.request, route.selected
    if selected is None or not proposal.adapter_revision or not proposal.normalizer_revision:
        raise ValueError("A dispatch requires a qualified deployment and protocol revisions")
    if not re.fullmatch(r"[0-9a-f]{64}", proposal.wire_payload_sha256):
        raise ValueError("A dispatch requires the immutable wire payload digest")
    envelope = {
        "execution": request.execution_id, "actor": request.actor_id, "scope": asdict(request.scope),
        "task_id": request.task_id, "task_revision": request.task_revision,
        "canonical_payload": request.payload_sha256, "wire_payload": proposal.wire_payload_sha256,
        "adapter": proposal.adapter_revision, "normalizer": proposal.normalizer_revision,
        "deployment": asdict(selected.deployment), "requested_deployment": (
            asdict(request.requested_deployment) if request.requested_deployment else None
        ),
        "qualification": selected.evidence_ref, "route_policy": route.policy_revision,
        "offer_expires_at": selected.expires_at.astimezone(UTC).isoformat(),
        "quote": asdict(selected.price), "capabilities": sorted(request.required_capabilities),
        "input_tokens": request.input_tokens, "max_output_tokens": request.max_output_tokens,
        "allow_external": request.allow_external, "allow_fallback": request.allow_fallback,
    }
    return sha256(json.dumps(envelope, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


class LoopbackCoreAdmission:
    def __init__(self, port: int, service_key: str, resolve_permit: Callable[[AttemptProposal], str | None]) -> None:
        if type(port) is not int or not 1 <= port <= 65_535 or not re.fullmatch(r"[A-Za-z0-9_-]{32,256}", service_key):
            raise ValueError("An isolated connection requires a loopback port and a dedicated service key")
        self._port = port
        self._service_key = service_key
        self._resolve_permit = resolve_permit

    def consume_send_permit(self, proposal: AttemptProposal, now: datetime) -> SendPermit | SendDenied:
        request = proposal.route.request
        selected = proposal.route.selected
        if request.scope.environment != "test" or selected is None or selected.deployment.kind is not ExecutionKind.LOCAL:
            return SendDenied("unauthorized_attempt")
        if now.utcoffset() is None or now >= selected.expires_at:
            return SendDenied("expired_authorization")
        permit_ref = self._resolve_permit(proposal)
        if not permit_ref or not _REFERENCE.fullmatch(permit_ref):
            return SendDenied("unauthorized_attempt")
        claim = {
            "environment": request.scope.environment,
            "execution_id": request.execution_id,
            "attempt_id": proposal.attempt_id,
            "actor_id": request.actor_id,
            "dispatch_sha256": dispatch_digest(proposal),
            "canonical_payload_sha256": request.payload_sha256,
            "wire_payload_sha256": proposal.wire_payload_sha256,
        }
        connection = HTTPConnection("127.0.0.1", self._port, timeout=5)
        try:
            connection.request("POST", f"/internal/model-dispatch/permits/{permit_ref}/claim", json.dumps(claim), {
                "Authorization": f"Bearer {self._service_key}",
                "Content-Type": "application/json",
            })
            response = connection.getresponse()
            data = response.read(_RECEIPT_LIMIT + 1)
            if len(data) > _RECEIPT_LIMIT:
                raise OSError("Core claim receipt exceeds its limit")
            receipt = json.loads(data)
        except (HTTPException, ValueError) as error:
            raise OSError("Core claim outcome was not confirmed") from error
        finally:
            connection.close()
        if not isinstance(receipt, dict):
            raise OSError("Core returned an invalid claim receipt")
        decision = receipt.get("decision")
        if response.status == 200 and decision == "SEND_STARTED" and (
            receipt.get("permit_ref") == permit_ref and receipt.get("attempt_id") == proposal.attempt_id
        ):
            return SendPermit(permit_ref, proposal)
        if isinstance(decision, str) and decision in _DENIALS.get(response.status, ()) and (
            receipt.get("permit_ref") is None and receipt.get("attempt_id") is None
        ):
            return SendDenied(decision.lower())
        raise OSError("Core claim outcome was not confirmed")
