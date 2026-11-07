"""Synthetic fixtures only: no raw tape, cache, tracker or external artifacts."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

import analysis as a


def series(times, mids, bid=None, ask=None, missing=None):
    t = np.asarray(times, dtype=np.int64)
    return a.CausalSeries(t, t.copy(), np.asarray(mids, float),
                          np.asarray(bid if bid is not None else [3] * len(t), float),
                          np.asarray(ask if ask is not None else [1] * len(t), float),
                          np.asarray(missing if missing is not None else [False] * len(t)))


class TouchTests(unittest.TestCase):
    def test_summed_best_quantities_and_empty_sides(self):
        # Three bid orders of 2,3,4 versus two ask orders of 1,2 at the touch.
        self.assertEqual(a.touch_imbalance(np.array([2+3+4]), np.array([1+2]))[0], 0.5)
        result = a.touch_imbalance(np.array([0, 1, -1, np.nan]), np.array([1, 0, 1, 1]))
        self.assertTrue(np.isnan(result).all())

    def test_scale_side_swap_bounds_properties(self):
        rng = np.random.default_rng(91)
        bid, ask = rng.integers(1, 10000, size=(2, 1000))
        x = a.touch_imbalance(bid, ask)
        np.testing.assert_allclose(a.touch_imbalance(13*bid, 13*ask), x)
        np.testing.assert_allclose(a.touch_imbalance(ask, bid), -x)
        self.assertTrue((abs(x) < 1).all())
        np.testing.assert_array_equal(a.touch_imbalance(bid, bid), 0)


class TargetTests(unittest.TestCase):
    def test_asof_not_nearest_and_missing_not_backfilled(self):
        s = series([100_000, 250_000, 500_000], [100, 104, 999], missing=[False, True, False])
        y, _ = a.asof_targets(s, 100_000, a.TRAIN_END_US)
        self.assertEqual(y[0], 0)  # 200ms as-of is 100ms, never 250ms.
        self.assertTrue(np.isnan(y[1]))
        s2 = series([100_000, 250_000, 500_000], [100, 104, 999])
        y2, _ = a.asof_targets(s2, 200_000, a.TRAIN_END_US)
        self.assertEqual(y2[0], 4)

    def test_missing_future_endpoint_is_rejected(self):
        s = series([100_000, 200_000, 300_000], [100, 800, 900], missing=[False, True, False])
        y, flags = a.asof_targets(s, 100_000, a.TRAIN_END_US)
        self.assertTrue(np.isnan(y[0]))
        self.assertTrue(flags['missing_endpoint'][0])

    def test_purge_exact_train_and_internal_block_boundaries(self):
        for end in (a.BLOCK_US, a.TRAIN_END_US):
            s = series([end-200_000, end-100_000], [100, 102])
            y, flags = a.asof_targets(s, 100_000, end)
            self.assertEqual(y[0], 2)
            self.assertTrue(np.isnan(y[1]))
            self.assertTrue(flags['purged'][1])

    def test_no_extrapolation_past_artifact_coverage(self):
        s = series([100_000, 200_000], [100, 102])
        y, flags = a.asof_targets(s, 100_000, a.TRAIN_END_US)
        self.assertTrue(np.isnan(y[-1]))
        self.assertTrue(flags['uncovered'][-1])

    def test_suffix_cannot_change_earlier_feature_or_completed_label(self):
        s = series([100_000, 200_000, 300_000, 400_000], [100, 102, 101, 99])
        changed = series(s.time_us, [100, 102, -99999, 99999], bid=[3, 3, 9, 9])
        y, _ = a.asof_targets(s, 100_000, a.TRAIN_END_US)
        y2, _ = a.asof_targets(changed, 100_000, a.TRAIN_END_US)
        self.assertEqual(y[0], y2[0])
        np.testing.assert_array_equal(a.touch_imbalance(s.bid_qty, s.ask_qty)[:2],
                                      a.touch_imbalance(changed.bid_qty, changed.ask_qty)[:2])


class SummaryTests(unittest.TestCase):
    def test_all_nine_rows_known_sign_correlation_counts_and_zero_baseline(self):
        s = series([100_000, 200_000, 300_000, 400_000], [100, 102, 100, 100],
                   bid=[3, 1, 2, 3], ask=[1, 3, 2, 1])
        report = a.summarize(s)
        self.assertEqual(len(report['rows']), 9)
        r = report['rows'][0]
        self.assertEqual(r['sample_count'], 3)
        self.assertEqual(r['signed_target_mean'], 4/3)
        self.assertAlmostEqual(r['correlation'], 1)
        self.assertEqual(r['zero_imbalance_count'], 1)
        self.assertEqual(r['zero_predictor']['signed_target_mean'], 0)
        self.assertEqual(r['zero_predictor']['mse'], 8/3)
        self.assertIsNone(r['zero_predictor']['correlation'])
        self.assertEqual(report['rows'][3]['sample_count'], 0)
        json.dumps(report, allow_nan=False)

    def test_fixed_block_assignment_and_missingness(self):
        t = [a.BLOCK_US-200_000, a.BLOCK_US-100_000, a.BLOCK_US, a.BLOCK_US+100_000,
             2*a.BLOCK_US, 2*a.BLOCK_US+100_000]
        report = a.summarize(series(t, [1, 2, 3, 4, 5, 6], missing=[False, False, True, False, False, False]))
        self.assertEqual([report['rows'][i]['grid_count'] for i in (0, 3, 6)], [2, 2, 2])
        self.assertEqual(report['rows'][0]['sample_count'], 1)
        self.assertEqual(report['rows'][3]['missing_feature_count'], 1)

    def test_bootstrap_reproduces_independent_expanded_cluster_reference(self):
        t = np.array([0, 1, a.BOOTSTRAP_US], dtype=np.int64)
        x, y = np.array([1., 1., -1.]), np.array([2., 4., 2.])
        result = a.block_bootstrap(t, x, y, 0, 2*a.BOOTSTRAP_US)
        draws = np.random.default_rng(20261107).integers(0, 2, size=(2000, 2))
        means, correlations = [], []
        for draw in draws:
            idx = np.concatenate([np.flatnonzero(t // a.BOOTSTRAP_US == b) for b in draw])
            means.append(np.mean(np.sign(x[idx])*y[idx]))
            if np.std(x[idx]) > 0 and np.std(y[idx]) > 0:
                correlations.append(np.corrcoef(x[idx], y[idx])[0, 1])
        for key, values in [('signed_target_mean_ci95', means), ('correlation_ci95', correlations)]:
            lo, hi = np.quantile(values, [.025, .975])
            self.assertAlmostEqual(result[key]['lower'], lo)
            self.assertAlmostEqual(result[key]['upper'], hi)
            self.assertEqual(result[key]['valid_resamples'], len(values))
        self.assertEqual(result, a.block_bootstrap(t, x, y, 0, 2*a.BOOTSTRAP_US))

    def test_degenerate_and_empty_intervals_are_null(self):
        report = a.summarize(series([100_000, 200_000, 300_000], [100, 101, 102], bid=[3]*3, ask=[2]*3))
        self.assertIsNone(report['rows'][0]['correlation'])
        self.assertIsNone(report['rows'][0]['bootstrap']['correlation_ci95']['lower'])
        self.assertIsNone(report['rows'][-1]['signed_target_mean'])


class ReaderCliTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.data = dict(time_us=np.array([100_000, 200_000, 300_000]),
                         source_time_us=np.array([99_999, 200_000, 299_999]), mid=np.array([100., 101., 103.]),
                         bid_qty=np.array([3., 1., 2.]), ask_qty=np.array([1., 3., 2.]), missing=np.array([0, 0, 0]))

    def tearDown(self):
        self.temp.cleanup()

    def write_csv(self, name='input.csv', data=None):
        data = self.data if data is None else data
        path = self.root / name
        with path.open('w', newline='') as stream:
            writer = csv.writer(stream)
            writer.writerow(data)
            writer.writerows(zip(*data.values(), strict=True))
        return path

    def test_csv_npz_and_explicit_column_mapping_agree(self):
        csv_path = self.write_csv()
        npz = self.root / 'input.npz'
        np.savez(npz, **{'d02_' + k: v for k, v in self.data.items()})
        left = a.summarize(a.load_series(csv_path))
        right = a.summarize(a.load_series(npz, {k: 'd02_' + k for k in self.data}))
        self.assertEqual(left, right)

    def test_reject_invalid_artifacts(self):
        for field, value in [('time_us', [100_000, 300_000, 200_000]),
                             ('time_us', [100_000, 200_000, a.TRAIN_END_US]),
                             ('source_time_us', [100_001, 200_000, 300_000]),
                             ('missing', [0, 2, 0]),
                             ('time_us', ['100000.1', '200000', '300000'])]:
            with self.subTest(field=field, value=value):
                data = dict(self.data, **{field: value})
                with self.assertRaises(ValueError):
                    a.load_series(self.write_csv(data=data))
        path = self.root / 'suffix.npz'
        np.savez(path, **dict(self.data, time_us=np.array([100_000, 200_000, a.TRAIN_END_US])))
        with self.assertRaisesRegex(ValueError, 'train rows only'):
            a.load_series(path)

    def test_cli_json_and_refuse_overwrite(self):
        input_path = self.write_csv()
        output = self.root / 'report.json'
        cmd = [sys.executable, str(Path(a.__file__)), '--input', str(input_path), '--output', str(output)]
        result = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(output.read_text())
        self.assertEqual(report['rows'][0]['sample_count'], 2)
        self.assertEqual(len(report['input']['sha256']), 64)
        self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 1)


if __name__ == '__main__':
    unittest.main()
