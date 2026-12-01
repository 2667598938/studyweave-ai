import json,copy,sys,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'reference'))
from verify import run,verify_math,tree_order
A=json.loads((R/'fixtures/authority.json').read_text()); C=json.loads((R/'fixtures/cases.json').read_text())
class Reference(unittest.TestCase):
    def test_revocation(self):
        a=copy.deepcopy(A);a['evidence']['E-math1-sqrt']['valid']=False;self.assertEqual(run(C[0]['case'],a)['status'],'BLOCKED')
    def test_epoch(self):
        a=copy.deepcopy(A);a['epoch']=2;self.assertEqual(run(C[0]['case'],a)['status'],'BLOCKED')
    def test_offline_authority(self):
        a=copy.deepcopy(A);a['available']=False;self.assertEqual(run(C[0]['case'],a)['status'],'BLOCKED')
    def test_unknown_domain(self): self.assertEqual(verify_math('SQRT_SQUARE',{'domain':'UNSPECIFIED','answer':'X'})[0],'UNKNOWN')
    def test_bool_as_int(self):
        with self.assertRaises(ValueError):verify_math('DET_2X2',{'matrix':[1,True,3,4],'answer':-2})
    def test_control_zero_leading(self): self.assertEqual(verify_math('HURWITZ_2',{'coeff':[0,2,3],'system':'CONTINUOUS_CHARACTERISTIC','answer':True})[0],'UNKNOWN')
    def test_control_zero_damping(self): self.assertEqual(verify_math('HURWITZ_2',{'coeff':[1,0,1],'system':'CONTINUOUS_CHARACTERISTIC','answer':False})[0],'PASS')
    def test_tree_cycle(self):
        with self.assertRaises(ValueError):tree_order({'root':'A','nodes':{'A':['A',None]},'order':'IN','answer':['A']})
    def test_tree_shared_child(self):
        with self.assertRaises(ValueError):tree_order({'root':'A','nodes':{'A':['B','B'],'B':[None,None]},'order':'IN','answer':['B','A','B']})
    def test_rational_no_solution(self): self.assertEqual(verify_math('RATIONAL_ROOTS',{'numerator':[-1,1],'denominator':[-1,1],'answer':[],'domain':'REAL'})[0],'PASS')
    def test_multi_claim_fail_closed(self):
        a=copy.deepcopy(A); q=copy.deepcopy(C[0]["case"]); claim=copy.deepcopy(C[6]["case"]["claims"][0]);claim["key"]="second";q["claims"].append(claim); a["tasks"][q["task"]]["second"]=copy.deepcopy(a["tasks"][C[6]["case"]["task"]]["answer"]); self.assertEqual(run(q,a)["status"],"VERIFIED_FIXTURE");claim["payload"]["answer"]=[-1,1]; self.assertIsNone(run(q,a)["rendered"])
    def test_all_support_spans(self):
        a=copy.deepcopy(A); q=copy.deepcopy(C[0]["case"]);l=copy.deepcopy(C[6]["case"]["claims"][0]["evidence"][0]);a["tasks"][q["task"]]["answer"]["supports"].append(l["id"]);l["end"]=1;l["quote"]=l["quote"][:1];q["claims"][0]["evidence"].append(l);self.assertEqual(run(q,a)["status"],"ABSTAIN")
    def test_render_only_verified(self):
        for c in C:
            r=run(c['case'],A);self.assertEqual(r['rendered'] is not None,r['status']=='VERIFIED_FIXTURE')

def mk(case):
    def t(self): self.assertEqual(run(case['case'],A)['status'],case['expected_status'])
    return t
for i,c in enumerate(C):setattr(Reference,'test_fixture_%03d'%i,mk(c))
if __name__=='__main__':unittest.main(verbosity=2)
