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
from dashboard.state import parse, bounds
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

    def artifact(self, times=(1, 11, 21), change=None):
        directory = self.root / 'research/artifact'
        metadata = dict(uncompressed_sha256=self.dataset['id'], rows=30, first_us=0, last_us=30)
        if change:
            metadata.update(change)
        write(directory / 'summary.json', {'metadata': metadata})
        content = io.StringIO()
        writer = csv.DictWriter(content, fieldnames=['t_s', *market.FIELDS, 'optional'])
        writer.writeheader()
        for t in times:
            row = {key: 1 for key in market.FIELDS}
            row.update(t_s=t / 1e6, mid='nan' if t == times[0] else 10, optional='nan')
            writer.writerow(row)
        (directory / 'grid_1s.csv').write_text(content.getvalue())
        hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in directory.iterdir() if p.name != 'manifest.json'}
        write(directory / 'manifest.json', {'output_hashes': hashes})
        self.spec = {self.dataset['id']: {'directory': 'research/artifact', 'grid': hashes['grid_1s.csv'],
                                        'summary': hashes['summary.json'], 'points': len(times)}}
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

    def test_a6_direct_url_run_overlay_and_cut_are_guarded(self):
        self.make_run('secret', split='test')
        datasets = self.sources.datasets()
        state, warnings = parse('?tab=trh&split=test&run=secret&overlay=secret&t0_us=1&t1_us=100', self.sources, datasets, self.sources.runs())
        self.assertNotIn('run', state)
        self.assertNotIn('overlay', state)
        self.assertEqual(state['split'], 'train')
        self.assertEqual(bounds(state, self.dataset, self.sources), (1, 20))
        self.assertTrue(warnings)

    def test_a7_metadata_hash_count_and_gaps(self):
        for change in ({'uncompressed_sha256': 'b' * 64}, {'rows': 1}, {'first_us': 1}, {'last_us': 29}):
            with self.subTest(change=change):
                self.artifact((1, 11), change)
                self.assertIn('nepatří', market.load(self.sources, self.dataset, self.spec).status)
        directory = self.artifact((1, 11))
        result = market.load(self.sources, self.dataset, self.spec)
        self.assertEqual(result.status, 'ověřeno')
        self.assertIsNone(result.points[0]['mid'])
        (directory / 'grid_1s.csv').write_text('tampered')
        self.assertIn('hash', market.load(self.sources, self.dataset, self.spec).status)
        self.artifact((1, 11))
        self.spec[self.dataset['id']]['points'] = 3
        self.assertIn('počet', market.load(self.sources, self.dataset, self.spec).status)

    def test_a12_real_5750_points_and_correct_depth_semantics(self):
        from dashboard.sources import Sources
        sources = Sources(ROOT)
        dataset = sources.datasets()[market.DATASET]
        result = market.load(sources, dataset)
        self.assertEqual(result.status, 'ověřeno')
        self.assertEqual(len(result.points), 5750)
        self.assertEqual(result.points[0]['timestamp_us'], 527441)
        self.assertEqual(result.points[0]['bid_total'], 707)
        self.assertAlmostEqual(result.points[0]['imbalance'], (377 - 653) / (377 + 653))
