import csv
import json
import random
from pathlib import Path
import tempfile
import unittest

from data.generate_snapshots import (
    OrderBook, extract_snapshots, label_snapshots, main, make_synthetic, open_text,
)


class GenerateSnapshotsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def tape(self, events, name='tape.csv'):
        path = self.root / name
        with open_text(path, 'wt') as f:
            writer = csv.writer(f)
            writer.writerow(['Time', 'Operation', 'OrderId', 'Side', 'Volume', 'Price', 'Lifespan'])
            writer.writerows(events)
        return path

    def events(self):
        return [
            [0, 'Insert', 1, 'B', 10, 99, 'G'],
            [0, 'Insert', 2, 'A', 20, 101, 'G'],
            [1, 'Cancel', 1, '', '', '', ''],
            [1, 'Insert', 3, 'B', 15, 100, 'G'],
            [4, 'Cancel', 999, '', '', '', ''],
            [5, 'Insert', 4, 'A', 10, 102, 'G'],
        ]

    def test_strict_timestamp_cutoff_and_no_eof_extension(self):
        path = self.tape(self.events())
        rows, _, count = extract_snapshots(path, 5, 1, 0, 2, 'ioc')
        self.assertEqual([r['time_s'] for r in rows], [1, 2, 3, 4])
        self.assertEqual([r['best_bid'] for r in rows], [99, 100, 100, 100])
        self.assertEqual(count, 5)  # Event at cutoff not applied.
        short = self.tape(self.events()[:4], 'short.csv')
        rows, _, _ = extract_snapshots(short, 7200, 1, 0, 2, 'ioc')
        self.assertEqual([r['time_s'] for r in rows], [1])

    def test_fifo_partial_ioc_and_fok(self):
        for mode, remaining in [('ioc', 0), ('fok', 5)]:
            book = OrderBook(mode)
            book.insert(1, 'A', 101, 2, 'G')
            book.insert(2, 'A', 101, 5, 'G')
            book.insert(3, 'B', 101, 2, 'F')
            self.assertNotIn(1, book.orders)
            self.assertEqual(book.orders[2][2], 5)
            book.insert(4, 'B', 101, 8, 'F')
            self.assertEqual(book.volumes['A'].get(101, 0), remaining)
            self.assertNotIn(4, book.orders)

    def test_cancelled_id_reuse_does_not_jump_queue(self):
        book = OrderBook()
        book.insert(1, 'A', 101, 2, 'G')
        book.insert(2, 'A', 101, 3, 'G')
        book.cancel(1)
        book.insert(1, 'A', 102, 4, 'G')
        book.insert(3, 'B', 101, 3, 'F')
        self.assertNotIn(2, book.orders)
        self.assertEqual(book.orders[1], ['A', 102, 4])

    def test_labels_and_episodes_never_bridge_gaps(self):
        book = OrderBook()
        book.insert(1, 'B', 99, 2, 'G')
        book.insert(2, 'A', 101, 3, 'G')
        rows = [book.snapshot(t, 1) for t in [1, 2, 3, 8, 9, 10]]
        labeled = label_snapshots(rows, 1, 1)
        self.assertEqual([r['time_s'] for r in labeled], [1, 2, 8, 9])
        synthetic = list(make_synthetic(labeled, 4, 30, 42, 1, 0, 1))
        self.assertEqual(len(synthetic), 16)
        for previous, current in zip(synthetic, synthetic[1:]):
            if previous['episode_id'] == current['episode_id']:
                self.assertEqual(current['source_time_s'] - previous['source_time_s'], 1)

    def test_mirroring_translation_and_reproducibility(self):
        rows, _, _ = extract_snapshots(self.tape(self.events()), 5, 1, 0, 2, 'ioc')
        real = label_snapshots(rows, 1, 1)
        args = (real, 3, 3, 42, 1, 30, 2)
        synthetic = list(make_synthetic(*args))
        self.assertEqual(synthetic, list(make_synthetic(*args)))
        source = {r['time_s']: r for r in real}
        for row in synthetic:
            src = source[row['source_time_s']]
            self.assertEqual(row['spread'], src['spread'])
            self.assertEqual(row['bid_vol_0'], src['ask_vol_0'])
            self.assertEqual(row['top_imbalance'], -src['top_imbalance'])
            self.assertEqual(row['future_mid_delta_ticks'], -src['future_mid_delta_ticks'])
            self.assertEqual(row['future_direction'], -src['future_direction'])
        shifted = list(make_synthetic(real, 1, 3, 42, 0, 30, 2))
        for row in shifted:
            src = source[row['source_time_s']]
            self.assertEqual(row['mid'], src['mid'] + row['price_shift_ticks'])
            self.assertEqual(row['future_mid_delta_ticks'], src['future_mid_delta_ticks'])

    def test_cli_plain_and_gzip(self):
        for name in ('tape.csv', 'tape.csv.gz'):
            path = self.tape(self.events(), name)
            output = self.root / (name + '-output')
            main(['--input', str(path), '--out-dir', str(output), '--warmup', '0',
                  '--train-end', '5', '--horizon', '1', '--copies', '2'])
            report = json.loads((output / 'generation_report.json').read_text())
            for kind, expected in [('real', 3), ('synthetic', 6)]:
                with open_text(output / f'{kind}_train_snapshots.csv.gz', 'rt') as f:
                    self.assertEqual(len(list(csv.DictReader(f))), expected)
            self.assertEqual(report['synthetic_rows'], 6)

    def test_invalid_time_and_horizon(self):
        with self.assertRaises(ValueError):
            label_snapshots([], 1, 1.5)
        for time in (-1, float('nan'), float('inf')):
            events = self.events()
            events[0][0] = time
            with self.assertRaises(ValueError):
                extract_snapshots(self.tape(events), 5, 1, 0, 2, 'ioc')

    def test_reconstruction_matches_simulator_public_feed(self):
        from simulator.simulator import ExchangeSimulator, SimulationConfig
        from simulator.strategy import BaseStrategy

        class Recorder(BaseStrategy):
            def __init__(self):
                super().__init__()
                self.snapshots = []

            def on_order_book_change(self, snapshot, trades):
                self.snapshots.append(snapshot)

        rng = random.Random(123)
        events = self.events()[:2]
        for i in range(1, 201):
            if i % 3 == 0:
                events.append([i / 4, 'Cancel', rng.randrange(1, i + 2), '', '', '', ''])
            else:
                events.append([i / 4, 'Insert', i + 2, rng.choice(['B', 'A']),
                               rng.randrange(1, 20), rng.randrange(95, 106),
                               rng.choice(['G', 'G', 'F'])])
        path = self.tape(events)
        recorder = Recorder()
        engine = ExchangeSimulator(recorder, SimulationConfig(
            public_depth=20, max_position=100, max_potential_position=1000,
            position_breach_penalty_per_second=10000))
        engine.run(path)
        rows, _, _ = extract_snapshots(path, 51, 1, 0, 20, 'ioc')
        self.assertGreater(len(rows), 10)
        for row in rows:
            previous = [s for s in recorder.snapshots if s.timestamp_us < row['time_s'] * 1e6][-1]
            self.assertEqual(row['best_bid'], previous.bids[0].price)
            self.assertEqual(row['best_ask'], previous.asks[0].price)
            for side, orders, direction in [('bid', previous.bids, -1), ('ask', previous.asks, 1)]:
                for level in range(20):
                    price = row[f'best_{side}'] + direction * level
                    at_price = [order for order in orders if order.price == price]
                    self.assertEqual(row[f'{side}_vol_{level}'], sum(o.quantity for o in at_price))
                    self.assertEqual(row[f'{side}_n_{level}'], len(at_price))


if __name__ == '__main__':
    unittest.main()
