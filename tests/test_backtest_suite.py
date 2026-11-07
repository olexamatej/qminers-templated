import csv
import tempfile
import unittest
from pathlib import Path

from tools.build_backtest_suite import clock_us, price_ticks, process_source


class BacktestSuiteTest(unittest.TestCase):
    def test_conversion_preserves_start_book_fills_and_partial_cancels(self):
        fields = ['ts_recv', 'symbol', 'action', 'side', 'price', 'size', 'order_id']
        def row(second, action, side, price, size, oid):
            return dict(zip(fields, [f'2025-01-02T00:{second}:00.000000000Z', 'TEST', action, side, price, str(size), str(oid)]))
        rows = [
            row('00', 'A', 'B', '10.00', 5, 1),
            row('00', 'A', 'A', '10.02', 7, 2),
            row('01', 'F', 'N', '10.00', 2, 1),
            row('01', 'C', 'B', '10.00', 2, 1),
            row('02', 'C', 'B', '10.00', 1, 1),
            row('03', 'M', 'A', '10.03', 6, 2),
            row('04', 'T', 'A', '10.00', 2, 1),
        ]
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / 'source.csv'
            with source.open('w', newline='') as file:
                writer = csv.DictWriter(file, fieldnames=fields)
                writer.writeheader()
                writer.writerows(rows)
            result = process_source(source, {'symbol': 'TEST', 'tick': 100, 'date': '2025-01-02'},
                                    [(60_000_000, 'test', 'fixture', 'Test')], root)
            with (root / 'test.csv').open(newline='') as file:
                emitted = list(csv.DictReader(file))
        self.assertEqual(result[0]['counts']['starting_orders'], 2)
        self.assertEqual([(x['Operation'], x['OrderId'], x['Volume']) for x in emitted], [
            ('Insert', 'm1', '5'), ('Insert', 'm2', '7'),
            ('Insert', 'f1', '2'), ('Cancel', 'm1', ''), ('Insert', 'm1', '2'),
            ('Cancel', 'm2', ''), ('Insert', 'm2', '6'),
        ])
        self.assertEqual(emitted[2]['Side'], 'A')
        self.assertEqual(result[0]['counts']['source_fills'], 1)
        self.assertEqual(result[0]['counts']['partial_cancel_requeues'], 1)

    def test_timestamp_and_tick_conversion(self):
        self.assertEqual(clock_us('2025-01-02T13:30:00.123456999Z'), 48_600_123_456)
        self.assertEqual(price_ticks('6714.750000000', 4), 26859)
        self.assertIsNone(price_ticks('6714.760000000', 4))


if __name__ == '__main__':
    unittest.main()
