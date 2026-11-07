import json
import random
import unittest

import numpy as np

from consumer import (BLOCKS, BOOTSTRAP_US, GRID_US, SEED, TRAIN_END,
                      evaluate, paired_summary)
from ofi import BBO, EMPTY, GridPoint, Touch, aggregate_touch, causal_grid, event_ofi


class EventTests(unittest.TestCase):
    def test_bid_and_ask_formulas_and_ties(self):
        old = BBO(Touch(100, 10), Touch(102, 12))
        for new, expected in [(BBO(Touch(101, 7), old.ask), 7),
                              (BBO(Touch(99, 7), old.ask), -10),
                              (BBO(Touch(100, 15), old.ask), 5),
                              (BBO(old.bid, Touch(101, 8)), -8),
                              (BBO(old.bid, Touch(103, 8)), 12),
                              (BBO(old.bid, Touch(102, 15)), -3), (old, 0)]:
            with self.subTest(new=new):
                self.assertEqual(event_ofi(old, new), expected)

    def test_empty_sides_and_initialization(self):
        full = BBO(Touch(100, 10), Touch(102, 12))
        self.assertEqual(event_ofi(BBO(), full), -2)
        self.assertEqual(event_ofi(full, BBO()), 2)
        self.assertEqual(event_ofi(BBO(), BBO()), 0)
        self.assertEqual(event_ofi(full, BBO(EMPTY, full.ask)), -10)
        self.assertEqual(event_ofi(full, BBO(full.bid, EMPTY)), 12)
        with self.assertRaises(ValueError):
            Touch(None, 1)
        with self.assertRaises(ValueError):
            Touch(100, 0)

    def test_aggregated_touch_ignores_deeper_orders(self):
        self.assertEqual(aggregate_touch([(99, 90), (100, 3), (100, 4)], "bid"), Touch(100, 7))
        self.assertEqual(aggregate_touch([(103, 90), (102, 3), (102, 4)], "ask"), Touch(102, 7))
        self.assertEqual(aggregate_touch([], "ask"), EMPTY)
        with self.assertRaises(ValueError):
            aggregate_touch([(100, -1)], "bid")

    def test_generated_indicator_oracle_and_reflection(self):
        rng = random.Random(SEED)
        def touch():
            return EMPTY if rng.randrange(4) == 0 else Touch(rng.randrange(99, 104), rng.randrange(1, 50))
        def oracle(old, new):
            b0 = float('-inf') if old.bid.price is None else old.bid.price
            b1 = float('-inf') if new.bid.price is None else new.bid.price
            a0 = float('inf') if old.ask.price is None else old.ask.price
            a1 = float('inf') if new.ask.price is None else new.ask.price
            return ((b1 >= b0)*new.bid.quantity - (b1 <= b0)*old.bid.quantity
                    - (a1 <= a0)*new.ask.quantity + (a1 >= a0)*old.ask.quantity)
        def reflect(book):
            def reflected(t):
                return EMPTY if t.price is None else Touch(-t.price, t.quantity)
            return BBO(reflected(book.ask), reflected(book.bid))
        for _ in range(1000):
            old, new = BBO(touch(), touch()), BBO(touch(), touch())
            value = event_ofi(old, new)
            self.assertEqual(value, oracle(old, new))
            self.assertEqual(event_ofi(reflect(old), reflect(new)), -value)

    def test_event_ofi_is_not_sampled_endpoint_ofi(self):
        first = BBO(Touch(100, 10), Touch(102, 12))
        improved = BBO(Touch(101, 7), first.ask)
        last = BBO(Touch(100, 20), first.ask)
        grid = causal_grid([(10, first), (150_000, improved), (200_000, last)],
                           [100_000, 200_000])
        self.assertEqual(grid[1].event_ofi_cumulative-grid[0].event_ofi_cumulative, 0)
        self.assertEqual(event_ofi(first, last), 10)

    def test_tied_events_preserve_row_order_and_suffix_invariance(self):
        first, second = BBO(Touch(100, 10)), BBO(Touch(101, 7))
        prefix = [(10, first), (100_000, second), (100_000, first)]
        grid = causal_grid(prefix, [0, 100_000, 200_000])
        self.assertIsNone(grid[0].source_us)
        self.assertEqual(grid[1].bid, 100)
        self.assertEqual(grid[1].source_us, 100_000)
        self.assertEqual(grid[1].event_ofi_cumulative, 10)
        self.assertEqual(grid[1].event_ofi_cumulative, grid[2].event_ofi_cumulative)
        self.assertEqual(grid, causal_grid(prefix + [(300_000, BBO(Touch(999, 999)))],
                                          [0, 100_000, 200_000]))
        reversed_ties = causal_grid([(10, first), (100_000, first), (100_000, second)], [100_000])
        self.assertEqual(reversed_ties[0].bid, 101)
        with self.assertRaises(ValueError):
            causal_grid([(20, first), (10, second)], [100])


class ConsumerTests(unittest.TestCase):
    def test_all_blocks_horizons_purge_pairing_and_known_target(self):
        points = [GridPoint(t, t, 100+i, 102+i, 6, 4, i)
                  for i, t in enumerate(range(GRID_US, TRAIN_END, GRID_US))]
        result = evaluate(points, replicates=32)
        self.assertEqual(len(result['rows']), 9)
        for row in result['rows']:
            offset = row['horizon_us']//GRID_US
            expected = (23998 if row['block'] == 1 else 23999)-offset
            self.assertEqual(row['paired_count'], expected)
            for feature in ('event_ofi', 'touch_imbalance'):
                self.assertEqual(row[feature]['count'], expected)
                self.assertEqual(row[feature]['mean_signed_target'], offset)
                self.assertEqual(row[feature]['positive_count'], expected)
                self.assertIsNone(row[feature]['correlation'])
            self.assertEqual(row['paired_difference']['mean_signed_target']['estimate'], 0)
        json.dumps(result, allow_nan=False)

    def test_missing_endpoints_and_source_validation(self):
        points = [GridPoint(t, t, 100, 102, 6, 4, i)
                  for i, t in enumerate(range(100_000, 1_100_000, 100_000))]
        points[4] = GridPoint(500_000, 500_000, None, 102, 0, 4, 7)
        result = evaluate(points, replicates=8)
        row = result['rows'][0]
        self.assertEqual(row['missing_current_bbo_count'], 1)
        self.assertEqual(row['paired_count'], 6)
        self.assertEqual(row['event_ofi']['count'], row['touch_imbalance']['count'])
        with self.assertRaisesRegex(ValueError, 'noncausal'):
            evaluate([GridPoint(100_000, 100_001, 100, 102, 1, 1, 0)], replicates=8)
        with self.assertRaisesRegex(ValueError, 'train-only'):
            evaluate([GridPoint(TRAIN_END, TRAIN_END, 100, 102, 1, 1, 0)], replicates=8)
        with self.assertRaisesRegex(ValueError, 'contiguous'):
            evaluate(points[::2], replicates=8)
        with self.assertRaisesRegex(ValueError, 'missing or empty'):
            evaluate([], replicates=8)

    def test_bootstrap_matches_direct_cluster_resampling(self):
        start = BLOCKS[1][0]
        times = np.array([start+c*BOOTSTRAP_US+k for c in range(40) for k in (1, 2)])
        x = np.array([(i % 7)-3 for i in range(80)], dtype=float)
        y = np.array([(i % 11)-4 for i in range(80)], dtype=float)
        result = paired_summary(x, x, y, times, start, replicates=64)
        rng = np.random.default_rng(SEED)
        signed, corr = [], []
        for _ in range(64):
            sampled = rng.integers(0, 40, 40)
            indices = np.array([i for c in sampled for i in (2*c, 2*c+1)])
            signed.append(np.mean(np.sign(x[indices])*y[indices]))
            corr.append(np.corrcoef(x[indices], y[indices])[0, 1])
        for key, values in [('mean_signed_target', signed), ('correlation', corr)]:
            actual = result['event_ofi']['ci95'][key]
            self.assertAlmostEqual(actual['low'], np.quantile(values, .025))
            self.assertAlmostEqual(actual['high'], np.quantile(values, .975))
            self.assertEqual(actual['valid_replicates'], 64)
            self.assertEqual(result['paired_difference'][key]['estimate'], 0)
        self.assertAlmostEqual(result['event_ofi']['correlation'], np.corrcoef(x, y)[0, 1])
        self.assertEqual(result, paired_summary(x, x, y, times, start, replicates=64))

    def test_empty_and_constant_bootstrap_report_undefined_correlation(self):
        empty = np.array([])
        result = paired_summary(empty, empty, empty, empty, BLOCKS[0][0], replicates=8)
        self.assertEqual(result['event_ofi']['count'], 0)
        self.assertIsNone(result['event_ofi']['mean_signed_target'])
        self.assertEqual(result['event_ofi']['ci95']['correlation']['valid_replicates'], 0)
        json.dumps(result, allow_nan=False)
        times = np.array([BLOCKS[0][0]+i*1_000_000 for i in range(100)])
        varying = np.arange(100, dtype=float)
        constant = np.full(100, .2)
        result = paired_summary(constant, constant, varying, times, BLOCKS[0][0], replicates=8)
        self.assertIsNone(result['event_ofi']['correlation'])
        self.assertEqual(result['event_ofi']['ci95']['correlation']['valid_replicates'], 0)
        self.assertEqual(result['event_ofi']['mean_signed_target'], 49.5)


if __name__ == '__main__':
    unittest.main()
