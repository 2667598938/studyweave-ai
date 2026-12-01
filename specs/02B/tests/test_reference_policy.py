import unittest
from dataclasses import replace
from reference_policy import Context,Permit,check,snapshot,bucket
class PolicyTests(unittest.TestCase):
 def test_default(self): self.assertEqual(check(Context()),"ALLOW")
 def test_auth_boundary(self):
  for t,e in [(9,"AUTH_DENIED"),(10,"ALLOW"),(99,"ALLOW"),(100,"AUTH_DENIED")]:self.assertEqual(check(replace(Context(),now=t)),e)
 def test_provider_block(self):self.assertEqual(check(replace(Context(),provider_state="SUSPENDED")),"BLOCKED")
 def test_model_states(self):
  for state in ("DRAFT","DRAINING","DISABLED","BLOCKED"):self.assertEqual(check(replace(Context(),state=state)),"BLOCKED")
 def test_failclosed(self):self.assertEqual(check(replace(Context(),core_available=False)),"CORE_UNAVAILABLE")
 def test_provider_recovery(self):self.assertEqual(check(replace(Context(),provider_epoch=2)),"STALE_RELEASE")
 def test_invalid_authorization(self):
  for kw in ({"scope":"DIRECT_ONLY"},{"auth_status":"REVOKED"},{"region_allowed":False}):self.assertEqual(check(replace(Context(),**kw)),"AUTH_DENIED")
 def test_dependencies(self):
  for k in ("credential_active","price_valid","evidence_valid"):self.assertEqual(check(replace(Context(),**{k:False})),"DEPENDENCY_INVALID")
 def test_request_restrictions(self):
  for k in ("entitlement","allowed_capability","exam_allowed","budget_reserved"):self.assertEqual(check(replace(Context(),**{k:False})),"REQUEST_DENIED")
 def test_canary(self):
  for bp in (0,500):self.assertEqual(check(replace(Context(),bps=bp)),"NOT_IN_AUDIENCE")
  self.assertEqual(check(replace(Context(),bps=501)),"ALLOW")
  self.assertEqual(check(replace(Context(),state="ACTIVE",audience_allowed=False)),"NOT_IN_AUDIENCE")
 def test_stable_bucket(self):
  self.assertEqual(bucket("u","m",b"test"),bucket("u","m",b"test"));self.assertTrue(0<=bucket("u","m",b"test")<10000)
 def test_single_claim(self):
  c=Context();p=Permit(snapshot(c),60);self.assertTrue(p.claim(c));self.assertFalse(p.claim(c))
 def test_stop_before_claim(self):
  c=Context();p=Permit(snapshot(c),60);self.assertFalse(p.claim(replace(c,state="BLOCKED",model_epoch=2)))
 def test_claim_before_stop(self):
  c=Context();p=Permit(snapshot(c),60);self.assertTrue(p.claim(c));self.assertFalse(p.revoke());self.assertEqual(p.receipt("UNKNOWN"),"HOLD")
 def test_stale_version(self):
  c=Context();p=Permit(snapshot(c),60);self.assertFalse(p.claim(replace(c,credential_version=2)))
 def test_expired_permit(self):
  c=Context();p=Permit(snapshot(c),50);self.assertFalse(p.claim(c))
 def test_wrong_worker(self):
  c=Context();p=Permit(snapshot(c),60);self.assertFalse(p.claim(c,"wrong"))
 def test_unknown_then_settle(self):
  c=Context();p=Permit(snapshot(c),60);p.claim(c);self.assertEqual(p.receipt("UNKNOWN"),"HOLD");self.assertEqual(p.receipt("KNOWN_USAGE",True),"SETTLE");self.assertEqual(p.receipt("KNOWN_USAGE",True),"NO_CHANGE")
 def test_no_unproven_release(self):
  c=Context();p=Permit(snapshot(c),60);p.claim(c);self.assertEqual(p.receipt("PROVEN_NOT_SENT"),"HOLD");self.assertEqual(p.receipt("PROVEN_NOT_SENT",True),"RELEASE")
 def test_revoke_unclaimed(self):
  c=Context();p=Permit(snapshot(c),60);self.assertTrue(p.revoke());self.assertFalse(p.claim(c))
if __name__=="__main__":unittest.main()
