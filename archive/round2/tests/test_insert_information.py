import importlib.util
import unittest
import tempfile
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from simulator.models import BookOrderView, OrderBookSnapshot, Side
from simulator.simulator import ExchangeSimulator, SimulationConfig

ROOT = Path(__file__).resolve().parents[1] / 'experiments/r2-20261107-222100z-insert-information'


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


BASE = module(ROOT / 'baseline.py', 'information_baseline')
CANDIDATE = module(ROOT / 'strategy.py', 'information_candidate')
DIAG = module(ROOT / 'diagnose.py', 'information_diagnostic')


def order(oid, side, price, quantity=10):
    return BookOrderView(str(oid), side, price, quantity, 'market')


def snapshot(ts, extra=(), bid=99, ask=101):
    bids = [order(1, Side.BUY, bid)]
    asks = [order(2, Side.SELL, ask)]
    for item in extra:
        (bids if item.side == Side.BUY else asks).append(item)
    return OrderBookSnapshot(ts, bids, asks)


def observer(cls, enabled):
    s = cls()
    s.INFO_MODE = enabled
    s.QUOTE = s.TAKE_TH = s.SNIPE = s.IMPJ_K = 0
    s.start_recording()
    return s


class InsertInformationTests(unittest.TestCase):
    def test_disabled_and_zero_correction_preserve_real_order_trace(self):
        observations = []
        for cls, enabled in ((BASE.InsertFairMM, 0), (CANDIDATE.InsertFairMM, 0),
                             (CANDIDATE.InsertFairMM, 1)):
            class Trace(cls):
                def __init__(self):
                    super().__init__()
                    self.INFO_MODE = enabled
                    self.trace = []

                def send_order(self, request):
                    self.trace.append(('send', request.side, request.price, request.quantity, request.order_type))
                    return super().send_order(request)

                def cancel_order(self, oid):
                    self.trace.append(('cancel', oid))
                    return super().cancel_order(oid)

                def modify_order(self, oid, quantity):
                    self.trace.append(('modify', oid, quantity))
                    return super().modify_order(oid, quantity)

            s = Trace()
            with tempfile.TemporaryDirectory() as tmp:
                tape = Path(tmp) / 'synthetic.csv'
                tape.write_text('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n'
                                '0,Insert,1,B,100,150,G\n0.001,Insert,2,A,100,151,G\n'
                                '0.002,Insert,9,B,100,99,G\n0.003,Insert,10,B,100,100,G\n'
                                '0.004,Cancel,1,,,,\n0.006,Insert,11,A,100,152,G\n')
                cfg = SimulationConfig(public_depth=20,max_position=100,max_potential_position=1000,
                                       position_breach_penalty_per_second=10000,order_accept_delay_ms=5)
                result = ExchangeSimulator(s,cfg).run(tape)
            observations.append((s.trace, result.pnl, result.cash, result.inventory,
                                 result.fills, result.traded_volume, result.breach_penalty))
        self.assertTrue(observations[0][0])
        self.assertEqual(observations[0],observations[1])
        self.assertEqual(observations[0],observations[2])

    def test_disabled_and_zero_correction_preserve_baseline_predictions(self):
        streams = [observer(BASE.InsertFairMM, 0), observer(CANDIDATE.InsertFairMM, 0),
                   observer(CANDIDATE.InsertFairMM, 1)]
        deep = order(3, Side.BUY, 97)
        tape = [snapshot(0), snapshot(10000, [deep]), snapshot(20000), snapshot(110000), snapshot(510000)]
        for s in streams:
            for snap in tape:
                s.on_order_book_change(snap, [])
        self.assertEqual(streams[0].rec, streams[1].rec)
        self.assertEqual(streams[0].rec, streams[2].rec)
        self.assertEqual(streams[0].pred, streams[2].pred)

    def test_inside_view_disappearance_and_inclusive_expiry(self):
        s = observer(CANDIDATE.InsertFairMM, 1)
        s.on_order_book_change(snapshot(0), [])
        s.on_order_book_change(snapshot(10000, [order(3, Side.BUY, 97)]), [])
        s.on_order_book_change(snapshot(20000), [])
        self.assertEqual(s.info_entries[0][6:8], [2, 0])
        self.assertNotEqual(s.info_x[2], 0)
        self.assertNotEqual(s.info_x[6], 0)
        s.on_order_book_change(snapshot(110000), [])
        self.assertEqual(s.info_x[2], 0)
        self.assertNotEqual(s.info_x[6], 0)
        s.on_order_book_change(snapshot(510000), [])
        self.assertEqual(s.info_x, [0] * 12)

    def test_partial_fill_disappearance_is_not_confirmed_full_fill(self):
        s = observer(CANDIDATE.InsertFairMM, 1)
        s.on_order_book_change(snapshot(0), [])
        s.on_order_book_change(snapshot(10000, [order(3, Side.BUY, 97)]), [])
        s.on_order_book_change(snapshot(20000), [SimpleNamespace(maker_order_id='3', quantity=4, taker_owner='market', book_side='bid')])
        self.assertEqual(s.info_entries[0][6], 2)
        self.assertEqual(s.info_x[0], 0)
        s.on_order_book_change(snapshot(30000), [SimpleNamespace(maker_order_id='3', quantity=6, taker_owner='market', book_side='bid')])
        self.assertEqual(s.info_entries[0][6], 1)
        self.assertNotEqual(s.info_x[0], 0)
        self.assertEqual(s.info_x[2], 0)

    def test_depth_boundary_is_censored_and_return_is_visible(self):
        s = observer(CANDIDATE.InsertFairMM, 1)
        old = order(3, Side.BUY, 97)
        s.on_order_book_change(snapshot(0), [])
        s.on_order_book_change(snapshot(10000, [old]), [])
        s.on_order_book_change(snapshot(20000, bid=117, ask=119), [])
        self.assertEqual(s.info_entries[0][6], 3)
        self.assertEqual(s.info_x[:8], [0] * 8)
        s.on_order_book_change(snapshot(30000, [old]), [])
        self.assertEqual(s.info_entries[0][6], 0)

    def test_future_suffix_cannot_change_recorded_prefix(self):
        traces = []
        for future in (snapshot(20000), snapshot(20000, [order(4, Side.SELL, 103)])):
            s = observer(CANDIDATE.InsertFairMM, 1)
            prefix = []
            for snap in [snapshot(0), snapshot(10000, [order(3, Side.BUY, 97)])]:
                s.on_order_book_change(snap, [])
                prefix.append((s.pred, tuple(s.info_x)))
            s.on_order_book_change(future, [])
            traces.append(prefix)
        self.assertEqual(traces[0], traces[1])

    def test_residual_model_export_matches_projection_without_future_fit(self):
        rng = np.random.default_rng(611)
        x = rng.normal(size=(200, 15))
        z = rng.normal(size=(200, 4)) + x[:, :4]
        y = .3 * z[:, 0] - .2 * z[:, 1] + x[:, 0]
        tr = np.arange(200) < 100
        baseline, delta, weights = DIAG.fit_correction(x, z, y, tr)
        exported = np.column_stack([x, z, np.ones(200)]) @ weights
        np.testing.assert_allclose(delta, exported, atol=1e-12)
        changed = y.copy()
        changed[~tr] += 1000
        _, _, other = DIAG.fit_correction(x, z, changed, tr)
        np.testing.assert_array_equal(weights, other)
        self.assertGreater(np.std(delta), .1)


if __name__ == '__main__':
    unittest.main()
