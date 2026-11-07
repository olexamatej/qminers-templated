from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
import numpy as np

from experiment_tools import hb8
from experiment_tools.evaluation import EvaluationSpec, resolve_fit
from simulator.main import load_strategy_from_file
from simulator.models import BookOrderView, OrderBookSnapshot, Side
from simulator.simulator import ExchangeSimulator, SimulationConfig

ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = ROOT/'strategies/hybrid_mm_hb8.py'
VARIANT = ROOT/'experiments/r2-20261107-211854z-zx7-flow-ewma/strategy.py'


def update(strategy, now, trades):
    book = OrderBookSnapshot(now, [BookOrderView('b',Side.BUY,99,200,'market')],
                            [BookOrderView('a',Side.SELL,100,150,'market')])
    strategy.robust_values = strategy._robust(now,trades)
    strategy.ext = strategy._extra(book,trades,99,100,200,150,1,1)
    return strategy._features(now,99,100,200,150,0,0,1,1,trades)


class FlowScale(unittest.TestCase):
    def test_exact_half_life_same_timestamp_floor_and_reset(self):
        s=load_strategy_from_file(VARIANT,parameters={'flow_normalize':True})
        self.assertEqual(s._flow_scale('v',3.,0),3.)
        self.assertAlmostEqual(s._flow_scale('v',3.,120000000),3/5**.5)
        before=s.flow_scales['v']
        self.assertAlmostEqual(s._flow_scale('v',5.,120000000),5/5**.5)
        self.assertEqual(s.flow_scales['v'],before)
        self.assertEqual(s._flow_scale('other',.5,0),.5)
        with self.assertRaisesRegex(ValueError,'nondecreasing'):
            s._flow_scale('v',3.,1)
        fresh=load_strategy_from_file(VARIANT,parameters={'flow_normalize':True})
        self.assertEqual(fresh.flow_scales,{})
        self.assertEqual(fresh._flow_scale('v',3.,0),3.)

    def test_disabled_parity_and_enabled_bounded_feature_preservation(self):
        original=load_strategy_from_file(ORIGINAL)
        off=load_strategy_from_file(VARIANT)
        on=load_strategy_from_file(VARIANT,parameters={'flow_normalize':True})
        recorded=load_strategy_from_file(VARIANT,parameters={'flow_normalize':True})
        recorder=hb8.Recorder(recorded)
        changed=False
        for i in range(50):
            trades=[SimpleNamespace(taker_owner='market',taker_order_id=f'{i}-{j}',
                     book_side='ask' if j%2 else 'bid',quantity=100) for j in range(10)]
            now=i*100000
            self.assertEqual(update(original,now,trades),update(off,now,trades))
            self.assertEqual(update(on,now,trades),update(recorded,now,trades))
            self.assertEqual(original.feature_x,off.feature_x)
            self.assertEqual(original.robust_values,off.robust_values)
            self.assertEqual(original.ext,off.ext)
            for j in range(25):
                if j!=15:self.assertEqual(original.feature_x[j],on.feature_x[j])
            for j in range(35):
                if j%7!=6:self.assertEqual(original.robust_values[j],on.robust_values[j])
            self.assertEqual(original.ext,on.ext)
            self.assertEqual(original.ema_state,on.ema_state)
            changed |= original.feature_x[15]!=on.feature_x[15]
            vector=on.feature_x+on.ext+tuple(v for row in on.ema_state for v in row)+on.robust_values
            self.assertEqual(tuple(recorder.features[-130:]),vector)
        self.assertTrue(changed)
        prior=tuple(recorder.features)
        update(recorded,999999999,[])
        self.assertEqual(tuple(recorder.features[:len(prior)]),prior)
        self.assertEqual(off.flow_scales,{})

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
                results.append(ExchangeSimulator(load_strategy_from_file(path),config).run(tape))
            self.assertEqual(results[0],results[1])
            for name in ['orders.csv','trades.csv']:
                self.assertEqual((root/'original'/name).read_bytes(),(root/'off'/name).read_bytes())

    def test_recipe_is_explicit_and_source_checked(self):
        source=VARIANT.read_text()
        self.assertEqual(resolve_fit(source,EvaluationSpec(fit=hb8.FLOW_RECIPE)),hb8.FLOW_RECIPE)
        with self.assertRaisesRegex(ValueError,'computation changed'):
            resolve_fit(source,EvaluationSpec(fit=hb8.RECIPE))
        with self.assertRaisesRegex(ValueError,'computation changed'):
            resolve_fit(source.replace('120_000_000.0','60_000_000.0'),EvaluationSpec(fit=hb8.FLOW_RECIPE))


if __name__=='__main__':unittest.main()
