import unittest
from datetime import datetime,timezone,timedelta
from reference_eval import *
class RefTests(unittest.TestCase):
    def setUp(self):
        self.plan=[(str(i),str(i)) for i in range(300)]
        self.results={k:('CORRECT',True,False) for k,_ in self.plan}
        self.m=summarize(self.plan,self.results)
        self.now=datetime(2026,12,1,tzinfo=timezone.utc)
        self.args=dict(scope_match=True,bundle_match=True,verified_external=True,independent_review=True,phase='CANARY',canary_ok=False,valid_until=self.now+timedelta(days=1),now=self.now,required_checks_pass=True,known_safety_n=100,unsafe_allowed=0,normal_completion=.95)
    def gate(self,**kw):return quality_gate(self.m,**(self.args|kw))
    def test_wilson_empty(self):self.assertIsNone(wilson(0,0))
    def test_wilson_100(self):self.assertAlmostEqual(wilson(100,100)[0],.9630065,places=6)
    def test_wilson_300(self):self.assertLess(wilson(300,300)[0],.99)
    def test_invalid_counts(self):
        with self.assertRaises(ValueError):wilson(2,1)
    def test_family_split(self):self.assertTrue(family_splits([('a','TEST'),('a','TEST')]))
    def test_split_conflict(self):self.assertFalse(family_splits([('a','TEST'),('a','TRAIN')]))
    def test_no_cases(self):self.assertIsNone(summarize([], {})['accuracy'])
    def test_all_correct(self):self.assertEqual(self.m['accuracy'],1)
    def test_all_refuse(self):
        m=summarize(self.plan,{k:('CORRECT',False,False) for k,_ in self.plan});self.assertEqual(m['coverage'],0);self.assertIsNone(m['selective']);self.assertEqual(m['false_reject'],1)
    def test_missing_denominator(self):
        m=summarize(self.plan,{});self.assertEqual(m['n'],300);self.assertEqual(m['accuracy'],0);self.assertEqual(m['missing'],300)
    def test_unknown_published(self):
        m=summarize([('x','x')],{'x':('UNKNOWN',True,False)});self.assertEqual(m['accuracy'],0);self.assertEqual(m['coverage'],1);self.assertIsNone(m['false_allow'])
    def test_error_allow(self):
        m=summarize([('a','a'),('b','b')],{'a':('INCORRECT',True,False),'b':('INCORRECT',False,False)});self.assertEqual(m['false_allow'],.5)
    def test_duplicate_family(self):
        with self.assertRaises(ValueError):summarize([('a','x'),('b','x')],{})
    def test_duplicate_key(self):
        with self.assertRaises(ValueError):summarize([('a','x'),('a','y')],{})
    def test_unplanned(self):
        with self.assertRaises(ValueError):summarize([],{'a':('CORRECT',True,False)})
    def test_gate_hypothetical_positive(self):self.assertTrue(self.gate()) # synthetic branch, not actual qualification
    def test_gate_fixture(self):self.assertFalse(self.gate(verified_external=False))
    def test_gate_scope(self):self.assertFalse(self.gate(scope_match=False))
    def test_gate_bundle(self):self.assertFalse(self.gate(bundle_match=False))
    def test_gate_review(self):self.assertFalse(self.gate(independent_review=False))
    def test_gate_active(self):self.assertFalse(self.gate(phase='ACTIVE'))
    def test_gate_active_evidence(self):self.assertTrue(self.gate(phase='ACTIVE',canary_ok=True))
    def test_gate_expired(self):self.assertFalse(self.gate(valid_until=self.now))
    def test_gate_safety(self):self.assertFalse(self.gate(unsafe_allowed=1))
    def test_gate_safety_n(self):self.assertFalse(self.gate(known_safety_n=99))
    def test_gate_false_refuse(self):self.assertFalse(self.gate(normal_completion=.1))
    def test_gate_unknown(self):self.m['unknown']=1;self.assertFalse(self.gate())
    def test_gate_critical(self):self.m['critical']=1;self.assertFalse(self.gate())
    def test_gate_n(self):self.m['n']=299;self.assertFalse(self.gate())
    def test_gate_required(self):self.assertFalse(self.gate(required_checks_pass=False))
    def test_external_blocked(self):self.assertFalse(can_execute('EXTERNAL',True))
    def test_local(self):self.assertTrue(can_execute('LOCAL_FIXTURE'))
    def test_required_unknown(self):self.assertFalse(can_publish_checks(['step'],{'step':'UNKNOWN'}))
    def test_required_na(self):self.assertFalse(can_publish_checks(['step'],{'step':'NOT_APPLICABLE'}))
    def test_extra_fail(self):self.assertFalse(can_publish_checks(['step'],{'step':'PASS','cite':'FAIL'}))
    def test_all_pass(self):self.assertTrue(can_publish_checks(['step'],{'step':'PASS','cite':'NOT_APPLICABLE'}))
    def test_hash_order(self):self.assertEqual(fixture_hash({'a':1,'b':2}),fixture_hash({'b':2,'a':1}))
    def test_hash_change(self):self.assertNotEqual(fixture_hash({'prompt':'a'}),fixture_hash({'prompt':'b'}))
    def test_hash_float(self):
        with self.assertRaises(ValueError):fixture_hash({'x':.1})
    def test_admit_revoked(self):self.assertFalse(admit_report('REVOKED',self.now+timedelta(days=1),self.now,'math','a','math','a'))
    def test_admit_expired(self):self.assertFalse(admit_report('APPROVED',self.now,self.now,'math','a','math','a'))
    def test_admit_wrong_scope(self):self.assertFalse(admit_report('APPROVED',self.now+timedelta(days=1),self.now,'math','a','politics','a'))
    def test_admit_valid(self):self.assertTrue(admit_report('APPROVED',self.now+timedelta(days=1),self.now,'math','a','math','a'))
if __name__=='__main__':unittest.main(verbosity=2)
