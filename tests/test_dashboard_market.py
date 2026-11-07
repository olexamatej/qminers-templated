"""A6/A7: fail-closed test access and independently pinned artifact identity."""
import copy
import csv
import hashlib
import io
import json
from pathlib import Path
from unittest.mock import patch

from dashboard import market
from dashboard.sources import fingerprint
from test_dashboard_sources import Fixture, ROOT, write


class MarketTests(Fixture):
    def setUp(self):
        super().setUp()
        old = self.root / 'experiments/datasets' / (self.dataset['id'] + '.json')
        old.unlink()
        self.dataset.update(id='a' * 64, rows=30, first_us=0, last_us=30)
        self.dataset['segments'] = [dict(name=name, start_us=start, end_us=end,
                                         initial_exposure='uninspected' if name == 'test' else 'explored')
                                    for name, start, end in (('train', 0, 10), ('validation', 10, 20), ('test', 20, 31))]
        write(self.root / 'experiments/datasets' / (self.dataset['id'] + '.json'), self.dataset)

    def artifact(self, times=(1, 11, 21), change=None, end_us=31):
        directory = self.root / 'research/artifact'
        content = io.StringIO()
        writer = csv.DictWriter(content, fieldnames=['t_s', *market.FIELDS, 'optional'])
        writer.writeheader()
        for t in times:
            row = {key: 1 for key in market.FIELDS}
            row.update(t_s=t / 1e6, mid='' if t == times[0] else 10, optional='nan')
            writer.writerow(row)
        directory.mkdir(parents=True, exist_ok=True)
        (directory / 'grid_1s.csv').write_text(content.getvalue())
        digest = hashlib.sha256((directory / 'grid_1s.csv').read_bytes()).hexdigest()
        manifest = dict(dataset=self.dataset['id'], end_us=end_us, grid_sha256=digest)
        manifest.update(change or {})
        write(directory / 'manifest.json', manifest)
        self.spec = {self.dataset['id']: {'directory': 'research/artifact', 'grid': digest,
                                        'points': len(times), 'end_us': end_us}}
        return directory

    def authorize(self, request):
        opening = dict(run=request['id'], bundle=request['bundle'], created_utc='2026-01-01')
        write(self.root / 'experiments/final' / self.dataset['id'] / 'opening.json', opening)
        write(self.root / 'experiments/runs' / request['id'] / 'final_authorization.json', opening)
        return opening

    def test_a6_locked_artifact_is_rejected_in_full_no_raw_reads(self):
        self.artifact()
        original = __import__('os').open
        opened = []
        def guarded(path, *args, **kwargs):
            opened.append(str(path))
            self.assertNotIn('data', Path(path).parts)
            return original(path, *args, **kwargs)
        with patch('os.open', side_effect=guarded):
            result = market.load(self.sources, self.dataset, self.spec)
        self.assertIn('rezervovaný test', result.status)
        self.assertEqual(result.points, [])
        self.assertTrue(opened)
        self.assertEqual(market.visible_end(self.sources, self.dataset), 20)

    def test_a6_opening_existence_and_malformed_or_wrong_payload_do_not_unlock(self):
        self.artifact()
        directory, request, _ = self.make_run('secret', split='test')
        for opening in ({}, {'run': 'secret', 'bundle': 'wrong'}, {'run': '../secret', 'bundle': request['bundle']}):
            write(self.root / 'experiments/final' / self.dataset['id'] / 'opening.json', opening)
            self.assertIsNone(self.sources.opening(self.dataset))
            self.assertEqual(self.sources.runs(), [])
        opening = self.authorize(request)
        request['account_mode'] = 'tampered'
        write(directory / 'request.json', request)
        self.assertIsNone(self.sources.opening(self.dataset))
        self.assertEqual(market.load(self.sources, self.dataset, self.spec).points, [])
        write(directory / 'request.json', self.sources.request('secret') | {'account_mode': 'flat-cold-start-market-history-eof-drain-v1'})
        self.assertEqual(self.sources.opening(self.dataset), opening)

    def test_a6_authorized_final_and_retry_no_leaderboard(self):
        self.artifact()
        directory, request, outcome = self.make_run('final1', split='test', status='failed')
        self.authorize(request)
        self.assertIsNotNone(self.sources.opening(self.dataset))
        result = market.load(self.sources, self.dataset, self.spec)
        self.assertEqual(result.status, 'ověřeno')
        self.assertEqual(len(result.points), 3)
        retry_dir, retry, _ = self.make_run('retry1', split='test')
        retry['retry'] = 'final1'
        write(retry_dir / 'request.json', retry)
        write(retry_dir / 'final_authorization.json', dict(run='retry1', bundle=retry['bundle']))
        write(self.root / 'experiments/final' / self.dataset['id'] / 'retries/final1.json', dict(run='retry1', bundle=retry['bundle']))
        _, outsider, _ = self.make_run('outsider', split='test')
        write(self.root / 'experiments/runs/outsider/final_authorization.json', dict(run='outsider', bundle=outsider['bundle']))
        runs = self.sources.runs()
        self.assertEqual([r.id for r in runs], ['final1', 'retry1'])
        from dashboard.compare import table_groups
        groups = table_groups(runs, self.dataset['id'], 'test', runs[-1])
        self.assertTrue(all(c is None for rows in groups.values() for _, c in rows))

    def test_a7_metadata_hash_count_and_gaps(self):
        for change in ({'dataset': 'b' * 64}, {'end_us': 29}):
            with self.subTest(change=change):
                self.artifact((1, 11), change)
                self.assertIn('nepatří', market.load(self.sources, self.dataset, self.spec).status)
        directory = self.artifact((1, 11))
        result = market.load(self.sources, self.dataset, self.spec)
        self.assertEqual(result.status, 'ověřeno')
        self.assertIsNone(result.points[0]['mid'])
        self.assertEqual(result.end_us, 31)
        (directory / 'grid_1s.csv').write_text('tampered')
        self.assertIn('hash', market.load(self.sources, self.dataset, self.spec).status)
        self.artifact((1, 11))
        self.spec[self.dataset['id']]['points'] = 3
        self.assertIn('počet', market.load(self.sources, self.dataset, self.spec).status)

    def test_a12_real_grids_load_and_round1_stops_at_train(self):
        from dashboard.sources import Sources
        sources = Sources(ROOT)
        datasets = sources.datasets()
        replacement = market.load(sources, datasets[market.DATASET])
        self.assertEqual(replacement.status, 'ověřeno')
        self.assertEqual(len(replacement.points), 5749)
        first = replacement.points[0]
        self.assertEqual(first['timestamp_us'], 1_000_000)
        self.assertAlmostEqual(first['imbalance'], (first['bid_q'] - first['ask_q']) / (first['bid_q'] + first['ask_q']))
        self.assertEqual(first['spread'], first['ask'] - first['bid'])
        round1 = datasets[market.ROUND1]
        train = next(s for s in round1['segments'] if s['name'] == 'train')
        result = market.load(sources, round1)
        self.assertEqual(result.status, 'ověřeno')
        # Round 1 rules allow charts on train only: no sample at or after the train end.
        self.assertLess(result.points[-1]['timestamp_us'], train['end_us'])
        self.assertEqual(result.end_us, train['end_us'])
