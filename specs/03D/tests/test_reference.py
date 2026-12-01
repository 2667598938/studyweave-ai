import sys,json,unittest,copy,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'reference'))
from retrieval import *
from run_demo import run
P=Path(__file__).resolve().parents[1]/'fixtures'
class TestRetrieval(unittest.TestCase):
    def setUp(self):
        self.docs=json.loads((P/'corpus.json').read_text());self.auth={d['scope']:(d['revision'],d['epoch'],'READY') for d in self.docs};self.kw=dict(auth=self.auth,principal='A',scopes=set(self.auth),subject=None,generation='sandbox-v1',final_auth=self.auth,final_generation='sandbox-v1')
    def s(self,q='中序遍历',**kw):return search(q,self.docs,**(self.kw|kw))
    def test_cjk(self):self.assertIn('b:中序',tokens('中序'))
    def test_no_bridge(self):self.assertNotIn('b:中序',tokens('中 序'))
    def test_cpp(self):self.assertIn('c++',tokens('C++'))
    def test_minus(self):self.assertIn('-',tokens('x-2'))
    def test_empty(self):
        with self.assertRaises(ValueError):self.s(' ')
    def test_punctuation(self):
        with self.assertRaises(ValueError):self.s('！')
    def test_long(self):
        with self.assertRaises(ValueError):self.s('a'*1001)
    def test_bad_k(self):
        with self.assertRaises(ValueError):self.s(k=0)
    def test_depth(self):
        with self.assertRaises(ValueError):self.s(k=6,depth=5)
    def test_bad_threshold(self):
        with self.assertRaises(ValueError):self.s(threshold=float('nan'))
    def test_empty_docs(self):self.assertEqual(bm25('x',[]),[])
    def test_no_overlap_bm25(self):self.assertEqual(bm25('xyzzy',self.docs),[])
    def test_rank_tie(self):self.assertEqual(rank({'b':1,'a':1},2),[('a',1),('b',1)])
    def test_nonfinite(self):
        with self.assertRaises(ValueError):rank({'a':float('inf')},1)
    def test_rrf(self):self.assertAlmostEqual(rrf([[('a',1)],[('a',9)]],1)[0][1],2/61)
    def test_rrf_duplicates(self):
        with self.assertRaises(ValueError):rrf([[('a',1),('a',2)]])
    def test_rrf_empty(self):self.assertEqual(rrf([[],[]]),[])
    def test_rerank_unknown(self):
        with self.assertRaises(PermissionError):rerank('x',[('UNKNOWN',1)],self.docs)
    def test_initial_authority(self):
        with self.assertRaises(PermissionError):self.s(auth=None)
    def test_final_authority(self):
        with self.assertRaises(PermissionError):self.s(final_auth=None)
    def test_generation_changed(self):
        with self.assertRaises(PermissionError):self.s(final_generation='old')
    def test_revoked(self):self.assertEqual(self.s(final_auth={})['hits'],[])
    def test_epoch_changed(self):self.assertEqual(self.s(final_auth={k:(v[0],2,'READY') for k,v in self.auth.items()})['hits'],[])
    def test_scope(self):self.assertEqual(self.s(scopes=set())['hits'],[])
    def test_subject(self):self.assertTrue(all(next(d for d in self.docs if d['id']==i)['subject']=='CONTROL' for i,_ in self.s('传递函数',subject='CONTROL')['hits']))
    def test_private(self):
        for d in self.docs:d['owner']='B'
        self.assertEqual(self.s()['hits'],[])
    def test_private_own(self):
        for d in self.docs:d['owner']='A'
        self.assertTrue(self.s()['hits'])
    def test_production_excluded(self):
        for d in self.docs:d['sandbox']=False
        self.assertEqual(self.s()['hits'],[])
    def test_placeholder(self):self.assertNotIn('C15',{d['id'] for d in allowed(self.docs,self.auth,'A',set(self.auth),None,'sandbox-v1')})
    def test_duplicate(self):
        self.docs.append(self.docs[0]);
        with self.assertRaises(ValueError):self.s()
    def test_wrong_method(self):
        with self.assertRaises(ValueError):self.s(method='fake')
    def test_empty_gate(self):self.assertEqual(self.s(scopes=set())['gate'],'INSUFFICIENT')
    def test_no_publication(self):self.assertEqual(self.s()['formal_publication'],'BLOCKED')
    def test_high_threshold(self):self.assertEqual(self.s('中序遍历是什么以及其他应用场景',threshold=1)['gate'],'INSUFFICIENT')
    def test_metrics(self):self.assertEqual(metrics(['a','b'],{'a':1,'b':2},2)['mrr'],.5)
    def test_no_positive(self):self.assertIsNone(metrics(['a'],{'a':1},5))
    def test_metrics_duplicates(self):
        with self.assertRaises(ValueError):metrics(['a','a'],{'a':2},2)
    def test_fixture_labels(self):
        for q in json.loads((P/'qrels.json').read_text()):
            self.assertTrue(set(q['qrels'])<={d['id'] for d in self.docs if d['eligible']});self.assertEqual(q['answerable'],2 in q['qrels'].values())
    def test_replay(self):self.assertEqual(json.loads(json.dumps(run())),json.loads((P/'retrieval_results.json').read_text()))
if __name__=='__main__':unittest.main(verbosity=2)
