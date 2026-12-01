import unittest
from reference_policy import *
class PolicyTest(unittest.TestCase):
    def setUp(self): self.h=Head(True,5,8,False)
    def test_fetch_pause(self):
        h=suspend(self.h,'FETCH_ONLY'); self.assertEqual(h.epoch,5); self.assertFalse(permit(h,5,'FETCH','ALLOW')); self.assertTrue(permit(h,5,'DISPLAY','ALLOW'))
    def test_all_pause(self):
        h=suspend(self.h,'ALL'); self.assertEqual(h.epoch,6); self.assertFalse(permit(h,5,'DISPLAY','ALLOW'))
    def test_invalid_scope(self):
        with self.assertRaises(ValueError): suspend(self.h,'BAD')
    def test_unknown(self): self.assertFalse(permit(self.h,5,'INDEX','UNKNOWN'))
    def test_denied(self): self.assertFalse(permit(self.h,5,'DISPLAY','DENY'))
    def test_old_epoch(self): self.assertFalse(permit(self.h,4,'DISPLAY','ALLOW'))
    def test_expired(self): self.assertFalse(permit(self.h,5,'DISPLAY','ALLOW',current=False))
    def test_obligation(self): self.assertFalse(permit(self.h,5,'DISPLAY','ALLOW',obligations=False))
    def test_unavailable(self): self.assertFalse(permit(self.h,5,'DISPLAY','ALLOW',authority=False))
    def test_unknown_scope(self): self.assertIsNone(coverage(None,['a'],3)['ratio'])
    def test_empty_scope(self): self.assertIsNone(coverage([],[],0)['ratio'])
    def test_dedupe(self): self.assertEqual(coverage(['a','a','b'],['a','a','c'],1),dict(numerator=1,denominator=2,ratio=.5,unknown=1))
    def test_outside_scope(self): self.assertEqual(coverage(['a'],['b'],0)['numerator'],0)
    def test_match(self): self.assertTrue(candidate_match(1,1,True,True))
    def test_stale_match(self): self.assertFalse(candidate_match(1,2,True,True))
    def test_unreviewed_match(self): self.assertFalse(candidate_match(1,1,False,True))
    def test_scope_mismatch(self): self.assertFalse(candidate_match(1,1,True,False))
    def test_commit(self): self.assertTrue(can_commit(3,3,5,self.h,'LEASED',True,True))
    def test_old_fence(self): self.assertFalse(can_commit(2,3,5,self.h,'LEASED',True,True))
    def test_cancel(self): self.assertFalse(can_commit(3,3,5,self.h,'CANCELLED',True,True))
    def test_expired_lease(self): self.assertFalse(can_commit(3,3,5,self.h,'LEASED',False,True))
    def test_hash_mismatch(self): self.assertFalse(can_commit(3,3,5,self.h,'LEASED',True,False))
    def test_suspend_race(self): self.assertFalse(can_commit(3,3,5,suspend(self.h,'ALL'),'LEASED',True,True))
if __name__=='__main__': unittest.main()
