"""Synthetic D02-format fixtures for the S09 input adapter."""
import csv
import hashlib
from pathlib import Path
import tempfile
import unittest

import numpy as np

import adapt_d02_grid as adapter
import analysis


FIELDS = adapter.SOURCE_COLUMNS


class D02AdapterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.rows = [
            [100_000, 99_999, 100.0, 5.0, 3.0, 0, 0],
            [200_000, 199_999, 101.0, 6.0, 2.0, 1, 0],
            [300_000, 299_999, 102.0, 4.0, 3.0, 0, 1],
            [400_000, 399_999, 103.0, 7.0, 1.0, 0, 0],
        ]

    def tearDown(self):
        self.temp.cleanup()

    def write_grid(self, rows=None):
        path = self.root / 'd02-grid.csv'
        with path.open('w', newline='') as stream:
            writer = csv.writer(stream)
            writer.writerow(FIELDS)
            writer.writerows(self.rows if rows is None else rows)
        return path

    def adapt(self, path, name='adapted.npz'):
        output = self.root / name
        with path.open('rb') as stream:
            digest = hashlib.file_digest(stream, 'sha256').hexdigest()
        info = adapter.adapt_d02_grid(path, output, expected_sha256=digest,
                                      expected_rows=4, expected_first_us=100_000,
                                      expected_last_us=400_000)
        return output, info

    def test_maps_d02_names_and_combines_either_missing_side(self):
        source = self.write_grid()
        output, info = self.adapt(source)
        series = analysis.load_series(output)
        np.testing.assert_array_equal(series.time_us, [100_000, 200_000, 300_000, 400_000])
        np.testing.assert_array_equal(series.source_time_us, [99_999, 199_999, 299_999, 399_999])
        np.testing.assert_array_equal(series.missing, [False, True, True, False])
        np.testing.assert_allclose(series.bid_qty, [5, 6, 4, 7])
        self.assertEqual(info['missing_mapping'], 'bid_missing OR ask_missing')
        self.assertEqual(info['rows'], 4)
        self.assertEqual(info['coverage_us'], [100_000, 400_000])

    def test_missing_source_is_only_allowed_on_missing_side_rows(self):
        self.rows[1][1] = ''
        output, _ = self.adapt(self.write_grid())
        series = analysis.load_series(output)
        self.assertEqual(series.source_time_us[1], -1)
        self.assertTrue(series.missing[1])

    def test_rejects_hash_mismatch_before_writing(self):
        source = self.write_grid()
        output = self.root / 'bad-hash.npz'
        with self.assertRaisesRegex(ValueError, 'SHA-256 mismatch'):
            adapter.adapt_d02_grid(source, output, expected_sha256='0' * 64,
                                   expected_rows=4, expected_first_us=100_000,
                                   expected_last_us=400_000)
        self.assertFalse(output.exists())

    def test_rejects_source_after_grid_time(self):
        self.rows[2][1] = 300_001
        with self.assertRaisesRegex(ValueError, 'causal bounds'):
            self.adapt(self.write_grid())

    def test_rejects_gap_or_suffix_coverage(self):
        self.rows[2][0] = 450_000
        with self.assertRaisesRegex(ValueError, 'coverage/order mismatch'):
            self.adapt(self.write_grid())
        rows = [list(row) for row in self.rows]
        rows[2][0] = 300_000
        rows.append([500_000, 499_999, 104, 7, 1, 0, 0])
        with self.assertRaisesRegex(ValueError, 'row count mismatch'):
            self.adapt(self.write_grid(rows), name='extra.npz')

    def test_rejects_train_end_before_reading_economic_fields(self):
        rows = [list(row) for row in self.rows]
        rows[0][0] = adapter.TRAIN_END_US
        rows[0][2:] = ['not-read', 'not-read', 'not-read', 'not-read', 'not-read']
        with self.assertRaisesRegex(ValueError, 'outside the train interval'):
            self.adapt(self.write_grid(rows), name='suffix.npz')


if __name__ == '__main__':
    unittest.main()
