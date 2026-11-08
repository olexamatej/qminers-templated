from pathlib import Path
from types import SimpleNamespace as NS
import tempfile
import unittest

import numpy as np

from experiment_tools.evaluation import EvaluationSpec, resolve_fit
from experiment_tools.time_splits import Fold
from experiment_tools import trade_prediction as tp
from simulator.main import load_strategy_from_file

SOURCE = Path(__file__).resolve().parents[1] / 'experiments/r3-20261108-004800z-trade-history/strategy.py'


def predictor(kind='logistic'):
    return load_strategy_from_file(SOURCE, parameters={'MODEL_KIND': kind})


def trade(timestamp, sign=1, quantity=10, price=100, oid='one', owner='market'):
    return NS(timestamp_us=timestamp, book_side='ask' if sign > 0 else 'bid',
              quantity=quantity, price=price, taker_order_id=oid, taker_owner=owner)


class TradePredictionTests(unittest.TestCase):
    def test_split_matches_are_one_event_and_user_takes_are_ignored(self):
        p = predictor()
        p.update(100, [trade(100, quantity=3), trade(100, quantity=7, price=102),
                       trade(100, oid='ours', owner='user')])
        self.assertEqual(len(p.recent), 1)
        self.assertEqual(p.recent[-1][:3], (100, 1, 10))
        self.assertAlmostEqual(p.recent[-1][3], 101.4)
        self.assertEqual(len(p.features(100)), len(p.FEATURE_NAMES))

    def test_trailing_windows_exclude_left_boundary_and_history_stays_bounded(self):
        p = predictor()
        p.update(0, [trade(0)])
        p.update(20000, [trade(20000, -1, oid='second')])
        x = p.features(20000)
        self.assertEqual(x[3:5], [0, 1])
        self.assertEqual(x[7:9], [1, 1])
        for k in range(1, 21):
            p.update(k * 200000, [trade(k * 200000, oid=str(k))])
        self.assertLessEqual(len(p.recent), 9)
        self.assertTrue(all(row[0] > 2000000 for row in p.window))

    def test_warmup_and_sampling_are_causal(self):
        p = predictor('constant')
        p.MODEL_ARTIFACT = {'kind': 'constant', 'probabilities': [.4, .2, .3, .1]}
        self.assertIsNone(p.update(1000, []))
        self.assertIsNone(p.update(2000999, []))
        output = p.update(2001000, [])
        self.assertAlmostEqual(output['p_buy'], .3)
        self.assertAlmostEqual(output['p_sell'], .4)
        self.assertEqual(output, p.update(2002000, []))
        self.assertEqual(len(p.sample_times), 1)
        with self.assertRaises(ValueError):
            p.update(2000000, [])

    def test_targets_exclude_activation_and_include_horizon_end(self):
        events = np.array([[5000, 1, 1, 100], [5001, -1, 1, 100],
                           [105000, 1, 1, 100], [105001, -1, 1, 100]], dtype=float)
        self.assertEqual(tp.labels(np.array([0]), events).tolist(), [3])
        self.assertEqual(tp.labels(np.array([100000]), events).tolist(), [2])
        self.assertEqual(tp.labels(np.array([200000]), events).tolist(), [0])

    def test_score_purges_end_and_cold_feature_history(self):
        events = np.array([[20000, 1, 1, 100]], dtype=float)
        score = tp.score([10000, 20000, 30000], [[.25] * 4] * 3,
                         events, [-1, 0, 0], (0, 130000), 130000)
        self.assertEqual(score['samples'], 1)
        self.assertEqual(score['first_sample_us'], 20000)
        self.assertEqual(score['class_counts'], [1, 0, 0, 0])

    def test_all_exports_fit_only_contained_prefix_intervals(self):
        rng = np.random.default_rng(1)
        p = predictor()
        x = rng.normal(size=(2400, len(p.FEATURE_NAMES)))
        x[:, 0] = rng.choice([-1, 1], len(x))
        y = rng.integers(0, 4, len(x))
        times = np.arange(len(x)) * 10000 + 2000000
        starts, ends = times - 2000000, times + 105000
        fold = Fold('expanding', 1, ((0, 20000000),), (20000000, 26000000))
        with tempfile.TemporaryDirectory() as temp:
            cache = Path(temp)
            np.savez(cache / 'training.npz', x=x, y=y, times=times,
                     information_start=starts, information_end=ends, available=np.ones(len(x), dtype=bool))
            (cache / 'extraction.json').write_text('{}')
            for kind in tp.KINDS:
                target = cache / kind
                target.mkdir()
                model = predictor(kind)
                fitted = tp.fit(fold, cache, target, model)
                self.assertLess(fitted['label_information_end_us'], 20000000)
                self.assertLess(fitted['export_max_abs_error'], 1e-8)
                clone = predictor(kind)
                tp.apply(clone, fitted)
                probabilities = np.asarray([clone.predict_proba(row) for row in x[:20]])
                self.assertTrue(np.isfinite(probabilities).all())
                np.testing.assert_allclose(probabilities.sum(axis=1), 1.)
            # Changing later labels must not affect even the simplest fitted prefix.
            original = (cache / 'constant/fit.json').read_text()
            y[ends >= 20000000] = 3
            np.savez(cache / 'training.npz', x=x, y=y, times=times,
                     information_start=starts, information_end=ends, available=np.ones(len(x), dtype=bool))
            target = cache / 'unchanged'
            target.mkdir()
            tp.fit(fold, cache, target, predictor('constant'))
            self.assertEqual(original, (target / 'fit.json').read_text())

    def test_recipe_rejects_parameter_and_protocol_changes(self):
        source = SOURCE.read_text()
        self.assertEqual(resolve_fit(source, EvaluationSpec(fit=tp.RECIPE)), tp.RECIPE)
        with self.assertRaises(ValueError):
            resolve_fit(source, EvaluationSpec(fit=tp.RECIPE, protocol='rolling-walk-forward-v1'))
        with self.assertRaises(ValueError):
            tp.validate_parameters({'DELAY_US': 0})

    def test_frozen_predictor_does_not_accumulate_diagnostic_history(self):
        import json
        from experiment_tools.store import digest
        directory = SOURCE.parent / 'frozen'
        summary = json.loads((directory / 'summary.json').read_text())
        path = directory / 'predictor.py'
        self.assertEqual(digest(path), summary['predictor_sha256'])
        frozen = load_strategy_from_file(path)
        for k in range(400):
            now = k * 10000
            output = frozen.update(now, [trade(now, 1 if k % 2 else -1, oid=str(k))])
        self.assertIsNotNone(output)
        self.assertTrue(all(0 <= output[head] <= 1 for head in ('p_buy', 'p_sell', 'p_any')))
        self.assertLessEqual(len(frozen.window), 200)
        self.assertLessEqual(len(frozen.recent), 9)
        for field in ('sample_times', 'information_starts', 'feature_rows',
                      'probability_rows', 'trade_events'):
            self.assertEqual(len(getattr(frozen, field)), 0)

    def test_native_callback_and_direct_stream_have_identical_features(self):
        from simulator.simulator import ExchangeSimulator, SimulationConfig
        from simulator.strategy import BaseStrategy
        if ExchangeSimulator.__module__ != 'simulator._engine_native':
            self.skipTest('Native simulator is not built')
        online, direct = predictor(), predictor()
        online.COLLECT = direct.COLLECT = True

        class Relay(BaseStrategy):
            def on_order_book_change(self, snapshot, trades):
                direct.update(self.now_us(), trades)

        tape = ('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n'
                '0,Insert,1,B,10,99,G\n'
                '0.001,Insert,2,A,10,101,G\n'
                '1,Insert,3,B,2,101,F\n'
                '2.1,Insert,4,A,3,99,F\n'
                '2.12,Insert,5,B,1,101,F\n')
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'tape.csv'
            path.write_text(tape)
            for strategy in (online, Relay()):
                config = SimulationConfig(public_depth=20, order_accept_delay_ms=5,
                    max_position=100, max_potential_position=1000,
                    position_breach_penalty_per_second=10000.)
                outcome = ExchangeSimulator(strategy, config).run(path)
                self.assertEqual(outcome.pnl, 0.)
            self.assertEqual(online.sample_times, direct.sample_times)
            self.assertEqual(online.feature_rows, direct.feature_rows)
            self.assertEqual(online.trade_events, direct.trade_events)


if __name__ == '__main__':
    unittest.main()
