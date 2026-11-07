import importlib.util
from pathlib import Path
import tempfile
import unittest
from simulator.models import BookOrderView, OrderBookSnapshot, Side
from simulator.simulator import ExchangeSimulator, SimulationConfig

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('repaired_glft',HERE/'strategy.py')
m=importlib.util.module_from_spec(spec)
import sys
sys.modules[spec.name]=m
spec.loader.exec_module(m)

class AuditTests(unittest.TestCase):
    def test_aggregate_and_elapsed_decay(self):
        s=m.GLFTOFIStrategy()
        def snap(t,aq):
            return OrderBookSnapshot(t,[BookOrderView('b1',Side.BUY,100,2,'market'),BookOrderView('b2',Side.BUY,100,3,'market')],[BookOrderView('a',Side.SELL,103,aq,'market')])
        s._observe_market(snap(0,5)); self.assertEqual(s._last_ofi,(100,5,103,5))
        s._observe_market(snap(0,4)); x=s._of
        s._observe_market(snap(0,4)); self.assertEqual(x,s._of)
        s._observe_market(snap(250000,4)); self.assertAlmostEqual(s._of,x*m.math.exp(-1))

    def test_bounded_distance_state_and_fallback(self):
        f=m._ArrivalFit()
        for i in range(10000): f.credit(i/100,0,1000000); f.fill(i/100)
        self.assertLessEqual(len(f.fills),41); self.assertLessEqual(len(f.exposure),41)
        s=m.GLFTOFIStrategy(); self.assertFalse(s.online_fit_enabled); self.assertFalse(s.fit.identified)

    def test_actual_engine_serial_cap_and_rejected_modify(self):
        s=m.GLFTOFIStrategy(); s.inventory_cap=2
        config=SimulationConfig(order_accept_delay_ms=5,public_depth=20,max_position=100,max_potential_position=1000,position_breach_penalty_per_second=10000)
        engine=ExchangeSimulator(s,config)
        original=s.on_order_book_change
        rejected=[]
        private=s.on_private_order_update
        def on_private(e):
            private(e)
            if e.status.value=='rejected': rejected.append(e.order_id)
            self.assertEqual(s._position,engine._inventory)
            self.assertLessEqual(s._position+s._working(Side.BUY),s.inventory_cap)
            self.assertGreaterEqual(s._position-s._working(Side.SELL),-s.inventory_cap)
        def public(snap,trades):
            original(snap,trades)
            if snap.timestamp_us==6000:
                oid=next(iter(s._orders))
                # Reachable public API request: size1 -> invalid modification to2.
                s._orders[oid].retiring=True
                s.modify_order(oid,2)
            if snap.timestamp_us==12000:
                self.assertIn(rejected[0],s._orders)
                self.assertFalse(s._orders[rejected[0]].retiring)
            for side in (Side.BUY,Side.SELL):
                self.assertLessEqual((1 if side is Side.BUY else -1)*s._position+s._working(side),2)
        s.on_private_order_update=on_private; s.on_order_book_change=public
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'data.csv'; p.write_text('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n0,Insert,b,B,10,100,G\n0,Insert,a,A,10,103,G\n.006,Insert,c,B,1,1,F\n.012,Insert,d,B,1,1,F\n')
            result=engine.run(p)
        self.assertEqual(len(rejected),1); self.assertEqual(result.breach_penalty,0)

if __name__=='__main__': unittest.main(verbosity=2)
