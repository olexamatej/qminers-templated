"""Focused causal-window and pending-exposure checks; no economic tape replay."""
import ast
import importlib.util
from pathlib import Path
import unittest

from simulator.strategy import StrategyContext
from experiment_tools.evaluation import EvaluationSpec, resolve_fit

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('efficiency_policy', HERE / 'strategy.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def policy(mode=1):
    strategy = module.HybridTakeReplace()
    strategy.REGIME_MODE = mode
    strategy.REGIME_WINDOW_US = 1_000_000
    strategy.REGIME_MOVE = 1.0
    strategy.REGIME_EFF = 0.5
    sent, canceled = [], []
    def send(order):
        sent.append(order)
        return str(len(sent))
    strategy._attach_context(StrategyContext(send, canceled.append, lambda oid, qty: None, lambda: 0))
    return strategy, sent, canceled


class EfficiencyTests(unittest.TestCase):
    def test_original_feature_contract_and_off_baseline_constants(self):
        self.assertEqual(resolve_fit((HERE / 'strategy.py').read_text(), EvaluationSpec()), 'hb25-ols-v1')
        get = lambda text: next(n for n in ast.walk(ast.parse(text)) if isinstance(n, ast.FunctionDef) and n.name == '_features')
        self.assertEqual(ast.dump(get((HERE / 'strategy.py').read_text())), ast.dump(get((HERE / 'controls/ioc-all.py').read_text())))
        self.assertEqual(module.HybridTakeReplace.REGIME_MODE, 0)

    def test_warmup_directional_symmetry_and_symmetric_ablation(self):
        for sign in (1, -1):
            for mode in (1, 2):
                s, _, _ = policy(mode)
                for k in range(4):
                    s._regime(k * 250_000, 100 + sign * k)
                    self.assertEqual(s.regime_limits, (50, 50))
                s._regime(1_000_000, 100 + sign * 4)
                self.assertEqual(s.regime_efficiency, 1.0)
                expected = (50, 12) if sign > 0 else (12, 50)
                self.assertEqual(s.regime_limits, (12, 12) if mode == 2 else expected)

    def test_chop_and_actual_asof_boundary(self):
        s, _, _ = policy()
        for now, mid in [(0,100),(250_000,102),(500_000,100),(750_000,102),(1_000_000,100)]:
            s._regime(now, mid)
        self.assertEqual(s.regime_limits, (50, 50))
        # Between samples, endpoint includes the new price; anchor stays at/before cut.
        s._regime(1_100_000, 103)
        self.assertEqual(s.regime_history[s.regime_index][0], 0)
        self.assertAlmostEqual(s.regime_efficiency, 3 / 11)
        s._regime(1_250_000, 103)
        self.assertEqual(s.regime_history[s.regime_index][0], 250_000)

    def test_history_compaction_preserves_controller(self):
        s, _, _ = policy()
        for k in range(1000):
            s._regime(k * 250_000, 100 + k)
        self.assertLess(len(s.regime_history), 270)
        self.assertEqual(s.regime_limits, (50, 12))
        self.assertEqual(s.regime_efficiency, 1.0)

    def test_canceling_quotes_reserve_room_until_confirmation(self):
        s, sent, canceled = policy()
        s.lim = (12, 50)
        s.orders['old'] = [1, 100, 40, 1, 0]
        s._side(1, 100, 100, 100, 100)
        self.assertEqual(canceled, ['old'])
        self.assertFalse(sent)
        s._side(1, 100, 100, 100, 100)
        s._take(1, 101, 1_000_000)
        self.assertFalse(sent)
        del s.orders['old']
        s._side(1, 100, 100, 100, 100)
        self.assertEqual(sent[0].quantity, 12)

    def test_reducing_orders_can_work_back_from_outside_dynamic_cap(self):
        s, sent, _ = policy()
        s.inv = -40
        s.lim = (50, 0)
        s._side(-1, 101, 101, 101, 101)
        self.assertFalse(sent)
        s._side(1, 100, 100, 100, 100)
        self.assertEqual(sent[0].quantity, 90)
        self.assertEqual(s.inv + sent[0].quantity, 50)

    def test_accounting_only_keeps_full_band(self):
        s, _, _ = policy(3)
        for k in range(5):
            s._regime(k * 250_000, 100 + k)
        self.assertEqual(s.regime_direction, 1)
        self.assertEqual(s.regime_limits, (50, 50))


if __name__ == '__main__':
    unittest.main()
