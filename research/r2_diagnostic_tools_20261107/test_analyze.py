import random
import unittest
from pathlib import Path

from research.r2_diagnostic_tools_20261107.analyze import analyze, read_fills

HERE = Path(__file__).parent


class OfflineDiagnosticsTests(unittest.TestCase):
    def test_known_cross_zero_fifo_and_time_weighting(self):
        result = analyze(read_fills(HERE / 'fixture.csv'), 0, 10_000_000)
        self.assertEqual(result['time_at_inventory_us'], {0: 5_000_000, 100: 2_000_000, -100: 3_000_000})
        self.assertEqual((result['mean_inventory'], result['mean_abs_inventory']), (-10, 50))
        self.assertEqual(result['edge_time_fraction'], 0.5)
        self.assertEqual([e['duration_us'] for e in result['edge_episodes']], [2_000_000, 3_000_000])
        self.assertEqual(result['fills']['cross_zero_fill_matches'], 1)
        self.assertEqual(result['fills']['maker_reduce_lots'], 100)
        self.assertEqual(result['fills']['maker_increase_lots'], 100)
        self.assertEqual(result['fills']['distinct_filled_order_ids'], 3)
        self.assertEqual(result['cash'], 300)
        for side, pnl, hold in [('long', 200, 2_000_000), ('short', 100, 3_000_000)]:
            self.assertEqual(result['fifo'][side]['realized_fifo_pnl'], pnl)
            self.assertEqual(result['fifo'][side]['pnl_per_closed_lot'], pnl / 100)
            self.assertEqual(result['fifo'][side]['quantity_weighted_holding_us'], hold)
        self.assertEqual(result['open_lots'], [])

    def test_partial_fifo_and_censoring(self):
        fills = [dict(time=t, quantity=q, price=p, sign=s, role='taker', order_id=str(t))
                 for t, q, p, s in [(0, 2, 10, 1), (1, 3, 20, 1), (2, 4, 30, -1)]]
        result = analyze(fills, 0, 3)
        self.assertEqual([t['pnl'] for t in result['round_trips']], [40, 20])
        self.assertEqual(result['fifo']['long']['quantity_weighted_holding_us'], 1.5)
        self.assertEqual(result['open_lots'][0]['quantity'], 1)
        self.assertEqual(result['open_lots'][0]['age_at_end_us'], 2)
        self.assertTrue(result['open_lots'][0]['right_censored'])

    def test_seeded_accounting_and_time_scale_properties(self):
        rng = random.Random(20261107)
        for _ in range(100):
            fills = [dict(time=i, quantity=rng.randint(1, 200), sign=rng.choice((-1, 1)),
                          price=rng.randint(1, 100), role=rng.choice(('maker', 'taker')), order_id=str(i))
                     for i in range(30)]
            result = analyze(fills, 0, 35)
            realized = sum(s['realized_fifo_pnl'] for s in result['fifo'].values())
            basis = sum(lot['sign'] * lot['quantity'] * lot['price'] for lot in result['open_lots'])
            self.assertEqual(result['cash'] + basis, realized)
            self.assertEqual(sum(lot['sign'] * lot['quantity'] for lot in result['open_lots']), result['final_inventory'])
            self.assertEqual(sum(result['time_at_inventory_us'].values()), 35)
            scaled = analyze([dict(f, time=f['time'] * 7) for f in fills], 0, 245)
            self.assertEqual(scaled['mean_inventory'], result['mean_inventory'])
            self.assertEqual(scaled['mean_abs_inventory'], result['mean_abs_inventory'])
            self.assertEqual([t['holding_us'] for t in scaled['round_trips']], [7 * t['holding_us'] for t in result['round_trips']])
            mirrored = analyze([dict(f, sign=-f['sign'], price=101-f['price']) for f in fills], 0, 35)
            self.assertEqual(mirrored['fifo']['short']['realized_fifo_pnl'], result['fifo']['long']['realized_fifo_pnl'])
            self.assertEqual(mirrored['fifo']['long']['realized_fifo_pnl'], result['fifo']['short']['realized_fifo_pnl'])

    def test_window_and_order_rejected(self):
        fills = list(read_fills(HERE / 'fixture.csv'))
        for start, end, rows in [(0, 0, []), (2_000_000, 10_000_000, fills),
                                 (0, 5_000_000, fills), (0, 10_000_000, list(reversed(fills)))]:
            with self.assertRaises(ValueError):
                analyze(rows, start, end)


if __name__ == '__main__':
    unittest.main()
