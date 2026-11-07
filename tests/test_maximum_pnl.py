import csv
import gzip
import itertools
from pathlib import Path
import random
import tempfile
import unittest

from maximum_pnl import CONFIG, certify, cover, interval, opportunities, tighten
from simulator.models import OrderRequest, OrderType, Side
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy


HEADER = ['Time', 'Operation', 'OrderId', 'Side', 'Volume', 'Price', 'Lifespan']


class MaximumPnlTests(unittest.TestCase):
    def write(self, root, rows):
        path = Path(root) / 'tape.csv'
        with path.open('w', newline='') as stream:
            csv.writer(stream).writerows([HEADER] + rows)
        return path

    def test_interval_keeps_stronger_incumbent_and_rejects_contradiction(self):
        baseline = {'result': {'pnl': 422391}}
        result = interval(baseline, {'upper_bound': 500000})
        self.assertEqual(result['lower_bound'], 422391)
        self.assertEqual(result['absolute_gap'], 77609)
        self.assertIsNone(result['exact_maximum'])
        with self.assertRaisesRegex(ValueError, 'contradicted'):
            interval(baseline, {'upper_bound': 285229})
        self.assertEqual(interval(baseline, {'upper_bound': 422391})['exact_maximum'], 422391)
        with self.assertRaisesRegex(ValueError, 'finite'):
            interval({'result': {'pnl': float('nan')}}, {'upper_bound': 500000})

    def test_rounding_lifetimes_and_reused_ids_conserve_original_volume(self):
        rows = [[.1, 'Insert', 'same', 'A', 2, 100, 'G'],
                [.2, 'Insert', 'same', 'A', 3, 101, 'G'],
                [1.1, 'Cancel', 'same', '', '', '', ''],
                [1.2, 'Insert', 'ioc', 'A', 4, 99, 'F'],
                [2.1, 'Insert', 'tail', 'B', 1, 98, 'G']]
        with tempfile.TemporaryDirectory() as root:
            path = self.write(root, rows)
            tape = opportunities(path, 1)
            self.assertEqual(sum(tape['groups'].values()), 10)
            self.assertGreaterEqual(tape['roundoff_allowance'], 1)
            self.assertEqual(tape['groups']['A', 100, 0, 2], 2)
            self.assertEqual(tape['groups']['A', 101, 0, 2], 3)
            self.assertEqual(tape['groups']['A', 99, 1, 2], 4)
            self.assertEqual(tape['groups']['B', 98, 2, 3], 1)
            self.assertEqual(tape['knots'], [0, 1000000, 2000000, 2100000])
            zipped = path.with_suffix('.csv.gz')
            with gzip.open(zipped, 'wb') as stream:
                stream.write(path.read_bytes())
            self.assertEqual(tape['csv_sha256'], opportunities(zipped, 1)['csv_sha256'])

    def test_integer_certificate_retains_band_penalty_and_terminal_fallback(self):
        tape = dict(groups={}, knots=[0, 1000000], max_price=110)
        fast = certify(tape, [1, 101])
        self.assertEqual(fast['components']['carry_net_penalty'], 90000)
        self.assertEqual(fast['components']['terminal'], 100000)
        self.assertEqual(fast['upper_bound'], 190000)
        tape['knots'] = [0, 10000000]
        self.assertEqual(certify(tape, [1, 101])['components']['carry_net_penalty'], 10000)
        fractional = certify(dict(groups={}, knots=[0, 1234567], max_price=10), [3.123, 5.789])
        numerator, denominator = int(fractional['exact_numerator']), fractional['denominator']
        self.assertEqual(fractional['upper_bound'], (numerator + denominator - 1) // denominator)

    def test_segment_cover_has_no_missing_or_duplicate_knots(self):
        for size in (1, 2, 4, 8, 16):
            def leaves(index):
                if index >= size:
                    return [index - size]
                return leaves(index * 2) + leaves(index * 2 + 1)
            for start in range(size):
                for end in range(start, size):
                    found = sorted(i for node in cover(start, end, size) for i in leaves(node))
                    self.assertEqual(found, list(range(start, end + 1)))

    def test_unsupported_terminal_tail_and_malformed_input_fail_closed(self):
        bad = [[], [[0, 'Insert', 'a', 'A', 1, 100, 'G']],
               [[0, 'Insert', 'b', 'B', 1, 100, 'F']],
               [[0, 'Insert', 'b', 'B', 1, 100, 'G'], [1, 'Cancel', 'b', '', '', '', '']],
               [[1, 'Insert', 'b', 'B', 1, 100, 'G'], [0, 'Cancel', 'x', '', '', '', '']],
               [[0, 'Insert', 'b', 'B', 0, 100, 'G']],
               [[0, 'Insert', 'b', 'B', 2 ** 53, 100, 'G']]]
        with tempfile.TemporaryDirectory() as root:
            for rows in bad:
                with self.subTest(rows=rows), self.assertRaises(ValueError):
                    opportunities(self.write(root, rows), 1)

    def test_lp_and_exact_evaluation_enclose_real_counterfactual_replays(self):
        rows = [[0, 'Insert', 'b', 'B', 150, 99, 'G'],
                [.001, 'Insert', 'a', 'A', 150, 101, 'G'],
                [.020, 'Insert', 'take-a', 'B', 30, 110, 'F'],
                [.040, 'Cancel', 'a', '', '', '', ''],
                [.060, 'Insert', 'a2', 'A', 150, 105, 'G'],
                [.100, 'Insert', 'tail', 'B', 150, 103, 'G'],
                [.200, 'Cancel', 'unknown', '', '', '', '']]
        class Orders(BaseStrategy):
            def __init__(self, plan):
                super().__init__()
                self.plan, self.index, self.ids = plan, 0, []
            def on_order_book_change(self, snapshot, trades):
                action = self.plan[self.index] if self.index < len(self.plan) else 0
                self.index += 1
                if action:
                    side, price, qty, kind = action
                    self.ids.append(self.send_order(OrderRequest(side=side, price=price, quantity=qty, order_type=kind)))
                elif self.ids:
                    self.cancel_order(self.ids[-1])
        with tempfile.TemporaryDirectory() as root:
            path = self.write(root, rows)
            tape = opportunities(path, 1)
            optimized, status = tighten(tape, 10)
            self.assertEqual(status['status'], 0)
            certificate = certify(tape, optimized)
            self.assertLessEqual(certificate['upper_bound'], certify(tape, tape['initial'])['upper_bound'])
            actions = [0, (Side.BUY, 101, 100, OrderType.IOC),
                       (Side.SELL, 99, 100, OrderType.IOC),
                       (Side.BUY, 100, 100, OrderType.LIMIT),
                       (Side.SELL, 100, 100, OrderType.LIMIT),
                       (Side.BUY, 105, 101, OrderType.IOC),
                       (Side.BUY, 1000000, 1, OrderType.LIMIT)]
            # Same tape, 49 different endogenous books, real latency, FIFO and cancels.
            for plan in itertools.product(actions, repeat=2):
                result = ExchangeSimulator(Orders(plan), SimulationConfig(**CONFIG)).run(path)
                self.assertLessEqual(result.pnl, certificate['upper_bound'])


if __name__ == '__main__':
    unittest.main()
