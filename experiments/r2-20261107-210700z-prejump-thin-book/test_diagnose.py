"""Hand-calculated causal and elapsed-time checks for the diagnostic."""
import unittest
import numpy as np
from diagnose import antecedents, measure, signals, thin


def tape(times, bids, asks, quantities=None):
    d = np.ones((len(times), 16), dtype=np.int64)
    d[:, 0], d[:, 1], d[:, 2] = times, bids, asks
    d[:, 3:9] = 100
    if quantities is not None:
        d[:, 3] = quantities
    return d


class DiagnosticTests(unittest.TestCase):
    def test_latency_and_duplicate_timestamp_uses_last_completed_snapshot(self):
        t = np.array([67, 1000, 1000, 5999, 6000, 6001])
        self.assertEqual(antecedents(t, np.array([4, 5])).tolist(), [2, 2])
        self.assertEqual(antecedents(t, np.array([1])).tolist(), [-1])

    def test_time_share_uses_elapsed_time_and_correct_side(self):
        d = tape([67, 100_067, 900_067], [100, 100, 95], [101, 101, 101], [1, 100, 100])
        r = measure(d, (5, 0, 0), 5, 67, 1_000_067)
        self.assertEqual(r['side_time_shares'], [.1, 0.])
        self.assertEqual(r['jumps'], 1)
        self.assertEqual(r['captured'], 0)
        d[1, 3] = 1
        r = measure(d, (5, 0, 0), 5, 67, 1_000_067)
        self.assertEqual(r['captured'], 1)
        self.assertEqual(r['captured_vol_off'], 1)

    def test_missing_side_invalidates_antecedent_and_time_denominator(self):
        d = tape([67, 10_067, 14_067, 16_067], [0, 100, 100, 95], [101]*4, [1]*4)
        r = measure(d, (5, 0, 0), 5, 67, 20_067)
        self.assertEqual(r['valid_two_sided_seconds'], .01)
        self.assertEqual(r['captured'], 1)
        d[1, 1] = 0
        r = measure(d, (5, 0, 0), 5, 67, 20_067)
        self.assertEqual(r['jumps'], 1)
        self.assertEqual(r['captured'], 0)
        self.assertEqual(r['sides'][0]['eligible_antecedents'], 0)

    def test_variance_window_and_invalid_book_carry(self):
        d = tape([67, 1_000_067, 2_000_067, 3_000_067, 13_000_067],
                 [100, 110, 0, 120, 120], [102, 112, 0, 122, 122])
        valid, gated = signals(d)
        self.assertEqual(valid.tolist(), [True, True, False, True, True])
        self.assertEqual(gated.tolist(), [False, True, True, True, False])

    def test_future_append_does_not_change_past_signals(self):
        d = tape([67, 1_000_067, 2_000_067, 3_000_067],
                 [100, 100, 90, 1000], [102, 102, 92, 1002], [1, 100, 1, 100])
        for end in (2, 3):
            np.testing.assert_array_equal(signals(d[:end])[1], signals(d)[1][:end])
            np.testing.assert_array_equal(thin(d[:end], (5, 1, 25)), thin(d, (5, 1, 25))[:end])

    def test_wrong_side_rule_cannot_capture_ask_hole(self):
        d = tape([67, 10_067, 20_067], [100]*3, [101, 101, 111], [1]*3)
        r = measure(d, (5, 0, 0), 5, 67, 30_067)
        self.assertEqual(r['jumps'], 1)
        self.assertEqual(r['captured'], 0)


if __name__ == '__main__':
    unittest.main()
