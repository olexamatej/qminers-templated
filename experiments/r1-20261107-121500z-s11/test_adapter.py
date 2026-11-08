"""Synthetic producer/consumer correspondence; no original tape access."""
import csv
import gzip
import importlib.util
import json
import math
import random
from pathlib import Path
import tempfile
import unittest
from dataclasses import replace
from unittest.mock import patch

import numpy as np

from research.round1_execution_20261107 import causal as producer
from consumer import D02_POLICY, evaluate, paired_summary
from d02_adapter import read_grid, sha256
from ofi import BBO, GridPoint, Touch, causal_grid, event_ofi

S09_PATH = Path(__file__).resolve().parents[1]/'r1-20261107-121500z-s09'/'analysis.py'
spec = importlib.util.spec_from_file_location('s09_correspondence', S09_PATH)
s09 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s09)


class AdapterTests(unittest.TestCase):
    def test_generated_producer_formula_matches_reference_only_when_valid(self):
        rng = random.Random(20261107)
        def book():
            return BBO(Touch(None, 0) if rng.randrange(4) == 0 else
                       Touch(rng.randrange(98, 101), rng.randrange(1, 50)),
                       Touch(None, 0) if rng.randrange(4) == 0 else
                       Touch(rng.randrange(102, 105), rng.randrange(1, 50)))
        def quote(b):
            return (b.bid.price if b.bid.price is not None else math.nan,
                    b.ask.price if b.ask.price is not None else math.nan,
                    b.bid.quantity, b.ask.quantity)
        for _ in range(1000):
            previous, current = book(), book()
            valid = all(t.price is not None for b in (previous, current) for t in (b.bid, b.ask))
            self.assertEqual(producer.ofi(quote(previous), quote(current)),
                             (event_ofi(previous, current) if valid else 0, int(valid)))
        self.assertEqual(producer.ofi(None, quote(book())), (0, 0))

    def fixture(self, rows, end=800000):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        source = root/'synthetic.csv.gz'
        with gzip.open(source, 'wt') as stream:
            stream.write('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n')
            stream.write('\n'.join(rows)+'\n')
        producer.extract(source, root/'out', start_us=8661, end_us=end)
        self.grid, self.events = root/'out/grid_100ms.csv', root/'out/events.csv.gz'
        return self.read()

    def read(self, **kwargs):
        return read_grid(self.grid, self.events, grid_sha256=sha256(self.grid),
                         events_sha256=sha256(self.events), complete=False, **kwargs)

    def test_actual_producer_price_reversal_and_empty_gap(self):
        points = self.fixture([
            '0.010000,Insert,a,A,12,102,G',
            '0.020000,Insert,b,B,10,100,G',
            '0.150000,Insert,c,B,7,101,G',
            '0.160000,Insert,d,B,10,100,G',
            '0.200000,Cancel,c,,,,',
            '0.350000,Cancel,a,,,,',
            '0.360000,Insert,e,A,12,102,G',
        ])
        self.assertEqual(len(points), 7)
        self.assertEqual(points[1].source_us, 200000)
        self.assertEqual(points[1].event_ofi_cumulative-points[0].event_ofi_cumulative, 0)
        first = BBO(Touch(100, 10), Touch(102, 12))
        improved = BBO(Touch(101, 7), first.ask)
        hidden_add = BBO(Touch(101, 7), first.ask)
        last = BBO(Touch(100, 20), first.ask)
        reference = causal_grid([(20000, first), (150000, improved),
                                 (160000, hidden_add), (200000, last)], [100000, 200000])
        self.assertEqual(reference[1].event_ofi_cumulative-reference[0].event_ofi_cumulative, 0)
        self.assertEqual(event_ofi(first, last), 10)
        # Producer initialization omits both initial invalid transitions.
        self.assertEqual(points[0].event_ofi_cumulative, 0)
        self.assertEqual(reference[0].event_ofi_cumulative, -2)
        self.assertEqual(points[0].ofi_valid_transitions, 0)
        self.assertEqual(points[0].event_count, 2)
        # Empty gap is invisible in sampled endpoints; counts expose two omissions.
        self.assertEqual(points[3].event_count-points[2].event_count, 2)
        self.assertEqual(points[3].ofi_valid_transitions-points[2].ofi_valid_transitions, 0)
        result = evaluate(points, ofi_policy=D02_POLICY, replicates=8)
        row = result['rows'][0]
        self.assertEqual(row['paired_count'], 4)  # t=200,300,500,600ms
        self.assertEqual(row['missing_feature_window_count'], 2)  # initial + 400ms
        self.assertEqual(row['event_ofi']['zero_count'], 4)  # quiet windows remain measured zero
        self.assertEqual(row['event_ofi']['count'], row['touch_imbalance']['count'])
        self.assertEqual(result['schema'], 's11-analysis-v2')
        json.dumps(result, allow_nan=False)
        with self.assertRaisesRegex(ValueError, 'explicit D02'):
            evaluate(points, replicates=8)

    def test_empty_cells_initialization_and_recovery_window(self):
        points = self.fixture(['0.150000,Insert,a,A,12,102,G',
                               '0.250000,Insert,b,B,10,100,G'], end=600000)
        self.assertIsNone(points[0].source_us)
        self.assertIsNone(points[0].bid)
        self.assertEqual(points[0].bid_qty, 0)
        self.assertIsNone(points[1].bid)
        self.assertEqual(points[1].ask, 102)
        result = evaluate(points, ofi_policy=D02_POLICY, replicates=8)
        self.assertEqual(result['rows'][0]['paired_count'], 1)  # only quiet 400ms -> 500ms
        with self.assertRaisesRegex(ValueError, 'incomplete'):
            read_grid(self.grid, self.events, grid_sha256=sha256(self.grid),
                      events_sha256=sha256(self.events))
        with self.assertRaisesRegex(ValueError, 'SHA256'):
            read_grid(self.grid, self.events)

    def test_reader_rejects_noncausal_source_bad_flags_and_invalid_counters(self):
        self.fixture(['0.010000,Insert,a,A,12,102,G', '0.020000,Insert,b,B,10,100,G'])
        with self.grid.open() as stream:
            rows = list(csv.DictReader(stream))
        def rewrite(changes):
            altered = [dict(row) for row in rows]
            altered[0].update(changes)
            with self.grid.open('w', newline='') as stream:
                writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
                writer.writeheader()
                writer.writerows(altered)
        for change, error in [({'source_timestamp_us': '100001'}, 'source'),
                              ({'timestamp_us': '7200000000'}, 'TRAIN'),
                              ({'bid_missing': '1'}, 'missingness'),
                              ({'ofi_valid_transitions': '999'}, 'counter')]:
            rewrite(change)
            with self.assertRaisesRegex(ValueError, error):
                self.read()
        rewrite({})
        points = self.read()
        points[1] = replace(points[1], ofi_valid_transitions=1)
        with self.assertRaisesRegex(ValueError, 'inconsistent'):
            evaluate(points, ofi_policy=D02_POLICY, replicates=8)

    def test_same_time_order_quiet_source_and_purge_match_s09_oracle(self):
        points = self.fixture(['0.010000,Insert,a,A,12,102,G',
                               '0.020000,Insert,b,B,10,100,G',
                               '0.200000,Insert,c,B,7,101,G',
                               '0.200000,Cancel,c,,,,'])
        self.assertEqual(points[1].event_count, 4)
        self.assertEqual(points[1].bid, 100)
        self.assertEqual(points[1].event_ofi_cumulative, 0)
        self.assertEqual(points[2].source_us, 200000)
        # A small grid crosses the 40min boundary: exactly-boundary labels purge.
        points = [GridPoint(t, t, 100+i, 102+i, 6, 4, i, i, i+2)
                  for i, t in enumerate(range(2399700000, 2400300000, 100000))]
        times = np.array([p.grid_us for p in points])
        mids = np.array([(p.bid+p.ask)/2 for p in points])
        series = s09.CausalSeries(times, times, mids, np.full(6, 6.), np.full(6, 4.),
                                 np.zeros(6, dtype=bool))
        with patch('consumer.paired_summary', wraps=paired_summary) as summary:
            result = evaluate(points, ofi_policy=D02_POLICY, replicates=8)
        for row, call in zip(result['rows'], summary.call_args_list):
            start, end, h = row['start_us'], row['end_us'], row['horizon_us']
            target, _ = s09.asof_targets(series, h, end)
            indices = [i for i, p in enumerate(points) if i > 0 and start <= p.grid_us < end
                       and p.grid_us-100000 >= start and p.grid_us+h < end
                       and p.grid_us+h <= points[-1].grid_us]
            np.testing.assert_array_equal(call.args[3], times[indices])
            np.testing.assert_array_equal(call.args[2], target[indices])
            expected = s09.touch_imbalance(series.bid_qty, series.ask_qty)
            np.testing.assert_array_equal(call.args[1], expected[indices])
        self.assertEqual(result['rows'][0]['paired_count'], 1)
        self.assertEqual(result['rows'][3]['paired_count'], 1)
        self.assertEqual(result['rows'][0]['purged_count'], 1)


if __name__ == '__main__':
    unittest.main()
