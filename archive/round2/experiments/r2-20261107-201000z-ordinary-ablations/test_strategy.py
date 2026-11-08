"""Unit checks of the new order-cap and causal reversal seams."""
import ast
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from simulator.main import load_strategy_from_file

HERE = Path(__file__).resolve().parent


class PolicyTests(unittest.TestCase):
    def strategy(self, **params):
        strategy = load_strategy_from_file(HERE / 'strategy.py', parameters=params)
        self.sent, self.cancelled = [], []
        strategy.lim = (strategy.MAX_POS, strategy.MAX_POS)
        strategy.send_order = lambda request: self.sent.append(request) or f'new{len(self.sent)}'
        strategy.cancel_order = self.cancelled.append
        return strategy

    def test_adverse_increasing_order_is_not_sent_and_old_quote_is_cancelled(self):
        s = self.strategy(ADD_QUOTE_TH=.1, PULL_TH=0)
        s.inv, s.pred = 10, -.2
        s.orders['old'] = [1, 100, 20, 1, 0]
        s._side(1, 100, 100, 100, 101)
        self.assertEqual(self.sent, [])
        self.assertEqual(self.cancelled, ['old'])

    def test_adverse_reducing_order_stops_at_flat_in_both_directions(self):
        for sign in (1, -1):
            s = self.strategy(ADD_QUOTE_TH=.1, PULL_TH=0)
            s.inv, s.pred = -sign * 30, -sign * .2
            s._side(sign, 100, 100, 100, 101)
            self.assertEqual(self.sent[0].quantity, 30)

    def test_cancel_in_flight_reserves_reduction_capacity(self):
        s = self.strategy(ADD_QUOTE_TH=.1, PULL_TH=0)
        s.inv, s.pred = -30, -.2
        s.orders['pending-cancel'] = [1, 100, 10, 2, 0]
        s._side(1, 100, 100, 100, 101)
        self.assertEqual(self.sent[0].quantity, 20)

    def test_oversized_resting_order_is_cancelled_before_replacement(self):
        s = self.strategy(ADD_QUOTE_TH=.1, PULL_TH=0)
        s.inv, s.pred = -30, -.2
        s.orders['old'] = [1, 100, 40, 1, 0]
        s._side(1, 100, 100, 100, 101)
        self.assertEqual(self.cancelled, ['old'])
        self.assertEqual(self.sent, [])

    def test_existing_reduction_order_uses_capacity(self):
        s = self.strategy(ADD_QUOTE_TH=.1, PULL_TH=0)
        s.inv, s.pred = -30, -.2
        s.orders['old'] = [1, 100, 10, 1, 0]
        s._side(1, 100, 100, 100, 101)
        self.assertEqual(self.cancelled, [])
        self.assertEqual(self.sent[0].quantity, 20)

    def test_default_copy_keeps_reference_order_size(self):
        s = self.strategy()
        s.inv, s.pred = -30, -.2
        s._side(1, 100, 100, 100, 101)
        self.assertEqual(self.sent[0].quantity, 80)

    def test_reversal_warmup_asof_sign_and_cap(self):
        s = self.strategy(REVERT_K=.02)
        s.m_t, s.m_v = [0, 10_000_000, 10_000_001, 40_000_000], [100., 101., 200., 110.]
        self.assertEqual(s._reversion(29_999_999, 110), 0)
        self.assertAlmostEqual(s._reversion(40_000_000, 110), -.18)
        self.assertEqual(s._reversion(40_000_000, 80), .25)
        s.m_t, s.m_v = [35_000_000, 40_000_000], [100., 110.]
        self.assertEqual(s._reversion(40_000_000, 110), 0)

    def test_original_forecast_contract_and_defaults_are_preserved(self):
        def method(path, name):
            tree = ast.parse(path.read_text())
            return ast.dump(next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == name))
        baseline = ROOT / 'experiments/r2-20261107-191000z-hb8-params/hb5_r2ref.py'
        self.assertEqual(method(HERE / 'strategy.py', '_features'), method(baseline, '_features'))
        s, b = self.strategy(), load_strategy_from_file(baseline)
        for name in ('MAX_POS', 'PULL_TH', 'COEF', 'INTERCEPT', 'TAKE_TH', 'TSL_MIN_US', 'OPPQ_LO', 'CAL_MODE'):
            self.assertEqual(getattr(s, name), getattr(b, name), name)


if __name__ == '__main__':
    unittest.main()
