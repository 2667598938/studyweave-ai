import unittest
from decimal import Decimal
from reference_platform_ai import Budget, Permit, PermitState, ApprovalState, approval_quorum_met, can_execute, can_emergency

class BudgetTests(unittest.TestCase):
 def test_reserve_within_cap(self):
  b=Budget(Decimal('100')); b.reserve(Decimal('40')); self.assertEqual(b.reserved,Decimal('40'))
 def test_reject_over_cap(self):
  b=Budget(Decimal('100'))
  with self.assertRaisesRegex(ValueError,'BUDGET_EXHAUSTED'): b.reserve(Decimal('101'))
 def test_reject_zero(self):
  with self.assertRaises(ValueError): Budget(Decimal('10')).reserve(Decimal('0'))
 def test_settlement_releases_hold_and_charges_actual(self):
  b=Budget(Decimal('100')); b.reserve(Decimal('40')); b.settle(Decimal('40'),Decimal('25'))
  self.assertEqual(b.reserved,Decimal('0')); self.assertEqual(b.settled,Decimal('25'))
 def test_unknown_keeps_hold(self):
  b=Budget(Decimal('100')); b.reserve(Decimal('40')); b.mark_unknown(Decimal('40')); self.assertEqual(b.reserved,Decimal('40'))
 def test_no_send_release_requires_proof(self):
  b=Budget(Decimal('100')); b.reserve(Decimal('40'))
  with self.assertRaisesRegex(ValueError,'NO_SEND_PROOF_REQUIRED'): b.release_no_send(Decimal('40'),False)
 def test_no_send_release(self):
  b=Budget(Decimal('100')); b.reserve(Decimal('40')); b.release_no_send(Decimal('40'),True); self.assertEqual(b.reserved,Decimal('0'))
 def test_overage_freezes_budget(self):
  b=Budget(Decimal('100')); b.reserve(Decimal('40')); b.settle(Decimal('40'),Decimal('55'))
  self.assertEqual(b.state,'FROZEN'); self.assertEqual(b.settled,Decimal('40')); self.assertEqual(b.overage,Decimal('15'))
 def test_overage_does_not_break_cap_covered_settled_invariant(self):
  b=Budget(Decimal('100')); b.reserve(Decimal('40')); b.settle(Decimal('40'),Decimal('55'))
  self.assertLessEqual(b.reserved+b.settled,b.cap); self.assertEqual(b.overage,Decimal('15'))
 def test_frozen_budget_rejects_new_reserve(self):
  b=Budget(Decimal('100')); b.reserve(Decimal('40')); b.settle(Decimal('40'),Decimal('55'))
  with self.assertRaisesRegex(ValueError,'BUDGET_NOT_OPEN'): b.reserve(Decimal('1'))
 def test_missing_hold_rejected(self):
  with self.assertRaisesRegex(ValueError,'HOLD_MISSING'): Budget(Decimal('10')).settle(Decimal('1'),Decimal('1'))

class PermitTests(unittest.TestCase):
 def test_claim_once(self):
  p=Permit(); p.claim('c1','idem-1','svc-eval',True,True,True); self.assertEqual(p.state,PermitState.CLAIMED)
  with self.assertRaisesRegex(ValueError,'CLAIM_ALREADY_BOUND'): p.claim('c2','idem-2','svc-eval',True,True,True)
 def test_same_claim_idempotency_key_returns_same_claim(self):
  p=Permit(); first=p.claim('c1','idem-1','svc',True,True,True); second=p.claim('c2','idem-1','svc',True,True,True); self.assertEqual(first,second)
 def test_different_claim_key_rejected(self):
  p=Permit(); p.claim('c1','idem-1','svc',True,True,True)
  with self.assertRaisesRegex(ValueError,'CLAIM_ALREADY_BOUND'): p.claim('c2','idem-2','svc',True,True,True)
 def test_egress_gate_allows_only_one_send(self):
  p=Permit(); p.claim('c1','idem-1','svc',True,True,True); p.start_egress()
  with self.assertRaisesRegex(ValueError,'EGRESS_ALREADY_STARTED'): p.start_egress()
 def test_unknown_can_release_only_with_no_send_proof(self):
  p=Permit(); p.claim('c1','idem-1','svc',True,True,True); p.start_egress(); p.timeout_after_claim()
  with self.assertRaisesRegex(ValueError,'NO_SEND_PROOF_REQUIRED'): p.release(False)
  p.release(True); self.assertEqual(p.state,PermitState.RELEASED)
 def test_expired_rejected(self):
  with self.assertRaisesRegex(ValueError,'PERMIT_EXPIRED'): Permit().claim('c','idem','svc',False,True,True)
 def test_revoked_authorization_rejected(self):
  with self.assertRaisesRegex(ValueError,'AUTHORIZATION_INACTIVE'): Permit().claim('c','idem','svc',True,False,True)
 def test_budget_frozen_rejected(self):
  with self.assertRaisesRegex(ValueError,'BUDGET_NOT_OPEN'): Permit().claim('c','idem','svc',True,True,False)
 def test_claim_timeout_unknown(self):
  p=Permit(); p.claim('c','idem','svc',True,True,True); p.start_egress(); p.timeout_after_claim(); self.assertEqual(p.state,PermitState.UNKNOWN)
 def test_unknown_can_settle_after_evidence(self):
  p=Permit(); p.claim('c','idem','svc',True,True,True); p.start_egress(); p.timeout_after_claim(); p.settle(); self.assertEqual(p.state,PermitState.SETTLED)
 def test_claimed_cannot_release_even_with_proof(self):
  p=Permit(); p.claim('c','idem','svc',True,True,True)
  with self.assertRaisesRegex(ValueError,'CLAIMED_PERMIT_CANNOT_RELEASE'): p.release(True)
 def test_issued_release_needs_proof(self):
  with self.assertRaisesRegex(ValueError,'NO_SEND_PROOF_REQUIRED'): Permit().release(False)
 def test_issued_release_with_proof(self):
  p=Permit(); p.release(True); self.assertEqual(p.state,PermitState.RELEASED)
 def test_settlement_only_after_claim(self):
  with self.assertRaisesRegex(ValueError,'NOT_SETTLEABLE'): Permit().settle()

class ApprovalTests(unittest.TestCase):
 def test_requester_cannot_review_self(self):
  roles={'ownerA':{'FINANCE_REVIEWER'}}
  self.assertFalse(approval_quorum_met('ownerA',['ownerA'],1,roles,{'FINANCE_REVIEWER'}))
 def test_independent_reviewer_counts(self):
  roles={'ownerB':{'FINANCE_REVIEWER'}}
  self.assertTrue(approval_quorum_met('ownerA',['ownerB'],1,roles,{'FINANCE_REVIEWER'}))
 def test_aliases_same_principal_count_once(self):
  roles={'ownerB':{'FINANCE_REVIEWER'}}
  self.assertFalse(approval_quorum_met('ownerA',['ownerB','ownerB'],2,roles,{'FINANCE_REVIEWER'}))
 def test_wrong_role_does_not_count(self):
  roles={'ownerB':{'CONTENT_EDITOR'}}
  self.assertFalse(approval_quorum_met('ownerA',['ownerB'],1,roles,{'FINANCE_REVIEWER'}))
 def test_two_distinct_reviewers(self):
  roles={'b':{'FINANCE_REVIEWER'},'c':{'SECURITY_REVIEWER'}}
  self.assertTrue(approval_quorum_met('a',['b','c'],2,roles,{'FINANCE_REVIEWER','SECURITY_REVIEWER'}))
 def test_pending_not_executable(self):
  self.assertFalse(can_execute(ApprovalState.PENDING,True,True,True,True))
 def test_approved_with_stale_target_not_executable(self):
  self.assertFalse(can_execute(ApprovalState.APPROVED,True,False,True,True))
 def test_approved_with_stale_policy_not_executable(self):
  self.assertFalse(can_execute(ApprovalState.APPROVED,False,True,True,True))
 def test_approved_allowlisted_executes(self):
  self.assertTrue(can_execute(ApprovalState.APPROVED,True,True,True,True))
 def test_unknown_handler_not_executable(self):
  self.assertFalse(can_execute(ApprovalState.APPROVED,True,True,True,False))
 def test_emergency_only_allowlisted_restrictive_action(self):
  allowed={'model.block_new_calls','platform_budget.freeze'}
  self.assertTrue(can_emergency('model.block_new_calls',allowed,True,'INC-1','PRODUCTION'))
  self.assertFalse(can_emergency('platform_budget.raise_cap',allowed,True,'INC-1','PRODUCTION'))
 def test_emergency_requires_fresh_mfa(self):
  self.assertFalse(can_emergency('model.block_new_calls',{'model.block_new_calls'},False,'INC-1','PRODUCTION'))
 def test_emergency_requires_incident(self):
  self.assertFalse(can_emergency('model.block_new_calls',{'model.block_new_calls'},True,'','PRODUCTION'))

if __name__=='__main__': unittest.main(verbosity=2)
