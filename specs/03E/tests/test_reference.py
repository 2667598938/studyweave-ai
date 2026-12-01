import unittest,sys,json,random
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'reference'))
from graph import Graph,GraphError,Snapshot
D=json.loads((Path(__file__).resolve().parents[1]/'fixtures/graph.json').read_text())
class TestGraph(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.g=Graph(D['nodes'],D['edges'],D['aliases']);cls.s=cls.g.snapshot('408')
 def e(self,a,b,k='REQ',id='Z'):return dict(id=id,**{'from':a,'to':b,'type':k,'reason':'test','review':'CANDIDATE'})
 def test_nodes(self):self.assertEqual(len(self.g.nodes),921)
 def test_edges(self):self.assertEqual(len(self.g.edges),124)
 def test_duplicate_node(self):
  with self.assertRaisesRegex(GraphError,'DUP_NODE'):Graph(D['nodes']+[D['nodes'][0]],[])
 def test_self(self):
  with self.assertRaisesRegex(GraphError,'BAD_EDGE'):Graph(D['nodes'],[self.e('K-DS04-001','K-DS04-001')])
 def test_dangling(self):
  with self.assertRaisesRegex(GraphError,'BAD_EDGE'):Graph(D['nodes'],[self.e('K-DS04-001','missing')])
 def test_duplicate_edge(self):
  with self.assertRaisesRegex(GraphError,'DUP_EDGE'):Graph(D['nodes'],D['edges']+[D['edges'][0]])
 def test_symmetric_duplicate(self):
  with self.assertRaisesRegex(GraphError,'DUP_EDGE'):Graph(D['nodes'],[self.e('K-DS04-008','K-DS04-009','RELATED'),self.e('K-DS04-009','K-DS04-008','RELATED','Y')])
 def test_cycle(self):
  with self.assertRaisesRegex(GraphError,'REQUIRED_CYCLE'):Graph(D['nodes'],D['edges']+[self.e('K-DS04-013','K-DS04-001')])
 def test_soft_cycle(self):Graph(D['nodes'],D['edges']+[self.e('K-DS04-013','K-DS04-001','REC')])
 def test_no_reason(self):
  e=self.e('K-DS04-001','K-DS04-003');e['reason']=' '
  with self.assertRaisesRegex(GraphError,'BAD_EVIDENCE'):Graph(D['nodes'],[e])
 def test_no_approved(self):
  e=self.e('K-DS04-001','K-DS04-003');e['review']='APPROVED'
  with self.assertRaisesRegex(GraphError,'BAD_EVIDENCE'):Graph(D['nodes'],[e])
 def test_topological(self):
  pos={n:i for i,n in enumerate(self.g.topo)};self.assertTrue(all(pos[e['from']]<pos[e['to']] for e in self.g.edges if e['type']=='REQ'))
 def test_shuffle(self):
  n=D['nodes'][:];e=D['edges'][:];random.Random(7).shuffle(n);random.Random(8).shuffle(e);h=Graph(n,e,D['aliases']);self.assertEqual(h.hash,self.g.hash);self.assertEqual(h.topo,self.g.topo)
 def test_alias(self):self.assertEqual(self.g.resolve(' bfs ',self.s,1)['ids'],['K-DS05-009'])
 def test_ambiguity(self):self.assertEqual(self.g.resolve('TLB',self.s,1)['state'],'AMBIGUOUS')
 def test_alias_scope(self):self.assertEqual(self.g.resolve('BFS',self.g.snapshot('301'),1)['state'],'UNKNOWN')
 def test_alias_denied(self):self.assertEqual(self.g.resolve('BFS',self.g.snapshot('408',deny=['K-DS05-009']),1)['ids'],[])
 def test_reconstruction(self):self.assertEqual([s['id'] for s in self.g.path('K-DS04-013',self.s,1)['steps']],['K-DS04-001','K-DS04-003','K-DS04-007','K-DS04-008','K-DS04-009','K-DS04-013'])
 def test_queue(self):self.assertIn('K-DS03-008',[s['id'] for s in self.g.path('K-DS04-011',self.s,1)['steps']])
 def test_shared_math(self):self.assertIn('K-LA05-005',self.g.snapshot('302').visible)
 def test_math_only(self):self.assertNotIn('K-MA09-013',self.g.snapshot('302').visible)
 def test_target_denied(self):self.assertEqual(self.g.path('K-MA09-013',self.s,1)['state'],'UNAVAILABLE')
 def test_prereq_denied(self):self.assertEqual(self.g.path('K-DS04-013',self.g.snapshot('408',deny=['K-DS04-009']),1)['state'],'DEPENDENCY_UNAVAILABLE')
 def test_path_limit(self):self.assertEqual(self.g.path('K-DS04-013',self.s,1,max_nodes=2)['state'],'LIMIT')
 def test_mastered(self):self.assertNotIn('K-DS04-009',[s['id'] for s in self.g.path('K-DS04-013',self.s,1,mastered=['K-DS04-009'])['steps']])
 def test_all_mastered(self):self.assertEqual(self.g.path('K-DS04-013',self.s,1,mastered=['K-DS04-013'])['state'],'ALREADY_ASSUMED_MASTERED')
 def test_soft_not_required(self):self.assertEqual(len(self.g.path('K-EN06-005',self.g.snapshot('204'),1)['steps']),1)
 def test_expand_zero(self):self.assertEqual(self.g.expand('K-DS04-009',self.s,1,depth=0)['nodes'],['K-DS04-009'])
 def test_expand_limit(self):self.assertTrue(self.g.expand('K-DS04-009',self.s,1,max_nodes=1)['truncated'])
 def test_expand_acl(self):self.assertNotIn('K-DS04-010',self.g.expand('K-DS04-009',self.g.snapshot('408',deny=['K-DS04-010']),1)['nodes'])
 def test_bad_depth(self):
  with self.assertRaisesRegex(GraphError,'BAD_LIMIT'):self.g.expand('K-DS04-009',self.s,1,depth=4)
 def test_stale(self):
  with self.assertRaisesRegex(GraphError,'STALE'):self.g.path('K-DS04-009',self.s,2)
 def test_wrong_hash(self):
  with self.assertRaisesRegex(GraphError,'STALE'):self.g.resolve('BFS',Snapshot('wrong',1,self.s.visible),1)
 def test_prod(self):
  with self.assertRaisesRegex(GraphError,'STALE'):self.g.resolve('BFS',Snapshot(self.g.hash,1,self.s.visible,False),1)
 def test_invalid_snap(self):
  with self.assertRaisesRegex(GraphError,'STALE'):self.g.resolve('BFS',Snapshot(self.g.hash,1,frozenset({'fake'})),1)
if __name__=='__main__':unittest.main(verbosity=2)
