from math import tanh, log1p
from pathlib import Path
import tempfile
from types import SimpleNamespace as N
import unittest
from unittest.mock import patch
import numpy as np
from experiment_tools import hb25
from experiment_tools.evaluation import EvaluationSpec, resolve_fit
from simulator.main import load_strategy_from_file

ROOT = Path(__file__).resolve().parents[1]

class AllTradesFitTests(unittest.TestCase):
    def test_new_contract_auto_selects_own_fit_and_rejects_mutation(self):
        for filename in ('hybrid_mm_r3_regime_fv.py', 'hybrid_mm_r3_regime_fv_dmr.py'):
            source = (ROOT / 'strategies' / filename).read_text()
            self.assertEqual(resolve_fit(source, EvaluationSpec()), 'hb25-all-trades-ols-v1')
            with self.assertRaisesRegex(ValueError, 'requires'):
                resolve_fit(source, EvaluationSpec(fit='hb25-ols-v1'))
            with self.assertRaisesRegex(ValueError, 'computation changed'):
                resolve_fit(source.replace('self.cv += t.quantity', 'self.cv += 2 * t.quantity'), EvaluationSpec())
        source = (ROOT / 'strategies/hybrid_mm_hb5.py').read_text()
        self.assertEqual(resolve_fit(source, EvaluationSpec()), 'hb25-ols-v1')
        with self.assertRaisesRegex(ValueError, 'computation changed'):
            resolve_fit(source, EvaluationSpec(fit='hb25-all-trades-ols-v1'))

    def test_training_flow_equals_live_strategy_including_gaps_and_old_trades(self):
        strategy = load_strategy_from_file(ROOT / 'strategies/hybrid_mm_r3_regime_fv.py')
        expected = []
        class Replay:
            def __init__(self, observer, config):
                self.observer = observer
            def run(self, data, start_us, end_us):
                assert (start_us, end_us) == (0, 70_000_000)
                for index in range(700):
                    now = index * 100_000
                    missing = index % 7 == 1
                    order = lambda price: N(price=price, quantity=100, owner='market')
                    snapshot = N(timestamp_us=now, bids=[] if missing else [order(100)], asks=[order(101)])
                    trades = [] if not index else [N(timestamp_us=now-10_000, quantity=index%17+1,
                        book_side='ask' if index%2 else 'bid', taker_owner='market')]
                    self.observer.on_order_book_change(snapshot, trades)
                    strategy._ingest_flow(now, trades)
                    if not missing:
                        f = strategy.flow_sums
                        expected.append([tanh(f[0]/300), tanh(f[2]/1000), tanh(f[4]/3000),
                                         tanh(f[1]/500), tanh(f[3]/2000), log1p(strategy.flow_vol1s)])
        with tempfile.TemporaryDirectory() as d, patch.object(hb25, 'ExchangeSimulator', Replay):
            hb25.prepare(Path('unused.csv'), Path(d), 70_000_000, all_trades=True)
            actual = np.load(Path(d)/'features.npy')[:, [5,6,7,14,15,16]]
            np.testing.assert_allclose(actual, expected, atol=1e-14)

    def test_observer_ignores_user_takers_keeps_original_time_on_empty_book(self):
        observer = hb25.Observer(all_trades=True)
        observer.on_order_book_change(N(timestamp_us=20, bids=[], asks=[]), [
            N(timestamp_us=10, quantity=5, book_side='ask', taker_owner='market'),
            N(timestamp_us=12, quantity=2, book_side='bid', taker_owner='market'),
            N(timestamp_us=14, quantity=99, book_side='bid', taker_owner='user')])
        self.assertEqual(list(observer.trades), [10,5,5,12,-2,2])
        self.assertEqual(list(observer.rows), [])

if __name__ == '__main__':
    unittest.main()
