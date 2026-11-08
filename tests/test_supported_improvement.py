"""Quote targets must retain support, symmetry and parent withdrawal behavior."""
import importlib.util
from pathlib import Path
from types import SimpleNamespace
import unittest
from simulator.main import load_strategy_from_file

PATH=Path(__file__).parents[1]/'experiments/r3-20261108-013500z-supported-improvement/strategy.py'

class ImprovementTests(unittest.TestCase):
    def targets(self,pred,threshold,spread=4,max_improve=1):
        s=load_strategy_from_file(PATH,parameters={'IMPROVE_THRESHOLD':threshold,'MAX_IMPROVE':max_improve})
        s.FV_MODE=s.CAL_MODE=s.VG_TH=s.VG_JUMP=s.TAKE_TH=0
        s.USE_QMM_FAIR=False
        s._features=lambda *args:(pred,0)
        rows={}
        s._side=lambda sign,target,*args: rows.update({sign:target})
        bid,ask=9998,9998+spread
        order=lambda price:SimpleNamespace(owner='market',price=price,quantity=100)
        snapshot=SimpleNamespace(timestamp_us=2000000,bids=[order(bid)],asks=[order(ask)])
        s.on_order_book_change(snapshot,[])
        return rows,bid,ask

    def test_weak_forecast_joins_market_both_sides(self):
        rows,bid,ask=self.targets(0,.6)
        self.assertEqual(rows,{1:bid,-1:ask})
        old,_,_=self.targets(0,0)
        self.assertEqual(old,{1:bid+1,-1:ask-1})

    def test_strong_support_retains_improvement_and_withdrawal(self):
        for pred,sign in ((.7,1),(-.7,-1)):
            rows,bid,ask=self.targets(pred,.6)
            self.assertEqual(rows[sign],bid+1 if sign>0 else ask-1)
            self.assertEqual(rows[-sign],0)

    def test_spread_one_unchanged(self):
        for pred in (-1,0,1):
            self.assertEqual(self.targets(pred,.6,1)[0],self.targets(pred,0,1)[0])

    def test_zero_target_never_resurrected(self):
        for pred,sign in ((2,-1),(-2,1)):
            self.assertEqual(self.targets(pred,.6)[0][sign],0)

    def test_unconditional_control_joins_even_with_support(self):
        self.assertEqual(self.targets(.7,0,max_improve=0)[0][1],9998)

if __name__=='__main__':unittest.main()
