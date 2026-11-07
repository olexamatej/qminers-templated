"""A2–A5: deterministic bounded value properties over saved run pairs."""
import copy
from dashboard.compare import compare, table_groups, sampled_change, slice_delta
from dashboard.sources import RISK
from test_dashboard_sources import Fixture


class ComparisonTests(Fixture):
    def setUp(self):
        super().setUp()
        self.make_run('a')
        self.make_run('b')
        self.a, self.b = self.sources.runs()

    def assert_hard(self, change):
        b = copy.deepcopy(self.b)
        change(b)
        self.assertEqual(compare(self.a, b).level, 'incompatible')
        self.assertEqual(compare(b, self.a).level, 'incompatible')
        self.assertIsNone(compare(self.a, b).delta)

    def test_a2_reflexive_symmetry_delta_and_translation(self):
        self.assertEqual(compare(self.a, self.a).level, 'compatible')
        self.assertEqual(compare(self.a, self.a).delta, 0)
        for left in (-1000, -1, 0, .25, 9000):
            for right in (-300, 0, .5, 4000):
                self.a.metrics['pnl'], self.b.metrics['pnl'] = left, right
                ab, ba = compare(self.a, self.b), compare(self.b, self.a)
                self.assertEqual(ab.level, ba.level)
                self.assertEqual(ab.delta, left - right)
                self.assertEqual(ab.delta, -ba.delta)
                self.a.metrics['pnl'] += 100
                self.b.metrics['pnl'] += 100
                self.assertEqual(compare(self.a, self.b).delta, left - right)

    def test_a2_every_hard_field_and_science_presence(self):
        edits = {
            'dataset': lambda b: b.request['candidate'].update(dataset='b' * 64),
            'partition': lambda b: b.request['dataset']['segments'][1].update(end_us=999),
            'segment': lambda b: b.request['segment'].update(end_us=999),
            'account': lambda b: b.request.update(account_mode='other'),
            'python': lambda b: b.request['environment'].update(python='3.12.0'),
            'implementation': lambda b: b.request['environment'].update(implementation='PyPy'),
            'test': lambda b: b.request['segment'].update(name='test'),
            'final': lambda b: b.request.update(final=True),
            'status': lambda b: setattr(b, 'status', 'failed'),
        }
        for name in RISK:
            edits[name] = lambda b, n=name: b.outcome['execution_config'].update({n: b.outcome['execution_config'][n] + 1})
        for name in ('numpy', 'pandas', 'scipy', 'scikit-learn'):
            edits[name] = lambda b, n=name: b.request['environment']['packages'].update({n: '9.0'})
            edits[name + ' missing'] = lambda b, n=name: b.request['environment']['packages'].pop(n)
        for name, change in edits.items():
            with self.subTest(field=name):
                self.assert_hard(change)

    def test_a2_soft_differences_are_visible_conditional_warnings(self):
        simulator = [k for k in self.b.request['candidate']['source_sha256'] if k.startswith('simulator/')]
        for field in ('pydantic', 'python patch', 'experiment.py', 'experiment_tools/runner.py', 'pyproject.toml', 'uv.lock', 'dirty', *simulator):
            b = copy.deepcopy(self.b)
            if field == 'pydantic':
                b.request['environment']['packages'][field] = 'different'
            elif field == 'python patch':
                b.request['environment']['python'] = '3.13.99'
            elif field == 'dirty':
                b.request['git']['tracked_changes'] = ' M x'
            else:
                b.request['candidate']['source_sha256'][field] = 'c' * 64
            with self.subTest(field=field):
                self.assertEqual(compare(self.a, b).level, 'warning')
                self.assertEqual(compare(b, self.a).level, 'warning')
                self.assertEqual(compare(self.a, b).delta, 0)

    def test_a3_no_cross_split_ranking_a4_no_implicit_baseline(self):
        self.make_run('validation', split='validation')
        self.make_run('check', split='check')
        runs = self.sources.runs()
        for split in ('train', 'validation', 'check'):
            for baseline in (None, *runs):
                groups = table_groups(runs, self.dataset['id'], split, baseline)
                rows = [pair for group in groups.values() for pair in group]
                self.assertTrue(all(r.split == split for r, _ in rows))
                if baseline is None or baseline.split != split:
                    self.assertTrue(all(c is None for _, c in rows))
        self.a.metrics['pnl'] = 999999
        self.b.request['created_utc'] = '2999-01-01'
        rows = table_groups([self.a, self.b], self.dataset['id'], 'train')['Srovnatelné']
        self.assertEqual([r.id for r, _ in rows], ['b', 'a'])

    def test_a5_sampled_slice_without_interpolation_and_mismatched_grid(self):
        points = [{'timestamp_us': t, 'pnl': p} for t, p in ((10, 5), (20, -2), (30, 12))]
        baseline = [{'timestamp_us': t, 'pnl': p} for t, p in ((10, 1), (20, 2), (30, 3))]
        self.assertEqual(sampled_change(points, 11, 29), -7)
        self.assertIsNone(sampled_change(points, 0, 29))
        self.assertEqual(slice_delta(points, baseline, 11, 29), -8)
        self.assertEqual(slice_delta(points, points, 11, 29), 0)
        self.assertEqual(slice_delta(baseline, points, 11, 29), 8)
        baseline[-1]['timestamp_us'] += 1
        self.assertIsNone(slice_delta(points, baseline, 11, 29))

    def test_mid_candles_are_ohlc_of_finite_samples_with_gaps(self):
        from dashboard.charts import mid_candles
        points = [{'timestamp_us': t * 1000000, 'mid': v} for t, v in ((1, 10), (2, 12), (3, None), (28, 9), (29, 11), (90, 20))]
        for seconds in (30, 60, 300):
            candles = mid_candles(points, seconds)
            for candle in candles:
                self.assertLessEqual(candle['low'], min(candle['open'], candle['close']))
                self.assertGreaterEqual(candle['high'], max(candle['open'], candle['close']))
            self.assertEqual(sum(c['samples'] for c in candles), 5)
        self.assertEqual(mid_candles(points, 30), [dict(t_s=0, open=10, high=12, low=9, close=11, samples=4), dict(t_s=90, open=20, high=20, low=20, close=20, samples=1)])
