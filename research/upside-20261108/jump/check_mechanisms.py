import importlib.util
from pathlib import Path
import unittest
P=Path('/tmp/r4-upside-jump-20261108')
def create(name):
 sp=importlib.util.spec_from_file_location(name,P/(name+'.py')); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); s=m.Round4Synthesis(); s.sent=[]
 s._cancel_all=lambda:None
 s._ride_ioc=lambda sign,price,qty:s.sent.append((sign,price,qty))
 return s
class Mechanisms(unittest.TestCase):
 def clamp(self,name,d=1,bq=500,aq=100):
  s=create(name); s.bq1=bq;s.aq1=aq
  s.ride_hist=[(50000,95,100)] if d>0 else [(50000,100,105)]
  return s,s._ride(100000,99,100) if d>0 else s._ride(100000,100,101)
 def test_supportive_depth_does_not_block_long(self):
  self.assertFalse(self.clamp('baseline')[1]); s,r=self.clamp('directional_depth');self.assertTrue(r);self.assertEqual(s.sent,[(1,104,1000)])
 def test_supportive_depth_does_not_block_short(self):
  s,r=self.clamp('directional_depth',-1,100,500);self.assertTrue(r);self.assertEqual(s.sent,[(-1,96,1000)])
 def test_stale_depth_still_blocks(self):
  self.assertFalse(self.clamp('directional_depth',1,100,400)[1])
 def active(self):
  s=create('bounded_refill');s.ride=1;s.ride_t=100000;s.ride_ref=100;s.ride_entry_price=104;s.ride_retry_t=100000;s.inv=300;return s
 def test_refill_uses_original_price_and_remaining_capacity(self):
  s=self.active();self.assertTrue(s._ride(107000,102,103));self.assertEqual(s.sent,[(1,104,700)])
 def test_pending_rider_blocks_refill(self):
  s=self.active();s.orders={'u1':[1,104,700,0,12]};self.assertTrue(s._ride(107000,102,103));self.assertEqual(s.sent,[])
 def test_cooldown_blocks_refill(self):
  s=self.active();self.assertTrue(s._ride(105999,102,103));self.assertEqual(s.sent,[])
 def test_timeout_exits_not_refills(self):
  s=self.active();self.assertTrue(s._ride(120000,102,103));self.assertEqual(s.sent,[(-1,98,200)])
 def test_confirmed_jump_exits_not_refills(self):
  s=self.active();self.assertTrue(s._ride(107000,106,107));self.assertEqual(s.sent,[(-1,102,200)])
if __name__=='__main__':unittest.main()
