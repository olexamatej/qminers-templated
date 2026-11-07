"""Synthetic actual-consumer isolation; controlled forecasts, no PnL claim."""
import ast
import importlib.util
import json
from pathlib import Path
import unittest
from simulator.models import BookOrderView, OrderBookSnapshot, Side, OrderType, PrivateOrderEvent, OrderStatus
from simulator.strategy import StrategyContext
P=Path(__file__).resolve().parent

def load(name):
    spec=importlib.util.spec_from_file_location(name.replace('-','_'),P/(name+'.py'))
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    return m.InsertFairMM

def consume(name='baseline',ifj=0.0,hb=1.0,gated=True,spread=1,age=0,inventory=0):
    s=load(name)(); sent=[]; canceled=[]
    s._attach_context(StrategyContext(lambda o:(sent.append(o) or 'u'+str(len(sent))),canceled.append,lambda *_:None,lambda:1_000_000))
    s.inv=inventory
    def features(*_):
        x=[0.0]*15;x[0]=(ifj-s.INTERCEPT)/s.COEF[0];return x
    s._features=features
    def vol(*_): s.gated=gated
    s._vol=vol
    def forecast(*_): s.hb_last_chg=1_000_000-age;return hb
    s._hb=forecast
    book=OrderBookSnapshot(1_000_000,[BookOrderView('1',Side.BUY,100,100,'market')],[BookOrderView('2',Side.SELL,100+spread,100,'market')])
    s.on_order_book_change(book,[])
    return s,[o for o in sent if o.order_type==OrderType.IOC],canceled

class HBControls(unittest.TestCase):
    def test_only_declared_literals_change(self):
        for name,changes in json.loads((P/'predeclared.json').read_text()).items():
            dumps=[]
            for source in (name,'baseline'):
                tree=ast.parse((P/(source+'.py')).read_text())
                for n in ast.walk(tree):
                    if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id in changes:n.value=ast.Constant(None)
                dumps.append(ast.dump(tree))
            self.assertEqual(*dumps)
    def test_hb_off_removes_only_fallback(self):
        self.assertEqual(len(consume()[1]),1)
        self.assertEqual(consume('hb-off')[1],[])
        self.assertEqual(len(consume('hb-off',ifj=1.0)[1]),1)
    def test_ifj_has_priority_over_opposite_hb(self):
        for sign in (-1,1):
            s,orders,_=consume(ifj=sign*1.0,hb=-sign*2.0)
            self.assertEqual(len(orders),1)
            self.assertEqual(orders[0].side,Side.BUY if sign>0 else Side.SELL)
            self.assertEqual(s.n_hb,0)
    def test_gated_spread_one_freshness_strict_boundaries(self):
        for gated in (False,True):
            for spread in (1,2,3):
                for age in (0,99_999,100_000,100_001):
                    _,orders,_=consume(gated=gated,spread=spread,age=age)
                    self.assertEqual(len(orders),int(gated and spread==1 and age<100_000),(gated,spread,age))
    def test_agreement_and_strict_hb_threshold_grid(self):
        for sign in (-1,1):
            for size in (0,0.79,0.8,0.800001,1.2):
                for ifj in (-0.3,0.0,0.3):
                    s,orders,_=consume('hb-agree',ifj=ifj,hb=sign*size)
                    expected=size>0.8 and sign*ifj>0
                    self.assertEqual(len(orders),int(expected),(sign,size,ifj,s.pred))
                    if orders:self.assertEqual(orders[0].side,Side.BUY if sign>0 else Side.SELL)
    def test_take_th_zero_disables_both_triggers(self):
        cls=load('baseline');cls.TAKE_TH=0
        # Use exact callback on the modified in-memory control.
        s=cls();s._attach_context(StrategyContext(lambda _:self.fail('unexpected order'),lambda _:None,lambda *_:None,lambda:0))
        s.QUOTE=0;s._features=lambda *_:[0]*15;s._vol=lambda *_:setattr(s,'gated',True)
        def hb(*_):s.hb_last_chg=1;return 10
        s._hb=hb
        s.on_order_book_change(OrderBookSnapshot(1,[BookOrderView('1',Side.BUY,100,10,'market')],[BookOrderView('2',Side.SELL,101,10,'market')]),[])
        self.assertEqual(s.n_hb,0)
    def test_hb_attempt_counter_is_not_a_fill_or_send_count(self):
        s,orders,_=consume(inventory=100)
        self.assertEqual(orders,[])
        self.assertEqual(s.n_hb,1)
        self.assertEqual(s.n_take,0)
    def test_actual_hb_order_private_fill_lifecycle(self):
        s,orders,_=consume()
        self.assertEqual(orders[0].quantity,100)
        s.on_private_order_update(PrivateOrderEvent(timestamp_us=1_005_000,order_id='u1',status=OrderStatus.ACCEPTED,remaining_quantity=100))
        s.on_private_order_update(PrivateOrderEvent(timestamp_us=1_006_000,order_id='u1',status=OrderStatus.PARTIALLY_FILLED,filled_quantity=40,remaining_quantity=60,fill_price=101))
        self.assertEqual(s.inv,40)
        self.assertEqual(s.orders['u1'][2],60)
        s.on_private_order_update(PrivateOrderEvent(timestamp_us=1_007_000,order_id='u1',status=OrderStatus.FILLED,filled_quantity=60,remaining_quantity=0,fill_price=101))
        self.assertEqual(s.inv,100)
        self.assertNotIn('u1',s.orders)

    def test_actual_hb_forecast_is_finite_at_cold_start(self):
        import math
        for bidqty,askqty in ((1,1),(1,1000),(1000,1)):
            s=load('baseline')()
            value=s._hb(1_000_000,100,101,bidqty,askqty,0,0,1,1,[])
            self.assertTrue(math.isfinite(value))
            self.assertEqual(s.hb_last_chg,1_000_000)

if __name__=='__main__':unittest.main()
