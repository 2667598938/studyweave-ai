"""File-backed Core contract double for the isolated gateway tests.

Only the fixture writes these disposable SQLite tables. This is not a StudyWeave
ledger implementation or a migration. Core retains permission, budget and YC
authority at the real service boundary.
"""

import json
import sqlite3
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from datetime import datetime
from hashlib import sha256
from pathlib import Path
from string import hexdigits
from uuid import uuid4

from studyweave_ai.chat_usage import ChatTextCounters, UsageStatus
from studyweave_ai.gateway_request import (
    AttemptEvidence, AttemptProposal, AttemptStatus, SendDenied, SendPermit,
)


_SCHEMA = """
CREATE TABLE IF NOT EXISTS fixture_budget (
    id TEXT PRIMARY KEY,
    limit_micros INTEGER NOT NULL CHECK (limit_micros >= 0),
    held_micros INTEGER NOT NULL DEFAULT 0 CHECK (held_micros >= 0),
    spent_micros INTEGER NOT NULL DEFAULT 0 CHECK (spent_micros >= 0),
    CHECK (held_micros + spent_micros <= limit_micros)
);
CREATE TABLE IF NOT EXISTS fixture_wallet (
    actor_id TEXT PRIMARY KEY,
    balance_yc INTEGER NOT NULL CHECK (balance_yc >= 0),
    held_yc INTEGER NOT NULL DEFAULT 0 CHECK (held_yc BETWEEN 0 AND balance_yc),
    charged_yc INTEGER NOT NULL DEFAULT 0 CHECK (charged_yc >= 0)
);
CREATE TABLE IF NOT EXISTS fixture_authorization (
    execution_id TEXT PRIMARY KEY,
    actor_id TEXT NOT NULL,
    fingerprint TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    max_cost_micros INTEGER NOT NULL,
    max_yc INTEGER NOT NULL,
    owner INTEGER NOT NULL,
    rates TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS fixture_authorization_budget (
    execution_id TEXT NOT NULL REFERENCES fixture_authorization(execution_id),
    budget_id TEXT NOT NULL REFERENCES fixture_budget(id),
    PRIMARY KEY (execution_id, budget_id)
);
CREATE TABLE IF NOT EXISTS fixture_claim (
    execution_id TEXT PRIMARY KEY REFERENCES fixture_authorization(execution_id),
    attempt_id TEXT NOT NULL UNIQUE,
    permit_ref TEXT NOT NULL UNIQUE,
    state TEXT NOT NULL,
    terminal_fingerprint TEXT,
    pending_fingerprint TEXT,
    provider_request_id TEXT,
    provider_response_id TEXT,
    cost_micros INTEGER,
    yc_charged INTEGER
);
"""


def _nonnegative_integer(value: int) -> None:
    if type(value) is not int or not 0 <= value <= 10**12:
        raise ValueError("Fixture amounts and rates must be nonnegative bounded integers")


@dataclass(frozen=True)
class FixtureRates:
    platform_input_micros: int = 1
    platform_output_micros: int = 1
    platform_cached_micros: int = 1
    yc_input: int = 1
    yc_output: int = 1
    yc_cached: int = 1

    def __post_init__(self) -> None:
        for value in asdict(self).values():
            _nonnegative_integer(value)

    def price(self, counters: ChatTextCounters) -> tuple[int, int]:
        cached = 0 if counters.cached_input is None else counters.cached_input
        for value in (counters.uncached_input, counters.output, cached):
            _nonnegative_integer(value)
        cost = (counters.uncached_input * self.platform_input_micros
                + counters.output * self.platform_output_micros + cached * self.platform_cached_micros)
        yc = counters.uncached_input * self.yc_input + counters.output * self.yc_output + cached * self.yc_cached
        return cost, yc


@dataclass(frozen=True)
class BudgetSnapshot:
    limit_micros: int
    held_micros: int
    spent_micros: int


@dataclass(frozen=True)
class WalletSnapshot:
    balance_yc: int
    held_yc: int
    charged_yc: int


@dataclass(frozen=True)
class ExecutionSnapshot:
    state: str
    cost_micros: int | None
    yc_charged: int | None


class _Denied(Exception):
    pass


def _digest(data: object) -> str:
    return sha256(json.dumps(data, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _proposal_binding(proposal: AttemptProposal) -> str:
    route = proposal.route
    selected = route.selected
    request = route.request
    if (
        selected is None or not proposal.adapter_revision or not proposal.normalizer_revision
        or len(proposal.wire_payload_sha256) != 64
        or any(char not in hexdigits for char in proposal.wire_payload_sha256)
    ):
        raise ValueError("A permit requires a qualified deployment and a bound payload")
    return _digest({
        "execution": request.execution_id, "actor": request.actor_id, "scope": asdict(request.scope),
        "task_id": request.task_id, "task_revision": request.task_revision,
        "payload": request.payload_sha256, "wire_payload": proposal.wire_payload_sha256,
        "adapter": proposal.adapter_revision, "normalizer": proposal.normalizer_revision,
        "deployment": asdict(selected.deployment), "route_policy": route.policy_revision,
        "quote": asdict(selected.price), "capabilities": sorted(request.required_capabilities),
        "input_tokens": request.input_tokens, "max_output_tokens": request.max_output_tokens,
        "allow_external": request.allow_external, "allow_fallback": request.allow_fallback,
    })


class IsolatedCore:
    """Exercise one-use authorization and all-or-nothing ledger operations."""

    def __init__(self, database_path: Path) -> None:
        self._database_path = Path(database_path)
        with self._session() as db:
            db.executescript(_SCHEMA)

    @contextmanager
    def _session(self, *, write: bool = False):
        db = sqlite3.connect(self._database_path, timeout=10, isolation_level=None)
        db.row_factory = sqlite3.Row
        try:
            db.execute("PRAGMA foreign_keys = ON")
            if write:
                db.execute("BEGIN IMMEDIATE")
            yield db
            if write:
                db.commit()
        except BaseException:
            if write:
                db.rollback()
            raise
        finally:
            db.close()

    def seed_budget(self, budget_id: str, limit_micros: int) -> None:
        _nonnegative_integer(limit_micros)
        with self._session(write=True) as db:
            db.execute("INSERT INTO fixture_budget(id, limit_micros) VALUES (?, ?)", (budget_id, limit_micros))

    def seed_wallet(self, actor_id: str, balance_yc: int) -> None:
        _nonnegative_integer(balance_yc)
        with self._session(write=True) as db:
            db.execute("INSERT INTO fixture_wallet(actor_id, balance_yc) VALUES (?, ?)", (actor_id, balance_yc))

    def authorize(
        self, proposal: AttemptProposal, *, budget_ids: tuple[str, ...], max_yc: int, owner: bool = False,
        rates: FixtureRates = FixtureRates(),
    ) -> None:
        """Install an expected Core decision independently of the incoming attempt ID."""
        request = proposal.route.request
        selected = proposal.route.selected
        _nonnegative_integer(max_yc)
        if (
            request.scope.environment not in {"test", "isolated"} or selected is None
            or not budget_ids or len(set(budget_ids)) != len(budget_ids) or type(owner) is not bool
            or selected.price.currency != "CNY"
        ):
            raise ValueError("An isolated authorization requires unique platform budgets and a CNY quote")
        _nonnegative_integer(selected.price.micros)
        with self._session(write=True) as db:
            db.execute(
                "INSERT INTO fixture_authorization VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (request.execution_id, request.actor_id, _proposal_binding(proposal),
                 selected.expires_at.isoformat(), selected.price.micros, max_yc, int(owner),
                 json.dumps(asdict(rates))),
            )
            db.executemany(
                "INSERT INTO fixture_authorization_budget VALUES (?, ?)",
                [(request.execution_id, budget_id) for budget_id in budget_ids],
            )

    @staticmethod
    def _budgets(db, execution_id: str):
        return db.execute(
            "SELECT budget_id FROM fixture_authorization_budget WHERE execution_id = ? ORDER BY budget_id",
            (execution_id,),
        )

    def consume_send_permit(self, proposal: AttemptProposal, now: datetime) -> SendPermit | SendDenied:
        request = proposal.route.request
        selected = proposal.route.selected
        if not proposal.attempt_id or selected is None or now.utcoffset() is None:
            return SendDenied("invalid_attempt")
        try:
            binding = _proposal_binding(proposal)
        except ValueError:
            return SendDenied("invalid_attempt")

        try:
            with self._session(write=True) as db:
                auth = db.execute(
                    "SELECT * FROM fixture_authorization WHERE execution_id = ?", (request.execution_id,)
                ).fetchone()
                if auth is None or auth["actor_id"] != request.actor_id:
                    raise _Denied("unauthorized_attempt")
                previous = db.execute(
                    "SELECT 1 FROM fixture_claim WHERE execution_id = ?", (request.execution_id,)
                ).fetchone()
                if auth["fingerprint"] != binding:
                    raise _Denied("idempotency_conflict" if previous else "unauthorized_attempt")
                if now >= min(selected.expires_at, datetime.fromisoformat(auth["expires_at"])):
                    raise _Denied("expired_authorization")
                if previous or db.execute(
                    "SELECT 1 FROM fixture_claim WHERE attempt_id = ?", (proposal.attempt_id,),
                ).fetchone():
                    raise _Denied("already_consumed")

                cost = auth["max_cost_micros"]
                for (budget_id,) in self._budgets(db, request.execution_id):
                    reserved = db.execute(
                        """UPDATE fixture_budget SET held_micros = held_micros + ?
                           WHERE id = ? AND ? <= limit_micros - held_micros - spent_micros""",
                        (cost, budget_id, cost),
                    )
                    if reserved.rowcount != 1:
                        raise _Denied("insufficient_platform_budget")

                yc = 0 if auth["owner"] else auth["max_yc"]
                if yc:
                    reserved = db.execute(
                        """UPDATE fixture_wallet SET held_yc = held_yc + ?
                           WHERE actor_id = ? AND ? <= balance_yc - held_yc""",
                        (yc, request.actor_id, yc),
                    )
                    if reserved.rowcount != 1:
                        raise _Denied("insufficient_yc")
                permit = uuid4().hex
                db.execute(
                    """INSERT INTO fixture_claim(execution_id, attempt_id, permit_ref, state)
                       VALUES (?, ?, ?, ?)""",
                    (request.execution_id, proposal.attempt_id, permit, "SEND_CONSUMED"),
                )
                return SendPermit(permit, proposal)
        except _Denied as denied:
            return SendDenied(str(denied))

    def record_attempt(self, evidence: AttemptEvidence) -> bool:
        return self._record(evidence, reconcile=False)

    def reconcile_attempt(self, evidence: AttemptEvidence) -> bool:
        """Resolve held usage from a verified reconciliation result in the fixture."""
        if evidence.status is not AttemptStatus.USAGE_RECORDED:
            raise ValueError("Reconciliation requires known usage")
        return self._record(evidence, reconcile=True)

    @staticmethod
    def _mark_pending(
        db, execution_id: str, request_id: str | None, response_id: str | None, *, fingerprint: str | None = None,
    ) -> None:
        db.execute(
            """UPDATE fixture_claim SET state = ?, provider_request_id = COALESCE(provider_request_id, ?),
               provider_response_id = COALESCE(provider_response_id, ?),
               pending_fingerprint = COALESCE(pending_fingerprint, ?) WHERE execution_id = ?""",
            ("AWAIT_RECONCILIATION", request_id, response_id, fingerprint, execution_id),
        )

    def _record(self, evidence: AttemptEvidence, *, reconcile: bool) -> bool:
        proposal = evidence.permit.proposal
        execution_id = proposal.route.request.execution_id
        with self._session(write=True) as db:
            claim = db.execute(
                """SELECT a.*, c.state, c.terminal_fingerprint, c.pending_fingerprint,
                          c.provider_request_id, c.provider_response_id
                   FROM fixture_claim c JOIN fixture_authorization a USING(execution_id)
                   WHERE c.execution_id = ? AND c.attempt_id = ? AND c.permit_ref = ?""",
                (execution_id, proposal.attempt_id, evidence.permit.permit_ref),
            ).fetchone()
            if claim is None or claim["fingerprint"] != _proposal_binding(proposal):
                raise ValueError("Evidence does not match a consumed permit")
            stream = evidence.stream
            response_id = stream.response_id if stream is not None else None
            observed_ids = {
                "provider_request_id": evidence.provider_request_id,
                "provider_response_id": response_id,
            }
            if any(
                claim[field] is not None and claim[field] != observed
                and (observed is not None or evidence.status is AttemptStatus.USAGE_RECORDED)
                for field, observed in observed_ids.items()
            ):
                raise ValueError("Evidence does not match the observed provider attempt")
            if evidence.status is AttemptStatus.AWAIT_RECONCILIATION:
                if claim["terminal_fingerprint"] is None:
                    self._mark_pending(db, execution_id, evidence.provider_request_id, response_id)
                return False
            if (
                evidence.status is not AttemptStatus.USAGE_RECORDED or stream is None or stream.issue is not None
                or stream.usage.status is not UsageStatus.KNOWN or stream.usage.counters is None
                or stream.usage.normalizer_revision != proposal.normalizer_revision
                or stream.response_id is None or stream.finish_reason is None
            ):
                raise ValueError("Settlement requires complete, normalized usage tied to this permit")
            fingerprint = _digest({"provider_request_id": evidence.provider_request_id, "stream": asdict(stream)})
            if claim["terminal_fingerprint"] is not None:
                if claim["terminal_fingerprint"] != fingerprint:
                    raise ValueError("Conflicting settled evidence")
                return True
            if not reconcile and claim["pending_fingerprint"] == fingerprint:
                return False
            if reconcile != (claim["state"] == "AWAIT_RECONCILIATION"):
                raise ValueError("Pending usage must be resolved through reconciliation")

            cost, actual_yc = FixtureRates(**json.loads(claim["rates"])).price(stream.usage.counters)
            held_cost = claim["max_cost_micros"]
            held_yc = 0 if claim["owner"] else claim["max_yc"]
            charged_yc = 0 if claim["owner"] else actual_yc
            if cost > held_cost or charged_yc > held_yc:
                self._mark_pending(db, execution_id, evidence.provider_request_id, response_id, fingerprint=fingerprint)
                return False

            for (budget_id,) in self._budgets(db, execution_id):
                db.execute(
                    "UPDATE fixture_budget SET held_micros = held_micros - ?, spent_micros = spent_micros + ? WHERE id = ?",
                    (held_cost, cost, budget_id),
                )
            if held_yc:
                db.execute(
                    """UPDATE fixture_wallet SET held_yc = held_yc - ?, balance_yc = balance_yc - ?,
                       charged_yc = charged_yc + ? WHERE actor_id = ?""",
                    (held_yc, charged_yc, charged_yc, claim["actor_id"]),
                )
            db.execute(
                """UPDATE fixture_claim SET state = ?, terminal_fingerprint = ?, cost_micros = ?, yc_charged = ?,
                   provider_request_id = ?, provider_response_id = ? WHERE execution_id = ?""",
                ("SETTLED", fingerprint, cost, charged_yc, evidence.provider_request_id, response_id, execution_id),
            )
            return True

    def budget(self, budget_id: str) -> BudgetSnapshot:
        with self._session() as db:
            row = db.execute(
                "SELECT limit_micros, held_micros, spent_micros FROM fixture_budget WHERE id = ?", (budget_id,)
            ).fetchone()
            return BudgetSnapshot(*row)

    def wallet(self, actor_id: str) -> WalletSnapshot:
        with self._session() as db:
            row = db.execute(
                "SELECT balance_yc, held_yc, charged_yc FROM fixture_wallet WHERE actor_id = ?", (actor_id,)
            ).fetchone()
            return WalletSnapshot(*row)

    def execution(self, execution_id: str) -> ExecutionSnapshot | None:
        with self._session() as db:
            row = db.execute(
                "SELECT state, cost_micros, yc_charged FROM fixture_claim WHERE execution_id = ?", (execution_id,)
            ).fetchone()
            return ExecutionSnapshot(*row) if row is not None else None
