"""Exact feature parity for risk hooks and execution-timestamp trade ingestion."""
import ast
import inspect
from pathlib import Path
from types import SimpleNamespace
import tempfile
import textwrap
import unittest
from unittest.mock import patch

import numpy as np
from experiment_tools import hb25
from experiment_tools.evaluation import EvaluationSpec, resolve_fit
from fixtures.hb25_compat_features import Baseline, Astra, AllTrades


def state(cls):
    s = cls()
    s.ev_t, s.ev_f, s.ev_v, s.cf, s.cv = [-1], [0], [0], 0, 0
    s.fw = (100_000, 300_000, 1_000_000, 3_000_000, 10_000_000)
    s.fp = [1] * 5
    s.m_t, s.m_v, s.mp = [], [], [0] * 5
    s.mw = (100_000, 300_000, 1_000_000, 10_000_000, 60_000_000)
    s.last_mid = s.last_dir = s.last_chg_us = 0
    s.TRIM_EV = s.TRIM_MID = 10000
    s.COEF2, s.INTERCEPT = None, 0.
    s.CL_TH, s.CL_TAU_US, s.CL_MIN = 1, 500000, 20
    s.cl_t = s.cl_b = s.cl_s = 0
    s.flow_sums, s.flow_vol1s = [0] * 5, 0
    return s


def features(s, *args):
    values = []
    class Coefficient:
        def __mul__(self, value):
            values.append(value)
            return 0.
    s.COEF = [Coefficient() for _ in range(25)]
    s._features(*args)
    return values


def source(cls):
    text = textwrap.dedent(inspect.getsource(cls))
    if cls is AllTrades:
        text += '\n    def on_order_book_change(self, snapshot, trades):\n        now = snapshot.timestamp_us\n        self._ingest_flow(now, trades)\n'
    return 'FEATS = ' + repr(hb25.FEATURES) + '\n' + text


class Compat(unittest.TestCase):
    def test_annotated_features_cannot_bypass_refitting_or_model_provenance(self):
        annotated = source(Baseline).replace('FEATS = ', 'FEATS: tuple = ', 1)
        self.assertEqual(resolve_fit(annotated, EvaluationSpec()), 'hb25-ols-v1')
        with self.assertRaisesRegex(ValueError, 'provenance'):
            resolve_fit(annotated, EvaluationSpec(fit='fixed'))
        self.assertEqual(resolve_fit(annotated, EvaluationSpec(fit='fixed', model_available_us=1350000000)), 'fixed')
        with self.assertRaises(ValueError):
            resolve_fit(source(Baseline) + '\nFEATS = ()\n', EvaluationSpec())

    def test_known_variants_select_the_correct_recipe_and_unknown_edits_fail(self):
        self.assertEqual(resolve_fit(source(Baseline), EvaluationSpec()), 'hb25-ols-v1')
        self.assertEqual(resolve_fit(source(Astra), EvaluationSpec()), 'hb25-ols-v1')
        self.assertEqual(resolve_fit(source(AllTrades), EvaluationSpec()), 'hb25-all-trades-ols-v1')
        for text in (source(Astra).replace('mid = (a1 + b1) * 0.5', 'mid = (a1 + b1) * 0.5 + 1'),
                     source(AllTrades).replace('self.ev_t.append(t.timestamp_us)', 'self.ev_t.append(now)'),
                     source(AllTrades).replace('        self._ingest_flow(now, trades)', '        if not snapshot.bids: return\n        self._ingest_flow(now, trades)')):
            with self.assertRaises(ValueError):
                resolve_fit(text, EvaluationSpec())
        with self.assertRaises(ValueError):
            resolve_fit(source(AllTrades), EvaluationSpec(fit='hb25-ols-v1'))

    def test_astra_risk_state_does_not_change_any_predictive_feature(self):
        baseline, astra = state(Baseline), state(Astra)
        for i, now in enumerate((0, 20000, 100000, 300000, 2000000, 20000000, 70000000)):
            trades = [SimpleNamespace(taker_owner='market', quantity=30+i, book_side='ask', timestamp_us=now)]
            args = (now, 100+i, 102+i, 100, 150, 20, 30, 1, 1, trades)
            np.testing.assert_array_equal(features(baseline, *args), features(astra, *args))
        self.assertGreater(astra.cl_b, 0)

    def test_all_trades_adapter_matches_online_features_with_empty_books_and_old_executions(self):
        def snapshot(now, valid=True, shift=0):
            order = lambda price, quantity: SimpleNamespace(price=price, quantity=quantity)
            return SimpleNamespace(timestamp_us=now, bids=[order(100+shift, 100), order(99+shift, 20)],
                                   asks=[order(102+shift, 150), order(103+shift, 30)] if valid else [])
        trade = lambda ts, side, qty: SimpleNamespace(timestamp_us=ts, taker_owner='market', book_side=side, quantity=qty)
        events = [(snapshot(100000), [trade(90000, 'ask', 30)]),
                  (snapshot(150000, False), [trade(140000, 'bid', 70)]),
                  (snapshot(200000, shift=1), [trade(180000, 'ask', 40)]),
                  (snapshot(280000, shift=1), []),
                  (snapshot(300000, shift=2), [trade(300000, 'bid', 20)]),
                  (snapshot(500000, shift=3), [trade(500000, 'ask', 999)])]
        class Engine:
            def __init__(self, observer, config): self.observer = observer
            def run(self, data, **kwargs):
                for snap, trades in events:
                    if snap.timestamp_us < kwargs['end_us']:
                        self.observer.on_order_book_change(snap, trades)
        expected, online = [], state(AllTrades)
        for snap, trades in events[:-1]:
            online._ingest_flow(snap.timestamp_us, trades)
            if snap.asks:
                expected.append(features(online, snap.timestamp_us, snap.bids[0].price,
                                         snap.asks[0].price, 100, 150, 20, 30, 1, 1))
        with tempfile.TemporaryDirectory() as temporary, patch.object(hb25, 'ExchangeSimulator', Engine):
            cache = Path(temporary) / 'cache'
            hb25.prepare(Path('unused.csv'), cache, 400000, all_trades=True)
            actual = np.load(cache / 'features.npy')[:, 1:]
            np.testing.assert_allclose(actual, expected, rtol=1e-12, atol=1e-12)
            flow = np.load(cache / 'flow.npy')
            self.assertIn(140000, flow[:, 0])
            self.assertLess(flow[-1, 0], 400000)
            self.assertEqual(actual.shape, (4, 25))


if __name__ == '__main__':
    unittest.main()
