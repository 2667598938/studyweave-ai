"""Durable delivery of attempt metadata to the idempotent Core evidence authority."""

from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from datetime import datetime
from enum import StrEnum
import json
from pathlib import Path
import sqlite3

from .chat_stream import ChatStreamEvidence, StreamIssue
from .chat_usage import ChatTextCounters, ChatUsageEvidence, UsageIssue
from .gateway_request import AttemptEvidence, AttemptProposal, AttemptStatus, CoreEvidenceReceipt, CoreSendAuthority, SendPermit
from .routing import AttemptFailure, Candidate, Deployment, DispatchOutcome, FailureCode, PriceCeiling, Reason
from .routing import RouteDecision, RouteRequest, RouteScope


class ReceiptState(StrEnum):
    AWAIT_EVIDENCE = "AWAIT_EVIDENCE"
    PENDING = "PENDING"
    UNKNOWN = "UNKNOWN"
    CONFIRMED = "CONFIRMED"
    FINAL_WITHOUT_DELIVERY = "FINAL_WITHOUT_DELIVERY"
    CONFLICT = "CONFLICT"


@dataclass(frozen=True)
class EvidenceReceipt:
    attempt_id: str
    permit_ref: str
    state: ReceiptState


def _json_extra(value):
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, frozenset):
        return sorted(value)
    raise TypeError("Unsupported attempt metadata type")


def _encode(value) -> str:
    # These evidence dataclasses contain identifiers, digests, and counters.
    # They never include the compiled request, credentials, or generated text.
    return json.dumps({"v": 1, "data": asdict(value)}, default=_json_extra, sort_keys=True, separators=(",", ":"))


def _data(payload: str) -> dict:
    envelope = json.loads(payload)
    if envelope["v"] != 1:
        raise ValueError("Unsupported evidence outbox schema")
    return envelope["data"]


def _decode(permit_json: str, evidence_json: str) -> AttemptEvidence:
    permit = _data(permit_json)
    proposal = permit["proposal"]
    route = proposal["route"]
    request = route["request"]
    request["scope"] = RouteScope(**request["scope"])
    if request["requested_deployment"] is not None:
        request["requested_deployment"] = Deployment(**request["requested_deployment"])
    ranked = tuple(Candidate(**{
        **candidate, "deployment": Deployment(**candidate["deployment"]), "price": PriceCeiling(**candidate["price"]),
        "expires_at": datetime.fromisoformat(candidate["expires_at"]),
    }) for candidate in route["ranked"])
    failures = tuple(AttemptFailure(**{
        **failure, "deployment": Deployment(**failure["deployment"]),
        "code": FailureCode(failure["code"]), "outcome": DispatchOutcome(failure["outcome"]),
    }) for failure in route["failure_history"])
    decision = RouteDecision(
        RouteRequest(**request), route["policy_revision"], Reason(route["reason"]), ranked,
        tuple((Deployment(**deployment), Reason(reason)) for deployment, reason in route["excluded"]), failures,
    )
    recovered_permit = SendPermit(permit["permit_ref"], AttemptProposal(**{**proposal, "route": decision}))
    evidence = _data(evidence_json)
    stream = evidence["stream"]
    if stream is not None:
        usage = stream["usage"]
        counters = usage["counters"]
        stream["usage"] = ChatUsageEvidence(
            usage["normalizer_revision"], ChatTextCounters(**counters) if counters is not None else None,
            UsageIssue(usage["issue"]) if usage["issue"] is not None else None,
        )
        stream["issue"] = StreamIssue(stream["issue"]) if stream["issue"] is not None else None
        stream = ChatStreamEvidence(**stream)
    return AttemptEvidence(recovered_permit, evidence["provider_request_id"], AttemptStatus(evidence["status"]), stream)


@dataclass(frozen=True)
class _StreamObservation:
    provider_request_id: str | None
    status: AttemptStatus
    stream: ChatStreamEvidence | None


class SQLiteAttemptOutbox:
    """Store delivery state only; Core remains responsible for holds and settlement."""

    def __init__(self, database: Path) -> None:
        self._database = database.resolve()
        with self._write() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS gateway_attempt_outbox (
                attempt_id TEXT PRIMARY KEY NOT NULL,
                permit_ref TEXT UNIQUE NOT NULL,
                permit_json TEXT NOT NULL,
                evidence_json TEXT,
                state TEXT NOT NULL,
                deliveries INTEGER NOT NULL DEFAULT 0
            )""")

    @contextmanager
    def _write(self) -> Iterator[sqlite3.Connection]:
        try:
            db = sqlite3.connect(self._database, timeout=5)
            try:
                db.row_factory = sqlite3.Row
                db.execute("PRAGMA synchronous = FULL")
                with db:
                    yield db
            finally:
                db.close()
        except sqlite3.IntegrityError:
            raise ValueError("An attempt or permit is already registered") from None
        except sqlite3.Error:
            raise OSError("Attempt evidence store is unavailable") from None

    @staticmethod
    def _lookup(db: sqlite3.Connection, attempt_id: str, permit_ref: str):
        row = db.execute(
            "SELECT * FROM gateway_attempt_outbox WHERE attempt_id = ? AND permit_ref = ?", (attempt_id, permit_ref),
        ).fetchone()
        if row is None:
            raise ValueError("Unknown attempt/permit pair")
        return row

    def register(self, permit: SendPermit) -> None:
        """Save the consumed grant before the worker can enter provider transport."""
        with self._write() as db:
            db.execute(
                """INSERT INTO gateway_attempt_outbox(attempt_id, permit_ref, permit_json, state)
                   VALUES (?, ?, ?, ?)""",
                (permit.proposal.attempt_id, permit.permit_ref, _encode(permit), ReceiptState.AWAIT_EVIDENCE),
            )

    def stage(self, evidence: AttemptEvidence) -> None:
        """Freeze the exact observation before attempting any remote evidence delivery."""
        if evidence.status not in {AttemptStatus.USAGE_RECORDED, AttemptStatus.AWAIT_RECONCILIATION}:
            raise ValueError("An outbox observation requires a terminal attempt status")
        permit = evidence.permit
        key = (permit.proposal.attempt_id, permit.permit_ref)
        observation = _encode(_StreamObservation(evidence.provider_request_id, evidence.status, evidence.stream))
        with self._write() as db:
            db.execute("BEGIN IMMEDIATE")
            row = self._lookup(db, *key)
            if row["permit_json"] != _encode(permit):
                raise ValueError("Attempt evidence does not match its registered permit")
            if row["evidence_json"] is not None:
                if row["evidence_json"] != observation:
                    raise ValueError("Attempt evidence is immutable once recorded")
                return
            db.execute(
                """UPDATE gateway_attempt_outbox SET evidence_json = ?, state = ?
                   WHERE attempt_id = ? AND permit_ref = ?""",
                (observation, ReceiptState.PENDING, *key),
            )

    def receipt(self, attempt_id: str, permit_ref: str) -> EvidenceReceipt:
        with self._write() as db:
            return EvidenceReceipt(attempt_id, permit_ref, ReceiptState(self._lookup(db, attempt_id, permit_ref)["state"]))

    def deliver(self, attempt_id: str, permit_ref: str, authority: CoreSendAuthority) -> bool | CoreEvidenceReceipt:
        """Replay immutable evidence. A lost response is not a settlement receipt."""
        key = (attempt_id, permit_ref)
        with self._write() as db:
            row = self._lookup(db, *key)
        if row["state"] == ReceiptState.FINAL_WITHOUT_DELIVERY:
            return CoreEvidenceReceipt.FINAL_WITHOUT_DELIVERY
        if row["state"] == ReceiptState.CONFIRMED or row["evidence_json"] is None:
            return row["state"] == ReceiptState.CONFIRMED
        evidence = _decode(row["permit_json"], row["evidence_json"])
        try:
            outcome = authority.record_attempt(evidence)
            state = ReceiptState.PENDING
            if evidence.status is AttemptStatus.USAGE_RECORDED:
                if outcome is True:
                    state = ReceiptState.CONFIRMED
                elif outcome is CoreEvidenceReceipt.FINAL_WITHOUT_DELIVERY:
                    state = ReceiptState.FINAL_WITHOUT_DELIVERY
        except OSError:
            state = ReceiptState.UNKNOWN
        except ValueError:
            # An authoritative identity/validation conflict requires review.
            # Retain the original observation without repeatedly poisoning a recovery batch.
            state = ReceiptState.CONFLICT
        with self._write() as db:
            db.execute(
                """UPDATE gateway_attempt_outbox SET state = ?, deliveries = deliveries + 1
                   WHERE attempt_id = ? AND permit_ref = ? AND state NOT IN (?, ?)""",
                (state, *key, ReceiptState.CONFIRMED, ReceiptState.FINAL_WITHOUT_DELIVERY),
            )
            final_state = self._lookup(db, *key)["state"]
            if final_state == ReceiptState.FINAL_WITHOUT_DELIVERY:
                return CoreEvidenceReceipt.FINAL_WITHOUT_DELIVERY
            return final_state == ReceiptState.CONFIRMED

    def recover(self, authority: CoreSendAuthority, *, limit: int = 100) -> tuple[EvidenceReceipt, ...]:
        """Re-submit saved observations only; never re-claim permits or call a model."""
        if type(limit) is not int or not 1 <= limit <= 1000:
            raise ValueError("Recovery requires a positive bounded batch size")
        with self._write() as db:
            pending = db.execute(
                """SELECT attempt_id, permit_ref FROM gateway_attempt_outbox
                   WHERE state IN (?, ?) ORDER BY deliveries, rowid LIMIT ?""",
                (ReceiptState.PENDING, ReceiptState.UNKNOWN, limit),
            ).fetchall()
        for key in pending:
            self.deliver(*key, authority)
        return tuple(self.receipt(*key) for key in pending)
