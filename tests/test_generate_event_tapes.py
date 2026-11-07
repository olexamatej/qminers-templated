import csv
import gzip
import json
from pathlib import Path
import tempfile
import unittest

from simulator.models import OrderRequest, OrderType, Side
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy
from tools.generate_event_tapes import generate, HEADER, main, sha256


class Capture(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.events = []

    def on_order_book_change(self, snapshot, trades):
        book = tuple(tuple((o.price, o.quantity) for o in orders)
                     for orders in (snapshot.bids, snapshot.asks))
        matches = tuple((t.price, t.quantity, t.book_side) for t in trades)
        self.events.append((snapshot.timestamp_us, book, matches))


class EventTapeTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.input = self.root / 'source.csv'
        self.output = self.root / 'output'

    def write(self, rows, path=None):
        with (path or self.input).open('w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(HEADER)
            writer.writerows(rows)

    def fixture(self):
        # Prefix includes partial fills and an ID reinserted behind another FIFO order.
        return [
            [0, 'Insert', 'first', 'B', 5, 99, 'G'],
            [0, 'Insert', 'second', 'B', 7, 99, 'G'],
            [0, 'Insert', 'ask', 'A', 20, 101, 'G'],
            [0.1, 'Insert', 'prefix-taker', 'B', 4, 101, 'F'],
            [0.5, 'Cancel', 'first', '', '', '', ''],
            [0.6, 'Insert', 'first', 'B', 3, 99, 'G'],
            [1, 'Insert', 'sell', 'A', 8, 99, 'F'],
            [1, 'Cancel', 'unknown', '', '', '', ''],
            [1.002, 'Insert', 'u000000001', 'B', 2, 101, 'F'],
            [2, 'Cancel', 'ask', '', '', '', ''],
            [3, 'Insert', 'new-ask', 'A', 20, 102, 'G'],
            [4, 'Cancel', 'unknown', '', '', '', ''],
            [5, 'Insert', 'outside-window', 'B', 1, 100, 'G'],
        ]

    def replay(self, path, start, end=None):
        capture = Capture()
        config = SimulationConfig(public_depth=20, order_accept_delay_ms=5,
                                  max_position=100, max_potential_position=1000,
                                  position_breach_penalty_per_second=10000)
        result = ExchangeSimulator(capture, config).run(path, start_us=start, end_us=end)
        self.assertEqual((result.pnl, result.fills, result.inventory), (0, 0, 0))
        return capture.events

    def read(self, name):
        with (self.output / (name + '.csv')).open(newline='') as file:
            return list(csv.DictReader(file))

    def test_baseline_preserves_every_book_trade_and_callback(self):
        self.write(self.fixture())
        report = generate(self.input, self.output, 1, 5)
        expected = self.replay(self.input, 1_000_000, 5_000_000)
        actual = self.replay(self.output / 'baseline.csv', 1)
        self.assertEqual(actual, [(1 + t - 1_000_000, b, m) for t, b, m in expected])
        # First sell must hit the seven-lot second order before the reinserted first.
        self.assertEqual(actual[0][2], ((99, 7, 'bid'), (99, 1, 'bid')))
        self.assertEqual(report['bootstrap_orders'], 3)
        self.assertEqual(report['source_window_events'], 6)
        for scenario in report['scenarios']:
            self.assertEqual(scenario['sha256'], sha256(self.output / scenario['file']))
        self.assertEqual(report, json.loads((self.output / 'manifest.json').read_text()))

    def test_stress_changes_timing_sizes_and_matches(self):
        self.write(self.fixture())
        report = generate(self.input, self.output, 1, 5)
        baseline, fast = self.read('baseline'), self.read('fast')
        for original, accelerated in zip(baseline, fast):
            original_us = round(float(original['Time']) * 1e6)
            self.assertEqual(round(float(accelerated['Time']) * 1e6),
                             0 if original_us == 0 else 1 + round((original_us - 1) / 2))
            self.assertEqual({k: v for k, v in original.items() if k != 'Time'},
                             {k: v for k, v in accelerated.items() if k != 'Time'})
        thin, ioc = self.read('thin'), self.read('large-ioc')
        for original, thinner, larger in zip(baseline, thin, ioc):
            if original['Operation'] == 'Insert':
                size = int(original['Volume'])
                self.assertEqual(int(thinner['Volume']),
                                 max(1, round(size * 0.5)) if original['Lifespan'] == 'G' else size)
                self.assertEqual(int(larger['Volume']), size * (2 if original['Lifespan'] == 'F' else 1))
        baseline_events = self.replay(self.output / 'baseline.csv', 1)
        for scenario in report['scenarios']:
            events = self.replay(self.output / scenario['file'], 1)
            if scenario['name'] in ('thin', 'large-ioc'):
                self.assertNotEqual(events[0][2], baseline_events[0][2])
        self.assertTrue(all(int(r['Price']) > 0 and int(r['Volume']) > 0
                            for r in thin if r['Operation'] == 'Insert'))

    def test_source_id_reuse_retires_stress_residual(self):
        self.write([
            [0, 'Insert', 'ask', 'A', 5, 101, 'G'],
            [0, 'Insert', 'bid', 'B', 10, 99, 'G'],
            [1, 'Insert', 'sweep', 'B', 3, 101, 'G'],
            [1.1, 'Insert', 'reused', 'B', 2, 101, 'G'],
            [1.2, 'Insert', 'reused', 'B', 4, 100, 'G'],
            [2, 'Cancel', 'unknown', '', '', '', ''],
        ])
        report = generate(self.input, self.output, 1, 2)
        thin = next(s for s in report['scenarios'] if s['name'] == 'thin')
        self.assertEqual(thin['reused_id_cancels'], 1)
        actual = self.replay(self.output / 'thin.csv', 1)
        self.assertEqual(actual[-1][1][0], ((100, 2), (99, 5)))

    def test_fast_tape_exposes_five_millisecond_order_latency(self):
        self.write([
            [0, 'Insert', 'bid', 'B', 10, 99, 'G'],
            [0, 'Insert', 'ask', 'A', 10, 101, 'G'],
            [1, 'Cancel', 'unknown', '', '', '', ''],
            [1.006, 'Insert', 'sell', 'A', 1, 100, 'F'],
            [1.02, 'Cancel', 'unknown', '', '', '', ''],
        ])
        generate(self.input, self.output, 1, 1.02)

        class QuoteOnce(BaseStrategy):
            def __init__(self):
                super().__init__()
                self.sent = False

            def on_order_book_change(self, snapshot, trades):
                if not self.sent:
                    self.sent = True
                    self.send_order(OrderRequest(side=Side.BUY, price=100, quantity=1,
                                                 order_type=OrderType.LIMIT))

        config = SimulationConfig(order_accept_delay_ms=5, max_position=100,
                                  max_potential_position=1000, position_breach_penalty_per_second=10000)
        fills = [ExchangeSimulator(QuoteOnce(), config).run(self.output / (name + '.csv'), start_us=1).fills
                 for name in ('baseline', 'fast')]
        self.assertEqual(fills, [1, 0])

    def test_gzip_cli_and_reproducibility(self):
        self.write(self.fixture())
        compressed = self.root / 'source.csv.gz'
        with gzip.open(compressed, 'wb') as file:
            file.write(self.input.read_bytes())
        main(['--input', str(compressed), '--out-dir', str(self.output), '--start', '1', '--end', '5'])
        other = self.root / 'other'
        report = generate(self.input, other, 1, 5)
        for scenario in report['scenarios']:
            self.assertEqual((self.output / scenario['file']).read_bytes(),
                             (other / scenario['file']).read_bytes())

    def test_bad_windows_and_inputs_publish_nothing(self):
        self.write(self.fixture())
        for start, end, cutoff in [(5, 1, 7200), (0, 7201, 7200),
                                   (-1, 5, 7200), (0, float('nan'), 7200),
                                   (0.0000001, 5, 7200), (0, 6, 7200)]:
            with self.subTest(start=start, end=end), self.assertRaises(ValueError):
                generate(self.input, self.output, start, end, cutoff)
            self.assertFalse(self.output.exists())
        for field, value in [('Time', '-1'), ('Time', 'nan'), ('Side', 'X'),
                             ('Volume', '0'), ('Price', '0'), ('Lifespan', 'X'),
                             ('Operation', 'Modify'), ('OrderId', '')]:
            rows = self.fixture()
            rows[8][HEADER.index(field)] = value
            self.write(rows)
            with self.subTest(field=field), self.assertRaises(ValueError):
                generate(self.input, self.output, 1, 5)
            self.assertFalse(self.output.exists())
        self.assertEqual(list(self.root.glob('.event-tapes-*')), [])

    def test_cutoff_does_not_parse_reserved_rows_and_no_overwrite(self):
        rows = self.fixture()
        rows[-1] = [5, 'invalid reserved fields', '', '', '', '', '']
        self.write(rows)
        generate(self.input, self.output, 1, 5, 5)
        original = (self.output / 'baseline.csv').read_bytes()
        with self.assertRaises(FileExistsError):
            generate(self.input, self.output, 1, 5, 5)
        self.assertEqual(original, (self.output / 'baseline.csv').read_bytes())


if __name__ == '__main__':
    unittest.main()
