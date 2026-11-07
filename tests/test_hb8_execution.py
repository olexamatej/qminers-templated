"""Lifecycle regressions for execution research (no economic fit assertions)."""
import unittest
from simulator.main import load_strategy_from_file
from simulator.models import PrivateOrderEvent, OrderStatus
from simulator.strategy import StrategyContext

PATH='experiments/r2-20261107-200000z-hb8-execution/strategy.py'

class ExecutionSafety(unittest.TestCase):
    def strategy(self, **params):
        strategy=load_strategy_from_file(PATH,parameters=params)
        self.sent=[];self.cancels=[];self.time=1000000
        def send(request):
            self.sent.append(request)
            return 'new'+str(len(self.sent))
        strategy._attach_context(StrategyContext(send,self.cancels.append,lambda *a:None,lambda:self.time))
        strategy.b1=100;strategy.a1=101;strategy.pred=1.1;strategy.market_depth=(200,200)
        return strategy

    def test_cancel_does_not_free_capacity_and_partial_fill_preserves_reservation(self):
        s=self.strategy(safe_reserve=True)
        s.orders['old']=[1,100,100,1,0]
        s._take(1,101,self.time)
        self.assertEqual(self.cancels,['old']);self.assertEqual(self.sent,[])
        s.on_private_order_update(PrivateOrderEvent(order_id='old',timestamp_us=self.time+2000,
            status=OrderStatus.PARTIALLY_FILLED,filled_quantity=40,remaining_quantity=60,fill_price=100))
        s._take(1,101,self.time+3000)
        self.assertEqual(self.sent,[])
        s.on_private_order_update(PrivateOrderEvent(order_id='old',timestamp_us=self.time+5000,status=OrderStatus.CANCELED))
        s._take(1,101,self.time+6000)
        self.assertEqual(self.sent[0].quantity,60)

    def test_pending_take_reserves_capacity(self):
        s=self.strategy(safe_reserve=True)
        s._take(1,101,self.time);s._take(1,101,self.time+1)
        self.assertEqual(len(self.sent),1)
        s._side(1,100,100,100,100)
        self.assertEqual(len(self.sent),1)

    def test_front_quote_skips_only_marginal_takes(self):
        s=self.strategy(safe_reserve=True,queue_ahead=0)
        s.orders['old']=[1,100,100,1,0];s.ahead['old']=0
        s._take(1,101,self.time)
        self.assertEqual(self.cancels,[]);self.assertEqual(s.queue_skips,1)
        s.pred=2;s._take(1,101,self.time)
        self.assertEqual(self.cancels,['old'])

    def test_pending_cancel_blocks_passive_replenishment(self):
        s=self.strategy(safe_reserve=True)
        s.orders['old']=[1,100,100,2,0]
        s._side(1,100,100,100,100)
        self.assertEqual(self.sent,[])

    def test_edge_and_liquidity_caps(self):
        s=self.strategy(safe_reserve=True,take_size='edge');s.inv=-100
        s._take(1,101,self.time)
        self.assertEqual(self.sent[0].quantity,50)
        s=self.strategy(safe_reserve=True,take_size='liquidity');s.inv=-100;s.market_depth=(200,73)
        s._take(1,101,self.time)
        self.assertEqual(self.sent[0].quantity,73)

if __name__=='__main__':unittest.main()
