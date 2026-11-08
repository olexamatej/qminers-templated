import csv
import gzip
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np
import pandas as pd

from tools.profile_data import HEADER, ProfileFeed, build, dips, features, normalize
from simulator.simulator import ExchangeSimulator, SimulationConfig


class ProfileDataTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def tape(self, rows, compressed=False):
        path = self.root / ('input.csv.gz' if compressed else 'input.csv')
        opener = gzip.open if compressed else open
        with opener(path, 'wt', newline='') as stream:
            writer = csv.writer(stream)
            writer.writerow(HEADER)
            writer.writerows(rows)
        return path

    def fixture(self):
        return [
            [0, 'Insert', 'bid', 'B', 10, 99, 'G'],
            [0, 'Insert', 'ask', 'A', 20, 101, 'G'],
            [1, 'Insert', 'ioc', 'B', 3, 102, 'F'],
            [1, 'Insert', 'bid2', 'B', 5, 100, 'G'],
            [2.5, 'Cancel', 'bid2', '', '', '', ''],
            [3, 'Cancel', 'ask', '', '', '', ''],
            [4, 'Insert', 'ask2', 'A', 20, 103, 'G'],
            [5.1, 'Cancel', 'unknown', '', '', '', ''],
            [6, 'Insert', 'excluded', 'B', 1, 100, 'G'],
        ]

    def test_native_matching_exact_time_grid_gap_and_prefix(self):
        source = self.tape(self.fixture(), compressed=True)
        out = self.root / 'pack'
        summary = build(source, out, end_s=6, allow_python=True)
        frame = pd.read_csv(out / 'grid_1s.csv.gz')
        self.assertEqual(frame.t_s.tolist(), [1, 2, 3, 4, 5])
        first = frame.iloc[0]
        self.assertEqual(first.mid, 100.5)  # both events at 1 s included
        self.assertEqual(first.volume, 3)  # IOC matches at resting ask, remainder never rests
        self.assertEqual(first.ask_lots_0, 17)
        self.assertEqual(first.bid_lots_0, 5)
        self.assertEqual(first.mid_high, 100.5)
        self.assertEqual(first.mid_low, 100)
        self.assertTrue(np.isnan(frame.iloc[2].mid))
        self.assertTrue(np.isnan(frame.iloc[3].delta_mid_ticks))
        self.assertEqual(frame.iloc[4].delta_mid_ticks, 0)
        manifest = json.loads((out / 'manifest.json').read_text())
        self.assertEqual(manifest['quality_prefix']['events'], 8)
        events = pd.read_csv(out / 'events.csv.gz', dtype={'order_id': str})
        self.assertNotIn('excluded', events.order_id.tolist())
        self.assertEqual(summary['missing_mid_samples'], 1)
        with np.load(out / 'grid_1s.npz', allow_pickle=False) as arrays:
            np.testing.assert_allclose(arrays['mid'], frame.mid, equal_nan=True)
        self.assertIn('plotly', (out / 'overview.html').read_text())
        with self.assertRaisesRegex(ValueError, 'already exists'):
            build(source, out, end_s=6, allow_python=True)

    def test_unsorted_and_bad_insert_fail_with_line(self):
        for rows, message in [
            ([[1, 'Cancel', 1, '', '', '', ''], [0, 'Cancel', 2, '', '', '', '']], 'CSV line 3'),
            ([[0, 'Insert', 1, 'B', -1, 100, 'G']], 'CSV line 2'),
            ([['NaN', 'Cancel', 1, '', '', '', '']], 'CSV line 2'),
            ([[0.0000001, 'Cancel', 1, '', '', '', '']], 'CSV line 2'),
        ]:
            with self.subTest(rows=rows):
                source = self.tape(rows)
                with self.assertRaisesRegex(ValueError, message):
                    normalize(source, self.root / 'replay.csv', self.root / 'events.csv.gz', 6000000)

    def test_drawdown_recovery_and_no_gap_bridging(self):
        frame = features(pd.DataFrame({'t_s': np.arange(1, 20),
                                       'mid': [100, 98, 95, 99, 100, 97, np.nan, 90, 91] + [91] * 10}))
        episodes = dips(frame)
        self.assertEqual(episodes.depth_ticks.tolist(), [5, 3])
        self.assertEqual(episodes.recovered.tolist(), [True, False])
        self.assertEqual(episodes.iloc[0].recovery_s, 5)
        self.assertEqual(episodes.iloc[1].underwater_s, 1)
        self.assertTrue(np.isnan(frame.iloc[7].delta_mid_ticks))
        self.assertTrue(np.isnan(frame.iloc[16].rv_10s_ticks_per_sqrt_s))
        self.assertTrue(np.isfinite(frame.iloc[17].rv_10s_ticks_per_sqrt_s))

    def test_long_idle_gap_counts_and_no_eof_extension(self):
        source = self.tape(self.fixture()[:2] + [[4.5, 'Cancel', 'unknown', '', '', '', '']])
        feed = ProfileFeed()
        ExchangeSimulator(feed, SimulationConfig()).run(source)
        feed._flush(4500001)
        self.assertEqual([r['t_s'] for r in feed.rows], [1, 2, 3, 4])
        self.assertEqual([r['events'] for r in feed.rows], [2, 0, 0, 0])
        self.assertEqual([r['mid_high'] for r in feed.rows], [100] * 4)

    def test_no_two_sided_quotes_stays_missing(self):
        source = self.tape([[0, 'Insert', 1, 'B', 2, 99, 'G'],
                            [2.5, 'Cancel', 'unknown', '', '', '', '']])
        summary = build(source, self.root / 'empty-quotes', end_s=3, allow_python=True)
        self.assertEqual(summary['missing_mid_samples'], 2)
        self.assertIsNone(summary['max_drawdown_ticks'])
        self.assertEqual(summary['largest_dips'], [])


if __name__ == '__main__':
    unittest.main()
