"""Focused actual callback checks; synthetic order behavior is not market edge."""
import ast
import contextlib
import importlib.util
import io
from pathlib import Path
import unittest
from simulator.models import BookOrderView, OrderBookSnapshot, Side, OrderType, PrivateOrderEvent, OrderStatus
from simulator.strategy import StrategyContext

ROOT=Path(__file__).resolve().parents[2]
D=Path(__file__).resolve().parent

def load(path):
    spec=importlib.util.spec_from_file_location('tested_strategy',path)
    m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m.InsertFairMM()

def attach(s):
    actions=[]
    def send(order):
        actions.append(('send',order.model_dump(mode='json')))
        return str(len(actions))
    s._attach_context(StrategyContext(send,lambda oid:actions.append(('cancel',oid)),lambda oid,q:None,lambda:10_000_000))
    return actions

def snapshot(t,b=100,a=101):
    return OrderBookSnapshot(t,[BookOrderView(str(t),Side.BUY,b,200,'market')],[BookOrderView(str(t+1),Side.SELL,a,200,'market')])

class RegimeChecks(unittest.TestCase):
    def test_frozen_candidate_loads_and_changes_only_margin(self):
        from simulator.main import load_strategy_from_file
        candidate=load_strategy_from_file(D/'elevtake06.py')
        self.assertEqual(candidate.TAKE_TH_E,0.6)
        original=ast.parse((ROOT/'research/ifj_fast_gauntlet_20261107/baseline.py').read_text())
        changed=ast.parse((D/'elevtake06.py').read_text())
        for tree in (original,changed):
            for node in ast.walk(tree):
                if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='TAKE_TH_E' for t in node.targets):
                    node.value=ast.Constant(None)
        self.assertEqual(ast.dump(original),ast.dump(changed))

    def test_elevated_margin_changes_actual_take(self):
        for elevated,gated,expected in [(True,False,[1,0]),(False,False,[1,1]),(False,True,[1,1])]:
            actual=[]
            for margin in (None,0.6):
                s=load(ROOT/'research/ifj_fast_gauntlet_20261107/baseline.py'); actions=attach(s)
                s.TAKE_TH_E=margin; s.QUOTE=0; s.IMPJ_K=0; s.CF_MODE=0
                s.COEF=(0.0,)*15; s.INTERCEPT=1.0
                def vol(now,mid): s.gated=gated; s.elev=elevated
                s._vol=vol
                s.on_order_book_change(snapshot(10_000_000),[])
                actual.append(sum(a[0]=='send' and a[1]['order_type']==OrderType.IOC.value for a in actions))
            self.assertEqual(actual,expected)
    def test_volatility_expiry_and_price_translation(self):
        for offset in (0,1000):
            s=load(ROOT/'research/ifj_fast_gauntlet_20261107/baseline.py')
            s._vol(0,100+offset); s._vol(1_000_000,103+offset)
            self.assertAlmostEqual(s.vol**2,4.5); self.assertTrue(s.gated)
            s._vol(3_000_000,103+offset)
            self.assertEqual(s.vol,0); self.assertFalse(s.gated)
            self.assertAlmostEqual(s.rvol**2,0.3)
            s._vol(31_000_000,103+offset); self.assertEqual(s.rvol,0)
    def test_private_fill_and_pending_take_guard(self):
        s=load(ROOT/'research/ifj_fast_gauntlet_20261107/baseline.py'); actions=attach(s); s.TAKE_TH_E=0.6
        s._take(1,101,1); s._take(1,101,2)
        self.assertEqual(len(actions),1)
        s.on_private_order_update(PrivateOrderEvent(timestamp_us=5001,order_id='1',status=OrderStatus.PARTIALLY_FILLED,filled_quantity=30,remaining_quantity=70,fill_price=101))
        self.assertEqual(s.inv,30); self.assertEqual(s.orders['1'][2],70)
        s.on_private_order_update(PrivateOrderEvent(timestamp_us=5002,order_id='1',status=OrderStatus.CANCELED))
        self.assertNotIn('1',s.orders)
    def test_observer_actions_and_state_match_baseline(self):
        a=load(ROOT/'research/ifj_fast_gauntlet_20261107/baseline.py'); b=load(D/'diagnostic.py')
        aa=attach(a); bb=attach(b)
        with contextlib.redirect_stdout(io.StringIO()):
            for i in range(100):
                snap=snapshot(1_000_000+i*100_000,100+i%4,101+i%4)
                a.on_order_book_change(snap,[]); b.on_order_book_change(snap,[])
                self.assertEqual(aa,bb)
                self.assertEqual({k:v for k,v in b.__dict__.items() if k not in ('_ctx','diag_last')},{k:v for k,v in a.__dict__.items() if k!='_ctx'})

if __name__=='__main__': unittest.main()
