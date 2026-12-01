from dataclasses import dataclass
from enum import Enum
from decimal import Decimal
from typing import Optional

class PermitState(str, Enum):
    ISSUED='ISSUED'; CLAIMED='CLAIMED'; UNKNOWN='UNKNOWN'; SETTLED='SETTLED'; RELEASED='RELEASED'; REVOKED='REVOKED'; EXPIRED='EXPIRED'
class ApprovalState(str, Enum):
    PENDING='PENDING'; APPROVED='APPROVED'; REJECTED='REJECTED'; EXPIRED='EXPIRED'; CANCELLED='CANCELLED'; EXECUTING='EXECUTING'; SUCCEEDED='SUCCEEDED'; FAILED='FAILED'; UNKNOWN='UNKNOWN'

@dataclass
class Budget:
    cap: Decimal
    reserved: Decimal=Decimal('0')
    settled: Decimal=Decimal('0')
    overage: Decimal=Decimal('0')
    state: str='OPEN'
    def reserve(self, amount: Decimal):
        if amount <= 0: raise ValueError('INVALID_AMOUNT')
        if self.state != 'OPEN': raise ValueError('BUDGET_NOT_OPEN')
        if self.reserved + self.settled + amount > self.cap: raise ValueError('BUDGET_EXHAUSTED')
        self.reserved += amount
    def settle(self, held: Decimal, actual: Decimal):
        if held <= 0 or actual < 0: raise ValueError('INVALID_AMOUNT')
        if self.reserved < held: raise ValueError('HOLD_MISSING')
        self.reserved -= held
        covered=min(actual, held)
        self.settled += covered
        extra=max(Decimal('0'), self.reserved + self.settled - self.cap)
        if actual > held or extra > 0:
            self.overage += max(actual-held, extra)
            self.state='FROZEN'
    def mark_unknown(self, held: Decimal):
        if held <= 0 or self.reserved < held: raise ValueError('HOLD_MISSING')
        # Hold remains reserved; do not free it.
        return self.reserved
    def release_no_send(self, held: Decimal, proof: bool):
        if not proof: raise ValueError('NO_SEND_PROOF_REQUIRED')
        if self.reserved < held: raise ValueError('HOLD_MISSING')
        self.reserved -= held

@dataclass
class Permit:
    state: PermitState=PermitState.ISSUED
    claim_id: Optional[str]=None
    claim_key: Optional[str]=None
    claimed_by: Optional[str]=None
    egress_started: bool=False
    payload_hash: str=''
    def claim(self, claim_id: str, idempotency_key: str, service_principal: str, now_valid: bool, authorization_active: bool, budget_open: bool):
        if self.state == PermitState.CLAIMED:
            if idempotency_key == self.claim_key and service_principal == self.claimed_by:
                return self.claim_id  # same request replay; no new claim
            raise ValueError('CLAIM_ALREADY_BOUND')
        if self.state != PermitState.ISSUED: raise ValueError('PERMIT_NOT_ISSUED')
        if not now_valid: raise ValueError('PERMIT_EXPIRED')
        if not authorization_active: raise ValueError('AUTHORIZATION_INACTIVE')
        if not budget_open: raise ValueError('BUDGET_NOT_OPEN')
        self.state=PermitState.CLAIMED; self.claim_id=claim_id; self.claim_key=idempotency_key; self.claimed_by=service_principal
        return self.claim_id
    def start_egress(self):
        if self.state != PermitState.CLAIMED: raise ValueError('NOT_CLAIMED')
        if self.egress_started: raise ValueError('EGRESS_ALREADY_STARTED')
        self.egress_started=True
    def timeout_after_claim(self):
        if self.state != PermitState.CLAIMED or not self.egress_started: raise ValueError('NO_EGRESS_TO_TIMEOUT')
        self.state=PermitState.UNKNOWN
    def settle(self):
        if self.state not in (PermitState.CLAIMED, PermitState.UNKNOWN): raise ValueError('NOT_SETTLEABLE')
        self.state=PermitState.SETTLED
    def release(self, no_send_proof: bool):
        if self.state not in (PermitState.ISSUED, PermitState.EXPIRED, PermitState.REVOKED, PermitState.UNKNOWN): raise ValueError('CLAIMED_PERMIT_CANNOT_RELEASE')
        if not no_send_proof: raise ValueError('NO_SEND_PROOF_REQUIRED')
        self.state=PermitState.RELEASED

def approval_quorum_met(requester: str, reviewer_principals: list[str], required: int, reviewer_roles: dict[str,set[str]], allowed_roles: set[str]) -> bool:
    if required < 1: raise ValueError('INVALID_QUORUM')
    valid=set()
    for principal in reviewer_principals:
        if principal == requester: continue
        if reviewer_roles.get(principal,set()).intersection(allowed_roles): valid.add(principal)
    return len(valid) >= required

def can_execute(state: ApprovalState, policy_hash_matches: bool, target_version_matches: bool, request_not_expired: bool, handler_allowlisted: bool) -> bool:
    return (state == ApprovalState.APPROVED and policy_hash_matches and target_version_matches and request_not_expired and handler_allowlisted)

def can_emergency(action: str, allowed: set[str], mfa_fresh: bool, incident_ref: str, environment: str) -> bool:
    return action in allowed and mfa_fresh and bool(incident_ref.strip()) and environment in {'TEST','STAGING','PRODUCTION'}
