from pathlib import Path
import tempfile
import unittest
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig

ROOT=Path(__file__).resolve().parents[1]
ORIGINAL=ROOT/'strategies/hybrid_mm_hb8.py'
VARIANT=ROOT/'experiments/r2-20261107-221349z-zx12-cascade-hurdle/strategy.py'

class CascadeHurdle(unittest.TestCase):
    def test_fixed_grid_is_invariant_to_extra_equal_price_callbacks(self):
        coarse=load_strategy_from_file(VARIANT);dense=load_strategy_from_file(VARIANT)
        for now,mid in [(0,100),(1000000,101),(2000000,99),(3000001,100)]:coarse._cascade_update(now,mid)
        for now in range(0,3000001,50000):
            mid=100 if now<1000000 else (101 if now<2000000 else 99)
            dense._cascade_update(now,mid)
        dense._cascade_update(3000001,100)
        for attr in ['drift','drift_signed','drift_absolute','drift_updates','drift_grid_mid']:
            self.assertEqual(getattr(coarse,attr),getattr(dense,attr))

    def test_units_floor_same_timestamp_and_directional_threshold(self):
        s=load_strategy_from_file(VARIANT)
        s._cascade_update(0,100);s._cascade_update(100000,110);s._cascade_update(100000,120)
        self.assertEqual(s.drift,0)
        s._cascade_update(100001,130)
        self.assertAlmostEqual(s.drift_signed,20*s.CASCADE_ALPHA)
        self.assertEqual(s.drift,1)
        s.cal_r=1
        self.assertEqual(s._cascade_hurdle(-1.,.9),1.25)
        self.assertEqual(s.drift_blocked_callbacks,1)
        self.assertEqual(s._cascade_hurdle(1.,.9),.9)
        s.drift=-.5
        self.assertEqual(s._cascade_hurdle(1.,.9),1.25)
        s.drift=.349
        self.assertEqual(s._cascade_hurdle(-1.,.9),.9)
        s.CASCADE_HURDLE=0;s.drift=-1
        self.assertEqual(s._cascade_hurdle(1.,.9),.9)
        flat=load_strategy_from_file(VARIANT)
        for now in [0,1000000,10000000]:flat._cascade_update(now,100)
        self.assertEqual(flat.drift,0)
        self.assertEqual(flat.drift_absolute,0)

    def test_disabled_variant_preserves_native_order_trade_trace(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);tape=root/'tape.csv'
            rows=['Time,Operation,OrderId,Side,Volume,Price,Lifespan',
                  '0,Insert,b,B,200,99,G','0.000067,Insert,a,A,150,100,G']
            rows.extend(f'{i/10},Insert,b{i},B,10,98,G' for i in range(1,100))
            tape.write_text('\n'.join(rows)+'\n')
            results=[]
            for label,path in [('original',ORIGINAL),('off',VARIANT)]:
                target=root/label;target.mkdir()
                config=SimulationConfig(event_log_path=target/'orders.csv',trade_log_path=target/'trades.csv',
                    public_depth=20,order_accept_delay_ms=5,max_position=100,max_potential_position=1000,
                    position_breach_penalty_per_second=10000)
                strategy=load_strategy_from_file(path)
                if label=='off':strategy.CASCADE_HURDLE=0
                results.append(ExchangeSimulator(strategy,config).run(tape))
            self.assertEqual(results[0],results[1])
            for name in ['orders.csv','trades.csv']:
                self.assertEqual((root/'original'/name).read_bytes(),(root/'off'/name).read_bytes())



if __name__=='__main__':unittest.main()
