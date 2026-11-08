"""Closing quote budgets retain useful fills without intentionally flipping inventory."""
from pathlib import Path
from types import SimpleNamespace
import unittest
from simulator.main import load_strategy_from_file
from simulator.models import OrderStatus, PrivateOrderEvent
from simulator.strategy import StrategyContext

PATH=Path(__file__).parents[1]/'experiments/r3-20261108-014000z-reducing-improvement/strategy.py'

class ReducingTests(unittest.TestCase):
    def strategy(self,inv=-100,pred=0):
        s=load_strategy_from_file(PATH,parameters={'CLOSE_ONLY_IMPROVE':True})
        s.inv=inv;s.pred=pred;s.FV_MODE=0;s.lim=(100,100)
        self.sent=[];self.canceled=[]
        def submit(order):
            self.sent.append(order);return 'new'+str(len(self.sent))
        s._attach_context(StrategyContext(submit,self.canceled.append,lambda *args:None,lambda:1000000))
        return s

    def test_closing_size_long_short_symmetry(self):
        for sign,inv,target,touch in ((1,-100,10001,10000),(-1,100,10002,10003)):
            s=self.strategy(inv)
            s._side(sign,target,touch,target,target)
            self.assertEqual(self.sent[0].quantity,100)

    def test_pending_cancel_reserves_closing_budget(self):
        s=self.strategy();s.orders['old']=[1,10001,20,2,1]
        s._side(1,10001,10000,10001,10001)
        self.assertEqual(self.sent[0].quantity,80)

    def test_oversized_live_quote_canceled_before_replacement(self):
        s=self.strategy();s.orders['old']=[1,10001,200,1,1]
        s._side(1,10001,10000,10001,10001)
        self.assertEqual(self.canceled,['old']);self.assertEqual(self.sent,[])
        s.on_private_order_update(PrivateOrderEvent(timestamp_us=1005000,order_id='old',status=OrderStatus.CANCELED))
        s._side(1,10001,10000,10001,10001)
        self.assertEqual(self.sent[0].quantity,100)

    def test_valid_partial_closing_order_keeps_queue(self):
        s=self.strategy(-60);s.orders['old']=[1,10001,60,1,1]
        s._side(1,10001,10000,10001,10001)
        self.assertEqual(self.canceled,[]);self.assertEqual(self.sent,[])

    def test_strong_improved_order_retains_parent_flip_capacity(self):
        s=self.strategy(pred=.7)
        s._side(1,10001,10000,10001,10001)
        self.assertEqual(self.sent[0].quantity,200)

    def test_weak_opening_quotes_join_market_touch(self):
        s=self.strategy(0);s.CAL_MODE=s.VG_TH=s.VG_JUMP=s.TAKE_TH=0;s.USE_QMM_FAIR=False
        s._features=lambda *args:(0,0)
        rows={};s._side=lambda sign,target,*args:rows.update({sign:target})
        order=lambda price:SimpleNamespace(owner='market',price=price,quantity=100)
        s.on_order_book_change(SimpleNamespace(timestamp_us=2000000,bids=[order(9998)],asks=[order(10002)]),[])
        self.assertEqual(rows,{1:9998,-1:10002})

if __name__=='__main__':unittest.main()
