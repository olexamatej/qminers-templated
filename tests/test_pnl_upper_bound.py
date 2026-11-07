import csv
import gzip
import itertools
from pathlib import Path
import random
import tempfile
import unittest

from pnl_upper_bound import calculate, match_profit


class PnlUpperBoundTests(unittest.TestCase):
    def test_greedy_matches_exhaustive_optimum(self):
        rng = random.Random(42)
        for _ in range(100):
            bids = [rng.randrange(1, 8) for _ in range(rng.randrange(6))]
            asks = [rng.randrange(1, 8) for _ in range(rng.randrange(6))]
            expected = 0
            for count in range(1, min(len(bids), len(asks)) + 1):
                for chosen_bids in itertools.combinations(bids, count):
                    for chosen_asks in itertools.combinations(asks, count):
                        expected = max(expected, sum(chosen_bids) - sum(chosen_asks))
            from collections import Counter
            self.assertEqual(match_profit(Counter(bids), Counter(asks))[0], expected)

    def test_partial_levels_and_unprofitable_trades(self):
        self.assertEqual(match_profit({110: 2, 100: 8}, {90: 3, 105: 10}), (50, 3))
        self.assertEqual(match_profit({100: 100}, {100: 100}), (0, 0))
        self.assertEqual(match_profit({}, {100: 100}), (0, 0))

    def test_csv_gzip_parity_and_relaxed_cancel_ioc(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'tape.csv'
            with path.open('w', newline='') as stream:
                writer = csv.writer(stream)
                writer.writerows([
                    ['Time', 'Operation', 'OrderId', 'Side', 'Volume', 'Price', 'Lifespan'],
                    [0, 'Insert', 'a', 'A', 3, 90, 'F'],
                    [1, 'Insert', 'b', 'B', 2, 110, 'G'],
                    [2, 'Cancel', 'b', '', '', '', ''],
                ])
            compressed = path.with_suffix('.csv.gz')
            with gzip.open(compressed, 'wb') as stream:
                stream.write(path.read_bytes())
            plain, zipped = calculate(path), calculate(compressed)
            for key in ('flat_ending_pnl_upper_bound', 'matched_round_trip_lots', 'csv_sha256', 'events'):
                self.assertEqual(plain[key], zipped[key])
            self.assertEqual(plain['flat_ending_pnl_upper_bound'], 40)
            self.assertEqual(plain['events'], 3)
            self.assertFalse(plain['exact_simulator_maximum'])
            path.write_text('Time,Operation\n0,Insert\n')
            with self.assertRaisesRegex(ValueError, 'header'):
                calculate(path)

    def test_invalid_input(self):
        header = 'Time,Operation,OrderId,Side,Volume,Price,Lifespan\n'
        cases = ['', header, header + 'nan,Cancel,a,,,,\n',
                 header + '1,Insert,a,B,0,100,G\n',
                 header + '2,Cancel,a,,,,\n1,Cancel,b,,,,\n',
                 header + '0,Other,a,,,,\n']
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'bad.csv'
            for tape in cases:
                with self.subTest(tape=tape):
                    path.write_text(tape)
                    with self.assertRaises(ValueError):
                        calculate(path)


if __name__ == '__main__':
    unittest.main()
