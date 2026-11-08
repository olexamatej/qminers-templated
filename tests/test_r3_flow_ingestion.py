"""Regression coverage for trade loss on incomplete market books in C003/C006."""
from pathlib import Path
from types import SimpleNamespace as N
import unittest
from simulator.main import load_strategy_from_file

ROOT = Path(__file__).resolve().parents[1]
STRATEGIES = ('hybrid_mm_r3_regime_fv.py', 'hybrid_mm_r3_regime_fv_dmr.py')


def trade(time, quantity, side='ask', owner='market'):
    return N(timestamp_us=time, quantity=quantity, book_side=side, taker_owner=owner, maker_owner="market", maker_order_id="3")


def snapshot(time, bid=True, ask=True):
    def order(price, oid):
        return N(price=price, order_id=oid, quantity=100, owner='market')
    return N(timestamp_us=time, bids=[order(100, '1')] if bid else [],
             asks=[order(101, '2')] if ask else [])


class FlowIngestionTests(unittest.TestCase):
    def load(self, name):
        s = load_strategy_from_file(ROOT / 'strategies' / name)
        s.FV_MODE = 0
        s.send_order = lambda order: 'test-order'
        s.cancel_order = lambda oid: None
        s.now_us = lambda: 2_000_000
        return s

    def test_incomplete_book_consumes_immediately_and_once(self):
        for name in STRATEGIES:
            for bid, ask in ((False, True), (True, False), (False, False)):
                with self.subTest(name=name, bid=bid, ask=ask):
                    s = self.load(name)
                    canceled = []
                    s._cancel_all = lambda: canceled.append(True)
                    s.on_order_book_change(snapshot(2_000_000, bid, ask),
                                           [trade(1_950_000, 70), trade(1_970_000, 20, 'bid'),
                                            trade(1_980_000, 99, owner='user')])
                    self.assertEqual(canceled, [True])
                    self.assertEqual((s.cf, s.cv), (50, 90))
                    self.assertEqual(s.ev_t[1:], [1_950_000, 1_970_000])
                    self.assertEqual(s.flow_sums, [50]*5)
                    s.on_order_book_change(snapshot(2_010_000), [])
                    self.assertEqual((s.cf, s.cv), (50, 90))
                    self.assertEqual(s.flow_vol1s, 90)

    def test_original_timestamps_and_exact_window_boundaries(self):
        for name in STRATEGIES:
            with self.subTest(name=name):
                s = self.load(name)
                s._ingest_flow(20_000_000, [trade(10_000_000, 900),
                    trade(10_000_001, 1), trade(17_000_000, 100),
                    trade(19_000_000, 10), trade(19_700_000, 3),
                    trade(19_900_000, 2), trade(19_900_001, 4, 'bid')])
                self.assertEqual(s.flow_sums, [-4, -2, 1, 11, 112])
                self.assertEqual(s.flow_vol1s, 9)
                s._ingest_flow(30_000_001, [])
                self.assertEqual(s.flow_sums, [0]*5)
                self.assertEqual(s.flow_vol1s, 0)

    def test_features_never_ingest_twice(self):
        for name in STRATEGIES:
            with self.subTest(name=name):
                s = self.load(name)
                s._ingest_flow(2_000_000, [trade(1_990_000, 100)])
                args = (2_000_000, 100, 101, 100, 100, 0, 0, 1, 1)
                first = s._features(*args)
                self.assertEqual(first, s._features(*args))
                self.assertEqual((s.cf, s.cv, len(s.ev_t)), (100, 100, 2))

    def test_valid_book_matches_original_when_trade_times_equal_callback(self):
        main_root = ROOT
        for name, exp in zip(STRATEGIES, ('031000z-c003', '031001z-c006')):
            with self.subTest(name=name):
                original = load_strategy_from_file(main_root / 'experiments' /
                    ('r3-20261108-' + exp + '-all-trades') / 'baseline.py')
                corrected = self.load(name)
                for now, trades in ((2_000_000, [trade(2_000_000, 20), trade(2_000_000, 5, 'bid')]),
                                    (2_100_000, []), (3_100_000, [trade(3_100_000, 7)]),
                                    (15_000_000, [])):
                    expected = original._features(now, 100, 101, 100, 100, 20, 30, 1, 1, trades)
                    corrected._ingest_flow(now, trades)
                    actual = corrected._features(now, 100, 101, 100, 100, 20, 30, 1, 1)
                    self.assertEqual(actual, expected)


if __name__ == '__main__':
    unittest.main()
