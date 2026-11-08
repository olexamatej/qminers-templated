"""Synthetic consumer checks for the exact corrected target; no market PnL claims."""
import hashlib
import importlib.util
import math
from pathlib import Path
import unittest
import csv
import tempfile
from simulator.models import BookOrderView, OrderBookSnapshot, Side, OrderType, PrivateOrderEvent, OrderStatus
from simulator.strategy import StrategyContext

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'research/ifj_fast_gauntlet_20261107/baseline_hb25.py'
def strategy():
    spec=importlib.util.spec_from_file_location('target',SOURCE)
    mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod.InsertFairMM()

def attach(s):
    actions=[]
    def send(order):
        actions.append(('send',order.model_dump(mode='json')))
        return str(len(actions))
    s._attach_context(StrategyContext(send,lambda oid:actions.append(('cancel',oid)),lambda oid,q:None,lambda:10_000_000))
    return actions

def snapshot(t=10_000_000,spread=1,depth=200):
    return OrderBookSnapshot(t,[BookOrderView('1',Side.BUY,100,depth,'market')],[BookOrderView('2',Side.SELL,100+spread,depth,'market')])

def controlled(ifj=0.0,hb=-1.0,gated=True,age=0,spread=1,margin=.15):
    s=strategy(); actions=attach(s)
    s.QUOTE=0; s.IMPJ_K=0; s.COEF=(0.0,)*15; s.INTERCEPT=ifj; s.TAKE_TH_G=margin
    def vol(now,mid): s.gated=gated
    def hb_forecast(now,*args): s.hb_last_chg=now-age; return hb
    s._vol=vol; s._hb=hb_forecast
    s.on_order_book_change(snapshot(spread=spread),[])
    return s,actions

class CorrectedRegimeChecks(unittest.TestCase):
    def test_exact_target_and_parameters(self):
        self.assertEqual(hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'80123c78a02edd419ea54ac8f56a12fae1ae91990617984d51311229084ec9da')
        s=strategy()
        self.assertEqual((s.HB_ON,s.HB_TH,s.HB_TSL_US,s.HB_AGREE,s.FAIR_K,s.EDGE1,s.TAKE_TH_G),(1,.8,100000,0,.6,.15,.15))
    def test_raise_ifj_margin_can_reverse_take_through_hb_fallback(self):
        a,aa=controlled(ifj=.7,hb=-1,margin=.15)
        b,bb=controlled(ifj=.7,hb=-1,margin=.25)
        self.assertEqual(aa[0][1]['side'],Side.BUY.value)
        self.assertEqual(bb[0][1]['side'],Side.SELL.value)
        self.assertEqual((a.n_hb,b.n_hb),(0,1))
        self.assertEqual((aa[0][1]['quantity'],bb[0][1]['quantity']),(100,100))
    def test_hb_gate_age_spread_and_threshold_boundaries(self):
        for gate,age,spread,pred,expected in [(True,99999,1,.800001,1),(True,100000,1,1,0),(False,0,1,1,0),(True,0,2,1,0),(True,0,1,.8,0),(True,0,1,-.8,0),(True,0,1,-.800001,1)]:
            with self.subTest(gate=gate,age=age,spread=spread,pred=pred):
                s,actions=controlled(hb=pred,gated=gate,age=age,spread=spread)
                self.assertEqual(len(actions),expected)
                self.assertEqual(s.n_hb,expected)
    def test_realized_volatility_exact_gate_boundary_expiry_translation(self):
        for offset in (-90,0,1000):
            s=strategy()
            for t,m in [(0,100),(100000,102),(200000,102.5),(300000,103)]: s._vol(t,m+offset)
            self.assertEqual(s.vol,1.5); self.assertFalse(s.gated)
            s._vol(400000,103.5+offset); self.assertTrue(s.gated)
            s._vol(2400000,103.5+offset); self.assertEqual(s.vol,0); self.assertFalse(s.gated)
    def test_thin_book_is_not_a_volatility_trigger(self):
        s=strategy(); attach(s); s.QUOTE=0; s.TAKE_TH=0; s.IMPJ_K=0
        for i in range(20):
            s.on_order_book_change(snapshot(1_000_000+i*100_000,depth=1),[])
            self.assertEqual(s.vol,0); self.assertFalse(s.gated); self.assertTrue(math.isfinite(s.p_hb))
        self.assertEqual((s.dbv,s.dav),(1,1))
    def test_take_pending_guard_and_fill_consumer(self):
        s,actions=controlled(ifj=0,hb=1)
        s._take(1,101,10_000_001)
        self.assertEqual(len(actions),1)
        s.on_private_order_update(PrivateOrderEvent(timestamp_us=10_005_000,order_id='1',status=OrderStatus.PARTIALLY_FILLED,filled_quantity=30,remaining_quantity=70,fill_price=101))
        self.assertEqual(s.inv,30); self.assertEqual(s.orders['1'][2],70)
        s.on_private_order_update(PrivateOrderEvent(timestamp_us=10_005_001,order_id='1',status=OrderStatus.CANCELED))
        self.assertNotIn('1',s.orders)
    def test_synthetic_engine_private_inventory_correspondence(self):
        from simulator.simulator import ExchangeSimulator, SimulationConfig
        s=strategy()
        with tempfile.TemporaryDirectory(prefix='hb25-regimes-synthetic-') as directory:
            tape=Path(directory)/'synthetic.csv'
            with tape.open('w',newline='') as stream:
                writer=csv.writer(stream)
                writer.writerow(['Time','Operation','OrderId','Side','Volume','Price','Lifespan'])
                for i in range(200):
                    mid=100+(i//10)%4
                    t=i*.02
                    if i:
                        writer.writerow([t,'Cancel',str(2*i-1),'B',0,0,'G'])
                        writer.writerow([t+.001,'Cancel',str(2*i),'A',0,0,'G'])
                    writer.writerow([t+.002,'Insert',str(2*i+1),'B',200,mid,'G'])
                    writer.writerow([t+.003,'Insert',str(2*i+2),'A',200,mid+1,'G'])
            engine=ExchangeSimulator(s,SimulationConfig(public_depth=20,order_accept_delay_ms=5,max_position=100,max_potential_position=1000,position_breach_penalty_per_second=10000.))
            result=engine.run(tape)
            self.assertGreater(result.fills,0)
            self.assertEqual(s.inv,result.inventory)
            self.assertLessEqual(abs(result.inventory),100)
            self.assertTrue(all(o[2]>0 for o in s.orders.values()))

    def test_hb_feature_price_translation(self):
        a=strategy(); b=strategy()
        for i in range(100):
            now=i*250000; bid=100+i%5
            args=(now,bid,bid+1,100,150,40,70,5,8,[])
            pa=a._hb(*args)
            pb=b._hb(now,bid+1000,bid+1001,100,150,40,70,5,8,[])
            self.assertAlmostEqual(pa,pb,places=12)
            self.assertTrue(math.isfinite(pa))

if __name__=='__main__': unittest.main(verbosity=2)
