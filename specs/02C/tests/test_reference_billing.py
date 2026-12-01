import unittest
from fractions import Fraction
from decimal import Decimal
from reference_billing import *
class Tests(unittest.TestCase):
 def test_example(self):self.assertEqual(yc({'INPUT_UNCACHED':3000,'OUTPUT_VISIBLE':1500},{'INPUT_UNCACHED':2000000,'OUTPUT_VISIBLE':4000000}),12000)
 def test_round_once(self):self.assertEqual(yc({'INPUT_UNCACHED':1,'OUTPUT_VISIBLE':1},{'INPUT_UNCACHED':400000,'OUTPUT_VISIBLE':400000}),1)
 def test_zero(self):self.assertEqual(yc({'INPUT_UNCACHED':0},{'INPUT_UNCACHED':123}),0)
 def test_missing(self):
  with self.assertRaises(ValueError):yc({}, {'INPUT_UNCACHED':1})
 def test_negative(self):
  with self.assertRaises(ValueError):yc({'INPUT_UNCACHED':-1},{'INPUT_UNCACHED':1})
 def test_bool(self):
  with self.assertRaises(ValueError):yc({'INPUT_UNCACHED':True},{'INPUT_UNCACHED':1})
 def test_bad_dimension(self):
  with self.assertRaises(ValueError):yc({'OTHER':1},{'OTHER':1})
 def test_overflow(self):
  with self.assertRaises(ValueError):yc({'INPUT_UNCACHED':10**12},{'INPUT_UNCACHED':10**12})
 def test_cost(self):self.assertEqual(minor({'INPUT_UNCACHED':3000},{'INPUT_UNCACHED':('200',1000000)}),Decimal('0.6'))
 def test_cost_round(self):self.assertEqual(minor({'INPUT_UNCACHED':1},{'INPUT_UNCACHED':('0.00000001',3)}),Decimal('0.00000001'))
 def test_zero_block(self):
  with self.assertRaises(ValueError):minor({'INPUT_UNCACHED':1},{'INPUT_UNCACHED':('1',0)})
 def test_decimal_float(self):
  with self.assertRaises(ValueError):minor({'INPUT_UNCACHED':1},{'INPUT_UNCACHED':(0.1,1)})
 def test_normalize(self):self.assertEqual(normalize_inclusive(input_total=100,cache_read=20,cache_write=10,output_total=50,reasoning=15),dict(INPUT_UNCACHED=70,INPUT_CACHE_READ=20,INPUT_CACHE_WRITE=10,OUTPUT_VISIBLE=35,OUTPUT_REASONING=15))
 def test_overlap(self):
  with self.assertRaises(ValueError):normalize_inclusive(input_total=100,cache_read=80,cache_write=30,output_total=10,reasoning=0)
 def test_reasoning(self):
  with self.assertRaises(ValueError):normalize_inclusive(input_total=100,cache_read=0,cache_write=0,output_total=10,reasoning=11)
 def test_expiry_order(self):
  a,b=Grant('a',None,500,500),Grant('b',10,300,300);x=allocate([a,b],450,0);self.assertEqual([(g.id,n) for g,n in x],[('b',300),('a',150)]);self.assertTrue(a.valid() and b.valid())
 def test_expired(self):
  a=Grant('a',10,100,100)
  with self.assertRaises(ValueError):allocate([a],1,10)
 def test_atomic_pure_insufficient(self):
  a=Grant('a',10,100,100)
  with self.assertRaises(ValueError):allocate([a],101,0)
  self.assertEqual(a.available,100)
 def test_settle(self):
  a=Grant('a',None,12000,12000);x=allocate([a],12000,0);r=settle(x,9000,1,state='SETTLED',verified=True);self.assertEqual(r,dict(charged=9000,waived=0,released_available=3000,released_expired=0));self.assertTrue(a.valid())
 def test_expired_release(self):
  a=Grant('a',10,100,100);x=allocate([a],80,0);expire([a],10);r=settle(x,30,10,state='SETTLED',verified=True);self.assertEqual(r['released_expired'],50);self.assertEqual(a.expired,70);self.assertTrue(a.valid())
 def test_overage(self):
  a=Grant('a',None,100,100);r=settle(allocate([a],100,0),150,1,state='SETTLED',verified=True);self.assertEqual(r['waived'],50);self.assertEqual(a.consumed,100)
 def test_unknown(self):
  a=Grant('a',None,100,100);r=settle(allocate([a],100,0),0,1,state='UNKNOWN');self.assertIsNone(r);self.assertEqual(a.reserved,100)
 def test_no_send(self):
  a=Grant('a',None,100,100);x=allocate([a],100,0)
  with self.assertRaises(ValueError):settle(x,0,1,state='RELEASED')
  self.assertEqual(settle(x,0,1,state='RELEASED',no_send=True)['released_available'],100)
 def test_unverified(self):
  a=Grant('a',None,100,100);x=allocate([a],100,0)
  with self.assertRaises(ValueError):settle(x,50,1,state='SETTLED')
 def test_cost_overage(self):self.assertEqual(cost_finish(100,40,30,0,40,60),dict(reserved=0,settled=70,overage=20,frozen=True))
 def test_cost_normal(self):self.assertEqual(cost_finish(100,40,30,0,40,20),dict(reserved=0,settled=50,overage=0,frozen=False))
 def test_economics(self):self.assertEqual(economics([(Fraction(1,100),1000000)],100,10,10,20,5000)['max_yc'],6000)
 def test_zero_cost_yc(self):self.assertEqual(economics([(Fraction(1,100),0)],100,10,10,20,5000)['state'],'UNBOUNDED')
 def test_negative_contribution(self):self.assertLess(economics([(Fraction(1,100),1000000)],100,10,10,20,10000)['contribution'],0)
if __name__=='__main__':unittest.main()
