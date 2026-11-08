from pathlib import Path
import unittest
import tempfile
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.main import load_strategy_from_file
from simulator.models import BookOrderView, OrderBookSnapshot, Side

ROOT=Path(__file__).resolve().parents[1]
ORIGINAL=ROOT/'strategies/hybrid_mm_hb8.py'
VARIANT=ROOT/'experiments/r2-20261107-215627z-zx10-passive-saturation/strategy.py'

class PassiveSaturation(unittest.TestCase):
    def test_bound_symmetry_and_disabled_identity(self):
        s=load_strategy_from_file(VARIANT)
        for x in [.001,.5,2,100]:
            self.assertGreater(s._passive_forecast(x),0)
            self.assertLessEqual(s._passive_forecast(x),.9)
            self.assertEqual(s._passive_forecast(-x),-s._passive_forecast(x))
        self.assertAlmostEqual(s._passive_forecast(.001),.001,places=8)
        s.PASSIVE_SAT_C=0
        for x in [-100,0,.5,100]:self.assertEqual(s._passive_forecast(x),x)

    def test_only_passive_quotes_change_with_identical_take_signal(self):
        outputs=[]
        for path,c in [(ORIGINAL,None),(VARIANT,0),(VARIANT,.9)]:
            s=load_strategy_from_file(path)
            if c is not None:s.PASSIVE_SAT_C=c
            takes=[];quotes=[]
            s._features=lambda *args:(4.,0.)
            s._take=lambda *args:takes.append(args)
            s._side=lambda *args:quotes.append(args)
            s.TAKE_REDUCE_ONLY=False;s.CAL_MODE=0;s.cal_r=1
            s.Z_TAKE_TH=.9;s.TAKE_TH_INC=0;s.OPPQ_LO=0
            s.Z_FAIR_K=1.;s.PULL_TH=0;s.QAWARE=False;s.STEP_TH=0
            book=OrderBookSnapshot(500000000,[BookOrderView('b',Side.BUY,100,200,'market')],
                [BookOrderView('a',Side.SELL,101,200,'market')])
            s.on_order_book_change(book,[])
            outputs.append((takes,quotes,s.pred))
        self.assertEqual(outputs[0],outputs[1])
        self.assertTrue(outputs[0][0])
        self.assertEqual(outputs[0][0],outputs[2][0])
        self.assertEqual(outputs[2][2],4.)
        self.assertNotEqual(outputs[0][1],outputs[2][1])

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
                if label=='off':strategy.PASSIVE_SAT_C=0
                results.append(ExchangeSimulator(strategy,config).run(tape))
            self.assertEqual(results[0],results[1])
            for name in ['orders.csv','trades.csv']:
                self.assertEqual((root/'original'/name).read_bytes(),(root/'off'/name).read_bytes())


if __name__=='__main__':unittest.main()
