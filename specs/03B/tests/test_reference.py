import sys, unittest, tempfile, copy
from pathlib import Path
p=Path(__file__).resolve().parents[1];sys.path.insert(0,str(p/'reference'))
from parser import parse,grid,validate_grid,candidate,can_handoff
class TestReference(unittest.TestCase):
 def f(self,n): return parse(p/'fixtures'/n)
 def test_pdf(self): self.assertIn('Binary tree',self.f('native.pdf')['blocks'][0]['payload']['text'])
 def test_pdf_locator(self): self.assertEqual(self.f('native.pdf')['blocks'][0]['locator']['page'],0)
 def test_pdf_layout_warning(self): self.assertIn('PDF_LAYOUT_NOT_VERIFIED',self.f('native.pdf')['warnings'])
 def test_scan(self): self.assertEqual(self.f('scanned.pdf')['blocks'][0]['payload']['status'],'NEEDS_OCR')
 def test_image(self): self.assertEqual(self.f('scan.png')['blocks'][0]['locator']['width'],640)
 def test_docx_order(self): self.assertEqual([b['kind'] for b in self.f('lesson.docx')['blocks']],['text','heading','text','table','text'])
 def test_docx_no_page(self): self.assertNotIn('page',self.f('lesson.docx')['blocks'][0]['locator'])
 def test_docx_table(self): self.assertEqual(self.f('lesson.docx')['blocks'][3]['payload']['cells'][3]['text'],'LNR')
 def test_md_code(self): self.assertIn('    return node',self.f('lesson.md')['blocks'][-1]['payload']['text'])
 def test_md_span(self): self.assertEqual(self.f('lesson.md')['blocks'][-1]['locator']['start_line'],4)
 def test_md_formula(self): self.assertIn('$|x|$',self.f('lesson.md')['blocks'][1]['payload']['text'])
 def test_html_script(self): self.assertNotIn('secret()',str(self.f('lesson.html')))
 def test_html_img(self): self.assertEqual(self.f('lesson.html')['blocks'][-1]['payload']['status'],'UNFETCHED_IMAGE')
 def test_html_table(self): self.assertEqual(self.f('lesson.html')['blocks'][2]['payload']['cols'],2)
 def test_grid(self): self.assertTrue(validate_grid(grid([['a','b'],['c','d']])))
 def test_grid_overlap(self):
  g=grid([['a','b']]);g['cells'].append(g['cells'][0]);self.assertRaises(ValueError,validate_grid,g)
 def test_grid_gap(self):
  g=grid([['a','b']]);g['cells'].pop();self.assertRaises(ValueError,validate_grid,g)
 def test_grid_bounds(self):
  g=grid([['a']]);g['cells'][0]['rowspan']=2;self.assertRaises(ValueError,validate_grid,g)
 def test_grid_merge(self): self.assertTrue(validate_grid({'rows':1,'cols':2,'cells':[{'row':0,'col':0,'rowspan':1,'colspan':2,'text':'a'}]}))
 def test_candidate(self):
  b=self.f('lesson.md')['blocks'][0];self.assertEqual(candidate(b,0,2)['evidence'],'数学')
 def test_span(self): self.assertRaises(ValueError,candidate,self.f('lesson.md')['blocks'][0],0,100)
 def test_stable_hash(self): self.assertEqual(self.f('lesson.md'),self.f('lesson.md'))
 def test_fake_pdf(self):
  with tempfile.TemporaryDirectory() as d:
   f=Path(d)/'x.pdf';f.write_text('bad');self.assertRaises(ValueError,parse,f)
 def test_handoff(self): self.assertTrue(can_handoff(2,2,0,1,1,True))
 def test_missing(self): self.assertFalse(can_handoff(2,1,0,1,1,True))
 def test_stale(self): self.assertFalse(can_handoff(2,2,0,1,2,True))
 def test_critical(self): self.assertFalse(can_handoff(2,2,1,1,1,True))
 def test_unreviewed(self): self.assertFalse(can_handoff(2,2,0,1,1,False))
if __name__=='__main__': unittest.main(verbosity=2)
