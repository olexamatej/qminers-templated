"""Opening-quality labels must be causal, role-specific and capacity-safe."""
from pathlib import Path
import unittest
import numpy as np
from simulator.main import load_strategy_from_file
from simulator.models import OrderStatus, PrivateOrderEvent
from simulator.strategy import StrategyContext

PATH=Path(__file__).parents[1]/'experiments/r3-20261108-020000z-opening-ioc-quality/strategy.py'

class OpeningQualityTests(unittest.TestCase):
    def strategy(self,mode='learn',inv=0):
        s=load_strategy_from_file(PATH,parameters={'OPEN_MODE':mode})
        s.inv=inv;s.b1=9999;s.a1=10000;s.t_max=200;s.t_slip=0;s.regime=1
        s.open_prediction=1.;s.vol=0
        self.sent=[];self.canceled=[]
        def submit(order):
            self.sent.append(order);return 'new'+str(len(self.sent))
        s._attach_context(StrategyContext(submit,self.canceled.append,lambda *args:None,lambda:2_000_000))
        return s

    def fill(self,s,qty,remaining,status=OrderStatus.PARTIALLY_FILLED):
        s.on_private_order_update(PrivateOrderEvent(timestamp_us=2_005_000,order_id='new1',status=status,
            filled_quantity=qty,remaining_quantity=remaining,fill_price=10000))

    def test_submission_features_and_mixed_match_roles(self):
        s=self.strategy('observe',-100);s._take(1,10000,2_000_000)
        s.open_prediction=4
        self.fill(s,60,140)
        self.assertEqual(s.open_queue,[])
        self.fill(s,70,70)
        self.assertEqual(s.open_queue[0][3],30)
        self.assertEqual(s.open_queue[0][4][0][1:3],(1.,-1.))
        self.fill(s,70,0,OrderStatus.FILLED)
        self.assertEqual(sum(x[3] for x in s.open_queue),100)
        self.assertEqual(s.open_features,{})

    def test_short_symmetry(self):
        s=self.strategy('observe',100);s._take(-1,9999,2_000_000)
        self.fill(s,200,0,OrderStatus.FILLED)
        self.assertEqual(s.open_queue[0][1],-1)
        self.assertEqual(s.open_queue[0][3],100)
        self.assertEqual(s.inv,-100)

    def test_strict_endpoint_and_missing_mid(self):
        s=self.strategy();meta=((1.,1.,0.,0.,0.),.25,.5,True,10)
        s.open_queue=[(1_000_000,1,100,25,meta)];s.open_mid=100.5
        s._open_mature(1_000_000);self.assertEqual(s.open_n,0)
        s._open_mature(1_000_001);self.assertEqual(s.open_n,1)
        self.assertEqual(s.open_raw_value,12.5)
        self.assertEqual(s.open_model_sse,.0625)
        self.assertEqual(s.open_prior_sse,0)
        s.open_queue.append((2_000_000,1,100,1,meta));s.open_mid=None
        s._open_mature(2_000_001)
        self.assertEqual((s.open_n,s.open_missing),(1,1))

    def test_warmup_and_no_queue_disruption_for_blocked_opening(self):
        s=self.strategy();s.open_n=63;s.open_beta[:]=[-1,0,0,0,0]
        s._take(1,10000,2_000_000);self.assertEqual(self.sent[0].quantity,100)
        s=self.strategy();s.open_n=64;s.open_beta[:]=[-1,0,0,0,0]
        s.orders['old']=[1,9999,100,1,0]
        s._take(1,10000,2_000_000)
        self.assertEqual((self.sent,self.canceled),([],[]))

    def test_pending_cancel_capacity_and_closing_quantity(self):
        for mode in ('learn','close'):
            s=self.strategy(mode,-100);s.open_n=64;s.open_beta[:]=[-1,0,0,0,0]
            s.orders['old']=[1,9999,200,2,0]
            s._take(1,10000,2_000_000);self.assertEqual(self.sent,[])
            s.on_private_order_update(PrivateOrderEvent(timestamp_us=2_005_000,order_id='old',status=OrderStatus.CANCELED))
            s._take(1,10000,2_006_000);self.assertEqual(self.sent[0].quantity,100)

    def test_observe_and_positive_prediction_preserve_full_flip(self):
        for mode in ('observe','learn'):
            s=self.strategy(mode,-100);s.open_n=64
            s._take(1,10000,2_000_000)
            self.assertEqual(self.sent[0].quantity,200)

    def test_ridge_update_and_eof_censoring(self):
        s=self.strategy();meta=((1.,0.,0.,0.,0.),0.,-.5,False,10)
        s.open_mid=101
        s.open_queue=[(100,1,100,1,meta) for _ in range(16)]+[(200,1,100,1,meta)]
        s._open_mature(101)
        self.assertEqual(s.open_n,16)
        np.testing.assert_allclose(s.open_beta,[0,1,0,0,0])
        self.assertEqual(s.stats()['opening_quality']['unmatured_matches'],1)
        self.assertEqual(s.open_last_endpoint,100)

    def test_invalid_mode_rejected(self):
        with self.assertRaises(ValueError):self.strategy('unknown')

if __name__=='__main__':unittest.main()
