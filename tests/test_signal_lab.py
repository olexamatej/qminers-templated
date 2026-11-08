"""Signal lab finds a planted causal signal and rejects features that use the future."""
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np
import pandas as pd

from tools import signal_lab

DATASET = '1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15'


def synthetic_pack(directory):
    rng = np.random.default_rng(7)
    times = np.arange(1_095, 3_600_000_000, 50_000, dtype=np.int64)
    x = rng.standard_normal(len(times))
    # x_k moves the mid two rows (100 ms) later; a one-row move would fall inside the 5 ms latency
    # window of the 100 ms grid and must not be credited.
    mid = 10_000 + np.concatenate([[0.0, 0.0], np.cumsum(np.round(3 * x[:-2]))])
    frame = pd.DataFrame({'event_index': np.arange(len(times)), 'timestamp_us': times, 'valid_book': 1,
                          'mid': mid, 'bid': mid - 0.5, 'ask': mid + 0.5, 'signal': x})
    events = pd.DataFrame({'event_index': np.arange(len(times)), 'timestamp_us': times, 'operation': 'Insert',
                           'order_id': np.arange(len(times)), 'side': np.where(x > 0, 'B', 'A'),
                           'quantity_lots': 1, 'price_ticks': 1, 'time_in_force': 'G'})
    frame.to_csv(directory / 'features.csv.gz', index=False)
    events.to_csv(directory / 'events.csv.gz', index=False)
    (directory / 'manifest.json').write_text(json.dumps({
        'dataset_id': DATASET, 'window_us': [0, 3_600_000_000],
        'artifacts_sha256': {'features.csv.gz': 'synthetic', 'events.csv.gz': 'synthetic'}}))


FEATURES = '''import numpy as np, pandas as pd
def features(f, e):
    s = np.asarray(f['signal'])
    return {'planted': s, 'side_flow': np.asarray(e['side'], dtype=float),
            'peek': pd.Series(np.asarray(f['mid'])).shift(-1).to_numpy() - np.asarray(f['mid'])}
'''


class SignalLab(unittest.TestCase):
    def test_sparse_tied_feature_has_average_ranks_and_is_row_order_invariant(self):
        x = np.zeros(1000)
        x[-1] = 1
        y = np.arange(1000, dtype=float)
        expected = np.sqrt(3 / 1001)
        self.assertAlmostEqual(signal_lab.spearman(x, y), expected)
        order = np.random.default_rng(12).permutation(len(x))
        self.assertAlmostEqual(signal_lab.spearman(x[order], y[order]), expected)
        self.assertAlmostEqual(signal_lab.spearman(y, x), expected)

    def test_spearman_filters_missing_and_rejects_constant_or_short_inputs(self):
        x = np.repeat(np.arange(20, dtype=float), 2)
        y = -x
        self.assertAlmostEqual(signal_lab.spearman(x, y), -1.)
        self.assertAlmostEqual(signal_lab.spearman(np.r_[x, np.nan], np.r_[y, 1.]), -1.)
        self.assertIsNone(signal_lab.spearman(np.ones(40), y))
        self.assertIsNone(signal_lab.spearman(x[:19], y[:19]))

    def test_planted_signal_scores_and_future_peek_is_flagged(self):
        with tempfile.TemporaryDirectory() as temporary:
            pack = Path(temporary) / 'pack'
            pack.mkdir()
            synthetic_pack(pack)
            features_file = Path(temporary) / 'features.py'
            features_file.write_text(FEATURES)
            manifest, f, e = signal_lab.load_pack(pack, events=True)
            dataset, folds = signal_lab.folds_for(manifest)
            module = signal_lab.importlib.util.module_from_spec(
                signal_lab.importlib.util.spec_from_file_location('features_under_test', features_file))
            module.__spec__.loader.exec_module(module)
            features = signal_lab.compute_features(f, e, [], module)
            problems = signal_lab.causality_check(f, e, module, [])
            self.assertEqual(set(problems), {'peek'})
            grid = signal_lab.Grid(f, 100, 5, [0.05])
            report = signal_lab.evaluate({'planted': features['planted'], 'side_flow': features['side_flow']},
                                         grid, folds, [0.05], 0.95)
            planted = report['planted']['0.05s']
            self.assertGreater(planted['ic_mean'], 0.5)
            self.assertEqual(planted['ic_positive_folds'], len(folds))
            self.assertGreater(planted['edge_ticks'], 3)
            # The CLI exits 2 when any feature fails the causality check.
            self.assertEqual(signal_lab.main(['--pack', str(pack), '--features-file', str(features_file),
                                              '--horizons', '0.05']), 2)


if __name__ == '__main__':
    unittest.main()
