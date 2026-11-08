import unittest
from pathlib import Path
from simulator.main import load_strategy_from_file
ROOT=Path(__file__).resolve().parents[1]
INV=ROOT/'experiments/r3-20261108-025000z-c003-inventory-reservation'
CB=ROOT/'experiments/r3-20261108-025100z-c003-circuit-breaker'
class GuardTests(unittest.TestCase):
 def load(self,path):
  s=load_strategy_from_file(path);self.sent=[];self.cancels=[]
  s.send_order=lambda order: self.sent.append(order) or str(len(self.sent))
  s.cancel_order=self.cancels.append
  return s
 def test_strict_flags(self):
  s=self.load(INV/'strict.py');self.assertEqual((s.OVERSUB,s.TAKE_OVERSUB,s.TAKE_CANCEL),(False,False,True))
 def test_pending_cancel_counts_both_sides(self):
  for sign in (1,-1):
   s=self.load(INV/'strict.py');s.inv=sign*60;s.t_max=200;s.orders={'old':[sign,100,30,2,0]};s._take(sign,100,1000000)
   self.assertEqual(self.sent[0].quantity,10)
 def test_passive_pending_reservation(self):
  s=self.load(INV/'strict.py');s.inv=70;s.lim=(100,100);s.orders={'old':[1,99,30,2,0]}
  s._side(1,100,100,100,100);self.assertEqual(self.sent,[])
 def test_ioc_pending_prevents_duplicate(self):
  s=self.load(INV/'strict.py');s.orders={'old':[1,100,10,0,8]};s._take(1,100,1000000);self.assertEqual(self.sent,[])
 def test_circuit_reduces_without_flip(self):
  for sign in (1,-1):
   s=self.load(CB/'strategy.py');s.inv=-sign*70;s.circuit_until=2000000;s.orders={'old':[sign,100,20,2,0]};s._take(sign,100,1000000)
   self.assertEqual(self.sent[0].quantity,50)
 def test_circuit_blocks_opening_and_passive(self):
  s=self.load(CB/'strategy.py');s.circuit_until=2000000;s.now_us=lambda:1000000;s._take(1,100,1000000);s._side(1,100,100,100,100);self.assertEqual(self.sent,[])
 def test_circuit_expiration(self):
  s=self.load(CB/'strategy.py');s.circuit_until=1000000;s._take(1,100,1000000);self.assertTrue(self.sent)
if __name__=='__main__':unittest.main()
