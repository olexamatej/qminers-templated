from bisect import bisect_right
from pathlib import Path
import tempfile
import unittest
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig

ROOT=Path(__file__).resolve().parents[1]
ORIGINAL=ROOT/'strategies/hybrid_mm_hb8.py'
VARIANT=ROOT/'experiments/r2-20261107-220727z-zx11-tail-buckets/strategy.py'

class TailBuckets(unittest.TestCase):
    def test_boundaries_mature_labels_clipped_innovation_and_reset(self):
        s=load_strategy_from_file(VARIANT)
        self.assertEqual([bisect_right(s.BUCKET_EDGES,x) for x in [-10,-1.5,-.9,-.3,.3,.9,1.5,10]], [0,1,2,3,4,5,6,6])
        s._calib(0,100,1,2.)
        s._calib(1000000,110,1,2.)
        s._calib(1000000,120,1,2.)
        self.assertEqual(s.bucket_counts[6],0)
        s._calib(1000001,130,1,2.)
        self.assertEqual(s.bucket_counts[6],1)
        self.assertAlmostEqual(s.bucket_means[6],4/21)
        self.assertEqual(s.bucket_raw_sums[6],20)
        self.assertEqual(s.bucket_raw_sse[6],400)
        self.assertEqual(s.stats()['bucket_calibration']['unmatured_labels'],1)
        frozen=s.bucket_counts[:]
        self.assertEqual(s.bucket_counts,frozen)
        self.assertEqual(load_strategy_from_file(VARIANT).bucket_counts,[0]*7)

    def test_sparse_fallback_has_independent_scalar_state_and_supported_bin_is_conservative(self):
        original=load_strategy_from_file(ORIGINAL);s=load_strategy_from_file(VARIANT)
        for now,mid,pred in [(0,100,1.),(1000001,102,1.),(1000002,103,-1.)]:
            original._calib(now,mid,1,pred);s._calib(now,mid,1,pred)
            self.assertEqual(original.cal_r,s.cal_r)
        s.bucket_counts[5]=30;s.bucket_means[5]=.5
        s._calib(1000003,103,1,1.)
        self.assertEqual(s.cal_r,.5)
        s._calib(1000004,103,1,-1.)
        self.assertEqual(s.cal_r,original.cal_r)
        s.bucket_means[5]=-2;s._calib(1000005,103,1,1.)
        self.assertEqual(s.cal_r,0)
        s.bucket_means[5]=5;s._calib(1000006,103,1,1.)
        self.assertEqual(s.cal_r,1)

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
                if label=='off':strategy.PIECEWISE_CAL=False
                results.append(ExchangeSimulator(strategy,config).run(tape))
            self.assertEqual(results[0],results[1])
            for name in ['orders.csv','trades.csv']:
                self.assertEqual((root/'original'/name).read_bytes(),(root/'off'/name).read_bytes())



if __name__=='__main__':unittest.main()
