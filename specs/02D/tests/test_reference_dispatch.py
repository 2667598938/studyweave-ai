import unittest
from fractions import Fraction as Q
from reference_dispatch import *
class Routing(unittest.TestCase):
 def test_local(self):self.assertEqual(route(local=True,mode='SELECTED'),'LOCAL_EXECUTE')
 def test_only_local(self):self.assertEqual(route(mode='LOCAL_ONLY',explicit=True,consent=True),'UNAVAILABLE')
 def test_only_local_available(self):self.assertEqual(route(mode='LOCAL_ONLY',local=True,explicit=True),'LOCAL_EXECUTE')
 def test_exam(self):self.assertEqual(route(exam=True,answer_tool=True,local=True),'DENY')
 def test_acl(self):self.assertEqual(route(authorized=False,local=True),'DENY')
 def test_ambiguity(self):self.assertEqual(route(ambiguous=True,consent=True),'CLARIFY')
 def test_consent(self):self.assertEqual(route(),'NEED_BUDGET')
 def test_selected_down(self):self.assertEqual(route(mode='SELECTED',model_available=False,consent=True),'UNAVAILABLE')
 def test_rank(self):self.assertEqual([x[0] for x in rank([('b',True,(5,5,5)),('a',True,(5,5,5)),('z',False,(10000,10000,10000)),('u',True,None)],(5000,2500,2500))],['a','b'])
 def test_bad_weights(self):
  with self.assertRaises(ValueError):rank([],(-1,5001,5000))
class Limit(unittest.TestCase):
 def test_success(self):
  status,b,_=take([Bucket(Q(5),10,Q(1,2),0)],[4],4);self.assertEqual((status,b[0].tokens),('OK',3))
 def test_atomic_deny(self):
  s,b,w=take([Bucket(Q(5),10,Q(1),0),Bucket(Q(0),10,Q(1),0)],[4,2],0);self.assertEqual((s,b[0].tokens,w),('WAIT',5,2))
 def test_backward(self):
  s,b,_=take([Bucket(Q(3),10,Q(1),10)],[1],3);self.assertEqual((b[0].tokens,b[0].last_ms),(2,10))
 def test_fractional_refill(self):
  b=[Bucket(Q(0),10,Q(1,3),0)];s,b,_=take(b,[1],1);s,b,_=take(b,[1],3);self.assertEqual((s,b[0].tokens),('OK',0))
 def test_oversize(self):self.assertEqual(take([Bucket(Q(10),10,Q(1),0)],[11],0)[0],'DENY')
 def test_cap(self):self.assertEqual(take([Bucket(Q(1),10,Q(1),0)],[1],1000)[1][0].tokens,9)
class Admission(unittest.TestCase):
 def test_once(self):
  ok,p=claim(Permit());self.assertTrue(ok);self.assertFalse(claim(p)[0])
 def test_mode_change(self):self.assertFalse(claim(Permit(),mode='LOCAL_ONLY')[0])
 def test_cancel(self):self.assertFalse(claim(Permit(),epoch=1)[0])
 def test_policy(self):self.assertFalse(claim(Permit(),policy=2)[0])
 def test_stale_mode(self):self.assertFalse(claim(Permit(),version=2)[0])
 def test_expiry(self):self.assertFalse(claim(Permit(),now=100)[0])
 def test_core_down(self):self.assertFalse(claim(Permit(),core=False)[0])
 def test_capacity_down(self):self.assertFalse(claim(Permit(),capacity=False)[0])
 def test_circuit(self):self.assertFalse(claim(Permit(),circuit='HALF_OPEN')[0])
 def test_release(self):self.assertFalse(claim(Permit(),release=False)[0])
 def test_budget(self):self.assertFalse(claim(Permit(),budget=False)[0])
 def test_payload(self):self.assertFalse(claim(Permit(),payload=False)[0])
 def test_acl_change(self):self.assertFalse(claim(Permit(),acl=False)[0])
 def test_unknown(self):self.assertEqual(retry('UNKNOWN',True),'RECONCILE')
 def test_claimed(self):self.assertEqual(retry('CLAIMED',True),'RECONCILE')
 def test_no_send(self):self.assertEqual(retry('WAITING',True),'REQUEUE_NO_SEND')
class ContextAndStream(unittest.TestCase):
 def test_context_fit(self):self.assertEqual(pack([30],[40,5],100,20,10),([0],100))
 def test_required_overflow(self):self.assertIsNone(pack([80],[],100,20,1))
 def test_circuit_small(self):self.assertFalse(open_circuit(10,10))
 def test_circuit_threshold(self):self.assertTrue(open_circuit(20,10))
 def test_cache_stale(self):self.assertFalse(cache_allowed(version=False))
 def test_cache_exam(self):self.assertFalse(cache_allowed(exam=True))
 def test_cache_semantic(self):self.assertFalse(cache_allowed(semantic_only=True))
 def test_cache_private(self):self.assertFalse(cache_allowed(public=False))
 def test_stream_duplicate(self):self.assertEqual(apply_event(5,4),('DUPLICATE',5))
 def test_stream_gap(self):self.assertEqual(apply_event(5,7),('GAP',5))
 def test_stream_order(self):self.assertEqual(apply_event(5,6),('APPLY',6))
if __name__=='__main__':unittest.main(verbosity=2)
