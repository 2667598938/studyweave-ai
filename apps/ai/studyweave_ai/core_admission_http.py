"""Loopback transport for isolated Java Core admission and usage evidence."""

import json
import re
from collections.abc import Callable
from dataclasses import asdict
from datetime import UTC, datetime
from hashlib import sha256
from http.client import HTTPConnection, HTTPException

from .gateway_request import AttemptEvidence, AttemptProposal, CoreEvidenceReceipt, SendDenied, SendPermit
from .routing import ExecutionKind


_REFERENCE = re.compile(r"[A-Za-z0-9._:-]{1,128}\Z")
_RECEIPT_LIMIT = 2048
_COST = re.compile(r"[0-9]{1,16}\.[0-9]{8}\Z")
_DENIALS = {
    400: {"INVALID_ATTEMPT"},
    403: {"UNAUTHORIZED_ATTEMPT", "EXPIRED_AUTHORIZATION"},
    409: {"ALREADY_CONSUMED", "IDEMPOTENCY_CONFLICT"},
    429: {"INSUFFICIENT_PLATFORM_BUDGET", "INSUFFICIENT_YC"},
    503: {"TARIFF_UNAVAILABLE", "YC_AUTHORITY_UNAVAILABLE"},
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


def _claim_data(proposal: AttemptProposal) -> dict:
    request = proposal.route.request
    digest = dispatch_digest(proposal)
    return {
        "environment": request.scope.environment,
        "execution_id": request.execution_id,
        "attempt_id": proposal.attempt_id,
        "actor_id": request.actor_id,
        "dispatch_sha256": digest,
        "canonical_payload_sha256": request.payload_sha256,
        "wire_payload_sha256": proposal.wire_payload_sha256,
        "provider_model": proposal.route.selected.deployment.model_id,
        "normalizer_revision": proposal.normalizer_revision,
    }


def _opaque_ref(value: str | None) -> str | None:
    return None if value is None else "sha256:" + sha256(value.encode("utf-8", errors="surrogatepass")).hexdigest()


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
        status, receipt = self._post(f"/internal/model-dispatch/permits/{permit_ref}/claim", _claim_data(proposal))
        decision = receipt.get("decision")
        if status == 200 and decision == "SEND_STARTED" and (
            receipt.get("permit_ref") == permit_ref and receipt.get("attempt_id") == proposal.attempt_id
        ):
            return SendPermit(permit_ref, proposal)
        if isinstance(decision, str) and decision in _DENIALS.get(status, ()) and (
            receipt.get("permit_ref") is None and receipt.get("attempt_id") is None
        ):
            return SendDenied(decision.lower())
        raise OSError("Core claim outcome was not confirmed")

    def record_attempt(self, evidence: AttemptEvidence) -> bool | CoreEvidenceReceipt:
        permit = evidence.permit
        proposal = permit.proposal
        selected = proposal.route.selected
        if (selected is None or selected.deployment.kind is not ExecutionKind.LOCAL
                or proposal.route.request.scope.environment != "test" or not _REFERENCE.fullmatch(permit.permit_ref)):
            raise ValueError("Unbound isolated usage evidence")
        stream = evidence.stream
        usage = stream.usage if stream else None
        counters = usage.counters if usage else None
        issues = [issue.value for issue in (stream.issue if stream else None, usage.issue if usage else None) if issue]
        data = {
            **_claim_data(proposal),
            "permit_ref": permit.permit_ref,
            "status": evidence.status.value,
            "provider_request_ref": _opaque_ref(evidence.provider_request_id),
            "provider_response_ref": _opaque_ref(stream.response_id) if stream else None,
            "normalizer_revision": usage.normalizer_revision if usage else proposal.normalizer_revision,
            "finish_reason": stream.finish_reason if stream else None,
            "issue": ":".join(issues) or ("TRANSPORT_INTERRUPTED" if not stream else None),
            "counters": asdict(counters) if counters is not None else None,
        }
        status, receipt = self._post("/internal/billing/usage-evidence", data)
        decision = receipt.get("decision")
        if (status, decision) in ((400, "INVALID_EVIDENCE"), (403, "UNAUTHORIZED_EVIDENCE"), (409, "EVIDENCE_CONFLICT")):
            raise ValueError("Core rejected bound usage evidence")
        if (receipt.get("permit_ref") != permit.permit_ref or receipt.get("attempt_id") != proposal.attempt_id
                or receipt.get("currency") != selected.price.currency):
            raise OSError("Core returned an unbound usage receipt")
        cost = receipt.get("actual_cost")
        if status == 202 and decision == "AWAIT_RECONCILIATION" and cost is None:
            return False
        if (status == 200 and decision in ("SETTLED", "COST_OVERAGE")
                and isinstance(cost, str) and _COST.fullmatch(cost)):
            user_charge = receipt.get("user_charge_state")
            if user_charge in ("NOT_REQUIRED", "HELD"):
                return user_charge == "NOT_REQUIRED"
            charged = receipt.get("user_charged_yc")
            if user_charge == "SETTLED" and isinstance(charged, str) and re.fullmatch(r"[0-9]{1,19}", charged):
                quality = receipt.get("user_quality_outcome")
                if quality == "VERIFIED_DELIVERY":
                    return True
                if quality == "PLATFORM_NO_USABLE_RESULT" and charged == "0":
                    return CoreEvidenceReceipt.FINAL_WITHOUT_DELIVERY
        raise OSError("Core usage settlement was not confirmed")

    def _post(self, path: str, data: dict) -> tuple[int, dict]:
        connection = HTTPConnection("127.0.0.1", self._port, timeout=5)
        try:
            connection.request("POST", path, json.dumps(data), {
                "Authorization": f"Bearer {self._service_key}",
                "Content-Type": "application/json",
            })
            response = connection.getresponse()
            data = response.read(_RECEIPT_LIMIT + 1)
            if len(data) > _RECEIPT_LIMIT:
                raise OSError("Core receipt exceeds its limit")
            receipt = json.loads(data)
        except (HTTPException, ValueError) as error:
            raise OSError("Core outcome was not confirmed") from error
        finally:
            connection.close()
        if not isinstance(receipt, dict):
            raise OSError("Core returned an invalid receipt")
        return response.status, receipt
