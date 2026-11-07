"""Block attribution: value relationships that must hold for any series."""
import random
import unittest

from dashboard.analysis import attribution, edges, market_blocks, run_blocks

S = 1_000_000


def market(seconds, seed):
    rng = random.Random(seed)
    mid, points = 10000.0, []
    for t in range(1, seconds + 1):
        mid += rng.choice((-1, -0.5, 0, 0.5, 1))
        points.append({'timestamp_us': t * S, 'mid': None if rng.random() < 0.02 else mid, 'spread': rng.choice((1, 2)),
                       'imbalance': rng.uniform(-1, 1), 'bid_visible': 100, 'ask_visible': 90,
                       'signed_volume': rng.randint(-50, 50), 'volume': rng.randint(0, 80), 'trades': rng.randint(0, 5),
                       'ofi': rng.randint(-100, 100)})
    return points


def logs(seconds, start, seed):
    rng = random.Random(seed)
    pnl, fills, inventory = [], [], 0
    value = 0.0
    for t in range(start, seconds + 1):
        value += rng.randint(-20, 20)
        pnl.append({'timestamp_us': t * S + 7, 'pnl': value})
        if rng.random() < 0.3:
            side = rng.choice('BA')
            inventory += 1 if side == 'B' else -1
            fills.append({'timestamp_us': t * S + 3, 'side': side, 'quantity': 1, 'inventory': inventory, 'price': 1})
    return {'pnl': pnl, 'fills': fills}


class AnalysisProperties(unittest.TestCase):
    def test_edges_partition_any_interval(self):
        rng = random.Random(1)
        for _ in range(200):
            t0 = rng.randint(0, 10_000) * 1000
            t1 = t0 + rng.randint(1, 5_000_000_000)
            for seconds in (60, 300, 900):
                bounds = edges(t0, t1, seconds)
                self.assertEqual((bounds[0], bounds[-1]), (t0, t1))
                self.assertTrue(all(a < b for a, b in zip(bounds, bounds[1:])))
                self.assertTrue(all(b % (seconds * S) == 0 for b in bounds[1:-1]))

    def test_block_sums_telescope_to_window_totals(self):
        for seed in range(25):
            points = market(1800, seed)
            run = logs(1800, 5, seed)
            t0, t1 = random.Random(seed).randint(0, 200) * S + 123, 1800 * S
            blocks, summary = attribution(points, {'r': run}, t0, t1, 60)
            inside = [p for p in points if t0 < p['timestamp_us'] <= t1]
            self.assertEqual(sum(b['flow'] for b in blocks), sum(p['signed_volume'] for p in inside))
            self.assertEqual(sum(b['ofi'] for b in blocks), sum(p['ofi'] for p in inside))
            self.assertEqual(sum(b['samples'] for b in blocks), len(inside))
            # Block PnL telescopes to the window change of the last sample <= each boundary.
            def at(t):
                prior = [p['pnl'] for p in run['pnl'] if p['timestamp_us'] <= t]
                return prior[-1] if prior else 0.0
            self.assertAlmostEqual(sum(b['runs']['r']['pnl'] for b in blocks), at(t1) - at(t0))
            fills = [f for f in run['fills'] if t0 <= f['timestamp_us'] < t1]
            self.assertEqual(sum(b['runs']['r']['fills'] for b in blocks), len(fills))
            self.assertEqual(sum(b['runs']['r']['net'] for b in blocks),
                             sum(1 if f['side'] == 'B' else -1 for f in fills))
            # Block returns telescope too, wherever the quote exists at both ends.
            valid = [b for b in blocks if b['ret'] is not None]
            for a, b in zip(valid, valid[1:]):
                if a['end_us'] == b['start_us'] and a['mid_close'] is not None:
                    self.assertEqual(a['mid_close'], b['mid_open'])
            for b in blocks:
                if b['high'] is not None:
                    self.assertLessEqual(b['low'], b['mid_close'])
                    self.assertGreaterEqual(b['high'], b['mid_close'])
            self.assertIn(summary['r']['worst_block'], [b['start_us'] for b in blocks])

    def test_momentum_is_previous_block_return_and_stress_is_two_sigma(self):
        points = market(3600, 7)
        blocks = market_blocks(points, 0, 3600 * S, 60)
        self.assertIsNone(blocks[0]['momentum'])
        for a, b in zip(blocks, blocks[1:]):
            self.assertEqual(b['momentum'], a['ret'])
        for b in blocks:
            self.assertEqual(b['stress'] is not None, abs(b['z']) >= 2)

    def test_directional_strategy_has_high_correlation_flat_has_none(self):
        points = market(3600, 3)
        mids = {p['timestamp_us']: p['mid'] for p in points if p['mid'] is not None}
        long = {'pnl': [{'timestamp_us': t, 'pnl': 10 * (m - 10000)} for t, m in sorted(mids.items())], 'fills': []}
        flat = {'pnl': [{'timestamp_us': t, 'pnl': 0.0} for t in sorted(mids)], 'fills': []}
        _, summary = attribution(points, {'long': long, 'flat': flat}, 0, 3600 * S, 60)
        self.assertGreater(summary['long']['corr_ret'], 0.95)
        self.assertAlmostEqual(summary['long']['beta_ret'], 10, delta=1)
        self.assertIsNone(summary['flat']['corr_ret'])

    def test_run_without_samples_before_block_counts_zero_and_rejects_bad_block(self):
        run = {'pnl': [{'timestamp_us': 120 * S, 'pnl': 5.0}], 'fills': []}
        rows = run_blocks(run, edges(0, 180 * S, 60))
        self.assertEqual([r['pnl'] for r in rows], [0.0, 5.0, 0.0])
        with self.assertRaises(ValueError):
            attribution([], {}, 0, S, 61)


if __name__ == '__main__':
    unittest.main()
