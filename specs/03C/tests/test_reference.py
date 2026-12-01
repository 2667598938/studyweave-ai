import sys, unittest, json, math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'reference'))
from index_reference import *
from run_demo import make_doc,synthetic

class ChunkTests(unittest.TestCase):
    def chunk(self,items,**kw):
        return chunk_doc(make_doc(items),scope='s',owner=None,revision='r',epoch=1,**kw)
    def test_source_not_ready(self):
        with self.assertRaisesRegex(ValueError,'NOT_READY'):self.chunk([('text',{'text':'hi'})],sandbox=False)
    def test_code(self):
        t='def f():\n    return -1\n';c,_=self.chunk([('code',{'text':t})]);self.assertEqual(c[0].text,t)
    def test_formula(self):
        t=r'\sqrt{x^2}=|x|';c,_=self.chunk([('formula',{'text':t})]);self.assertEqual(c[0].text,t)
    def test_atomic_oversize(self):
        c,i=self.chunk([('code',{'text':'x'*100})],cap=20);self.assertFalse(c);self.assertEqual(i[0]['reason'],'ATOMIC_OR_CONTEXT_OVER_BUDGET')
    def test_inline_math(self):
        c,i=self.chunk([('text',{'text':'条件：'+r'$x<0$'+'。'+'x'*40})],cap=20);self.assertFalse(c);self.assertTrue(i)
    def test_split_reassembly(self):
        t='第一句足够长。第二句也足够长。第三句仍需保留。';c,i=self.chunk([('text',{'text':t})],cap=16);self.assertEqual(''.join(x.text for x in c),t);self.assertFalse(i)
    def test_no_boundary(self):
        c,i=self.chunk([('text',{'text':'A'*100})],cap=20);self.assertFalse(c);self.assertEqual(i[0]['reason'],'NO_SAFE_BOUNDARY')
    def test_heading_evidence(self):
        c,i=self.chunk([('heading',{'text':'树'}),('text',{'text':'左子树'})]);self.assertEqual(c[0].context,'树');self.assertEqual([s['ordinal'] for s in c[0].spans],[0,1]);self.assertFalse(i)
    def test_orphan_heading(self):
        c,i=self.chunk([('heading',{'text':'树'})]);self.assertFalse(c);self.assertEqual(i[0]['reason'],'NO_INDEXABLE_CHILD')
    def test_image(self):
        c,i=self.chunk([('image',{'status':'NEEDS_OCR'})]);self.assertFalse(c);self.assertTrue(i)
    def test_table(self):
        p={'rows':1,'cols':2,'cells':[{'row':0,'col':0,'rowspan':1,'colspan':1,'text':'表头'},{'row':0,'col':1,'rowspan':1,'colspan':1,'text':'-2'}]};c,i=self.chunk([('table',p)]);self.assertIn('表头',c[0].text);self.assertIn('-2',c[0].text);self.assertIsNone(c[0].spans[-1]['begin_cp'])
    def test_grid_gap(self):
        with self.assertRaisesRegex(ValueError,'GAP'):table_text({'rows':1,'cols':1,'cells':[]})
    def test_grid_overlap(self):
        c={'row':0,'col':0,'rowspan':1,'colspan':1,'text':'x'}
        with self.assertRaisesRegex(ValueError,'OVERLAP'):table_text({'rows':1,'cols':1,'cells':[c,c]})
    def test_tamper(self):
        d=make_doc([('text',{'text':'x'})]);d['blocks'][0]['payload']['text']='y'
        with self.assertRaisesRegex(ValueError,'BLOCK_HASH'):chunk_doc(d,scope='s',owner=None,revision='r',epoch=1)
    def test_deterministic(self):
        p=[('text',{'text':'相同内容'})];self.assertEqual(self.chunk(p),self.chunk(p))
    def test_scope_identity(self):
        d=make_doc([('text',{'text':'相同内容'})]);a,_=chunk_doc(d,scope='a',owner=None,revision='r',epoch=1);b,_=chunk_doc(d,scope='b',owner=None,revision='r',epoch=1);self.assertNotEqual(a[0].id,b[0].id)
    def test_group(self):
        cs,_=chunk_doc(synthetic()['math'],scope='s',owner=None,revision='r',epoch=1);g=combine_group(cs,[1,2,3]);self.assertIn('条件',g.text);self.assertIn(r'\sqrt',g.text);self.assertIn('-x',g.text)
    def test_group_order(self):
        cs,_=chunk_doc(synthetic()['math'],scope='s',owner=None,revision='r',epoch=1)
        with self.assertRaisesRegex(ValueError,'GROUP_ORDER'):combine_group(cs[::-1],[1,2,3])
    def test_group_cap(self):
        cs,_=chunk_doc(synthetic()['math'],scope='s',owner=None,revision='r',epoch=1)
        with self.assertRaisesRegex(ValueError,'GROUP_OVER_BUDGET'):combine_group(cs,[1,2,3],20)
    def test_group_partial_rejected(self):
        c,_=self.chunk([("text",{"text":"第一句足够长。第二句也足够长。第三句仍需保留。"})],cap=16)
        with self.assertRaisesRegex(ValueError,"PARTIAL_GROUP"):combine_group([c[0]],[0])
    def test_codepoint_span(self):
        t='🙂公式。';c,_=self.chunk([('text',{'text':t})]);self.assertEqual(c[0].spans[-1]['end_cp'],len(t))
    def test_actual_fixtures(self):
        data=json.loads((ROOT/'fixtures/03B_parsed_results.json').read_text());self.assertEqual(len(data),6)
        for key,doc in data.items():
            cs,i=chunk_doc(doc,scope=key,owner=None,revision='r',epoch=1);covered={s['ordinal'] for c in cs for s in c.spans}|{r['ordinal'] for r in i};self.assertEqual(covered,set(range(len(doc['blocks']))));self.assertTrue(all(c.sandbox for c in cs))

class IndexTests(unittest.TestCase):
    def setUp(self):
        self.e=Encoder();self.idx=ExactIndex(self.e,'g',None);self.auth={'a':('r',1,'READY'),'b':('r',1,'READY')}
        for scope,t in [('a','二叉树 中序遍历'),('b','传递函数')]:
            c,_=chunk_doc(make_doc([('text',{'text':t})]),scope=scope,owner=None,revision='r',epoch=1);self.idx.add(c[0],self.e.encode(c[0].index_text),self.e.fingerprint)
    def q(self,**kw):
        args=dict(principal='u',allowed_scopes={'a','b'},authority=self.auth,active_generation='g');args.update(kw);return self.idx.query('中序遍历',**args)
    def test_rank(self):self.assertEqual(self.q()[0][0].scope,'a')
    def test_acl(self):self.assertEqual([c.scope for c,s in self.q(allowed_scopes={'b'})],['b'])
    def test_epoch(self):self.auth['a']=('r',2,'READY');self.assertEqual([c.scope for c,s in self.q()],['b'])
    def test_revoke(self):self.auth['a']=('r',1,'BLOCKED');self.assertEqual([c.scope for c,s in self.q()],['b'])
    def test_stale_generation(self):
        with self.assertRaises(PermissionError):self.q(active_generation='old')
    def test_missing_authority(self):
        with self.assertRaises(PermissionError):self.q(authority=None)
    def test_final_recheck(self):
        h=self.q();self.auth['a']=('r',2,'BLOCKED');self.assertEqual([c.scope for c,s in revalidate(h,self.auth,{'a','b'},'u','g','g')],['b'])
    def test_dim(self):
        with self.assertRaises(ValueError):validate_vector([1.],self.e)
    def test_nan(self):
        with self.assertRaises(ValueError):validate_vector([math.nan]*256,self.e)
    def test_zero(self):
        with self.assertRaises(ValueError):validate_vector([0.]*256,self.e)
    def test_fingerprint(self):
        c,v=next(iter(self.idx.points.values()))
        with self.assertRaises(ValueError):self.idx.add(c,v,Encoder(revision='other').fingerprint)
    def test_idempotent(self):
        c,v=next(iter(self.idx.points.values()));self.idx.add(c,v,self.e.fingerprint);self.assertEqual(len(self.idx.points),2)
    def test_private(self):
        c,_=chunk_doc(make_doc([('text',{'text':'私有资料'})]),scope='p',owner='alice',revision='r',epoch=1);i=ExactIndex(self.e,'g','alice');i.add(c[0],self.e.encode(c[0].text),self.e.fingerprint)
        with self.assertRaises(PermissionError):i.query('资料',principal='bob',allowed_scopes={'p'},authority={'p':('r',1,'READY')},active_generation='g')
        with self.assertRaises(ValueError):self.idx.add(c[0],self.e.encode(c[0].text),self.e.fingerprint)
    def test_bad_k(self):
        with self.assertRaises(ValueError):self.q(k=0)
    def test_reference_not_production(self):
        with self.assertRaisesRegex(ValueError,'REFERENCE_SANDBOX_ONLY'):ExactIndex(self.e,'g',None,False)
    def test_empty_query(self):
        with self.assertRaises(ValueError):self.idx.query('!!!',principal='u',allowed_scopes={'a'},authority=self.auth,active_generation='g')
if __name__=='__main__':unittest.main()
