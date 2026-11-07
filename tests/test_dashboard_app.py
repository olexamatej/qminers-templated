"""A4/A6/A8/A10/A11: the HTTP API consumer — read-only, locked test never leaks."""
import hashlib
from unittest.mock import patch

from dashboard.app import create_app, safe_markdown
from dashboard import market
from test_dashboard_sources import Fixture, ROOT, write


def snapshot(root):
    return {str(p.relative_to(root)): (p.stat().st_size, p.stat().st_mtime_ns, hashlib.sha256(p.read_bytes()).hexdigest())
            for p in root.rglob('*') if p.is_file()}


class AppTests(Fixture):
    def setUp(self):
        super().setUp()
        self.make_run('a')
        self.make_run('b', split='validation')
        self.app = create_app(self.root)
        self.client = self.app.test_client()
        self.dataset_id = self.dataset['id']

    def get(self, path, status=200, **params):
        response = self.client.get(path, query_string=params)
        self.assertEqual(response.status_code, status, response.get_data(as_text=True))
        return response.get_json()

    def test_state_and_run_list(self):
        state = self.get('/api/state')
        self.assertEqual([d['id'] for d in state['datasets']], [self.dataset_id])
        self.assertIn('nejde o nezávislé obchody', state['definitions']['fills'])
        self.assertIn('EOF', state['eof'])
        runs = self.get('/api/runs', dataset=self.dataset_id)['runs']
        self.assertEqual({r['id']: r['split'] for r in runs}, {'a': 'train', 'b': 'validation'})
        self.get('/api/runs', 404, dataset='missing')

    def test_run_author_prefers_its_own_attribution_over_the_backfill(self):
        experiment = self.make_run('a')[1]['hypothesis']['id']
        directory, request, _ = self.make_run('c')
        request['attribution'] = {'member': 'Eva', 'model': 'claude-opus-5-5', 'reasoning_effort': 'high'}
        write(directory / 'request.json', request)
        write(self.root / 'experiments/attribution.json', {experiment: [
            {'member': 'Karel', 'model': 'gpt-x', 'reasoning_effort': 'low', 'confidence': 'guess', 'source': 'test'}]})
        authors = {r['id']: r['author'] for r in self.get('/api/runs', dataset=self.dataset_id)['runs']}
        self.assertEqual(authors['c'], {'member': 'Eva', 'model': 'claude-opus-5-5', 'reasoning_effort': 'high', 'estimated': False})
        self.assertEqual(authors['a'], {'member': 'Karel', 'model': 'gpt-x', 'reasoning_effort': 'low', 'estimated': True})

    def test_run_author_is_null_without_any_attribution(self):
        runs = self.get('/api/runs', dataset=self.dataset_id)['runs']
        self.assertTrue(all(r['author'] is None for r in runs))

    def test_whole_dataset_result_is_separate_from_split_pnl_and_matches_frozen_source(self):
        directory, request, _ = self.make_run('a')
        candidate = request['candidate']
        experiment = request['hypothesis']['id']
        path = self.root / 'experiments' / experiment / 'whole-dataset-results.json'
        record = {'results': {
            candidate['candidate']: {
                'dataset': self.dataset_id, 'params': candidate['params'], 'seed': candidate['seed'],
                'strategy_sha256': candidate['source_sha256'][candidate['strategy']],
                'pnl': 660744.45,
            },
        }}
        write(path, record)
        runs = {r['id']: r for r in self.get('/api/runs', dataset=self.dataset_id)['runs']}
        self.assertEqual(runs['a']['whole_dataset']['pnl'], 660744.45)
        self.assertEqual(runs['a']['metrics']['pnl'], 0)
        self.assertIn(experiment + '/README.md', runs['a']['whole_dataset']['source'])
        result = record['results'][candidate['candidate']]
        for key, value in [('dataset', 'another-dataset'), ('params', {'edge': 99}), ('seed', 99), ('pnl', float('nan'))]:
            with self.subTest(key=key):
                original = result[key]
                result[key] = value
                write(path, record)
                runs = {r['id']: r for r in self.get('/api/runs', dataset=self.dataset_id)['runs']}
                self.assertIsNone(runs['a']['whole_dataset'])
                result[key] = original
        write(path, record)
        candidate['source_sha256'][candidate['strategy']] = '0' * 64
        write(directory / 'request.json', request)
        runs = {r['id']: r for r in self.get('/api/runs', dataset=self.dataset_id)['runs']}
        self.assertIsNone(runs['a']['whole_dataset'])

    def test_missing_whole_dataset_result_is_not_replaced_by_split_pnl(self):
        runs = self.get('/api/runs', dataset=self.dataset_id)['runs']
        self.assertTrue(all(r['whole_dataset'] is None for r in runs))

    def test_series_requires_runs_from_the_requested_split(self):
        series = self.get('/api/series', dataset=self.dataset_id, split='train', runs='a', block=60)
        self.assertEqual(series['runs']['a']['status'], 'chybí')
        segment = self.dataset['segments'][0]
        self.assertEqual(series['interval'], [segment['start_us'], segment['end_us']])
        self.assertIn('nesmí', self.get('/api/series', 400, dataset=self.dataset_id, split='train', runs='b')['error'].replace('je z', 'nesmí'))
        self.get('/api/series', 404, dataset=self.dataset_id, split='train', runs='unknown')
        self.get('/api/series', 400, dataset=self.dataset_id, split='train', runs='../x')
        self.get('/api/series', 400, dataset=self.dataset_id, split='train', block=61)
        self.get('/api/series', 400, dataset=self.dataset_id, split='train', runs=','.join('a' * 9))

    def test_series_with_verified_logs_returns_curve_and_blocks(self):
        directory, request, outcome = self.make_run('risk')
        start, last = request['segment']['start_us'], outcome['last_market_event_us']
        outcome['metrics'].update(pnl=7, cash=1, inventory=0)
        write(directory / 'result.json', {'pnl': 7})
        self.make_logs(directory, request, outcome, pnl=f'timestamp_us,elapsed_s,pnl\n{start},0,0\n{last},1,7\n',
                       fills=f'{start + 5},o1,B,10,1,-10,1\n{start + 9},o2,A,11,1,1,0\n')
        series = self.get('/api/series', dataset=self.dataset_id, split='train', runs='risk', block=900)
        self.assertEqual(series['runs']['risk']['pnl'], [0, 7])
        self.assertEqual(sum(b['runs']['risk']['pnl'] for b in series['blocks']), 7)
        self.assertEqual(sum(b['runs']['risk']['fills'] for b in series['blocks']), 2)
        fills = self.get('/api/fills', dataset=self.dataset_id, run='risk', t0=start, t1=start + 10)
        self.assertEqual([f['side'] for f in fills['fills']], ['B', 'A'])
        detail = self.get('/api/run', dataset=self.dataset_id, id='risk')
        self.assertEqual(detail['log_status'], 'ověřeno')

    def test_compare_marks_param_differences_and_cross_split_incompatibility(self):
        directory, request, _ = self.make_run('c')
        request['candidate']['params'] = {'edge': 2}
        write(directory / 'request.json', request)
        result = self.get('/api/compare', dataset=self.dataset_id, runs='a,c,b')
        self.assertIsNone(result['runs'][0]['comparison'])
        self.assertEqual(result['runs'][2]['comparison']['level'], 'incompatible')
        self.assertIsNone(result['runs'][2]['comparison']['delta'])
        self.assertTrue(next(p for p in result['params'] if p['name'] == 'edge')['differs'])

    def test_a8_every_endpoint_is_read_only(self):
        before = snapshot(self.root)
        with patch('subprocess.run', side_effect=AssertionError('shell action')), \
             patch('experiment_tools.store.Store.list_runs', side_effect=AssertionError('unsafe list_runs')), \
             patch('experiment_tools.store.publish', side_effect=AssertionError('write')):
            self.client.get('/').close()
            for path, params in (('/api/state', {}), ('/api/runs', {'dataset': self.dataset_id}),
                                 ('/api/series', {'dataset': self.dataset_id, 'split': 'validation', 'runs': 'b'}),
                                 ('/api/compare', {'dataset': self.dataset_id, 'runs': 'a,b'}),
                                 ('/api/run', {'dataset': self.dataset_id, 'id': 'a'}),
                                 ('/api/hypotheses', {'dataset': self.dataset_id})):
                self.assertEqual(self.client.get(path, query_string=params).status_code, 200, path)
        self.assertEqual(snapshot(self.root), before)

    def test_a6_http_payload_does_not_leak_locked_final_or_market(self):
        self.dataset['segments'][-1].update(name='test', initial_exposure='uninspected')
        write(self.root / 'experiments/datasets' / (self.dataset_id + '.json'), self.dataset)
        directory, request, outcome = self.make_run('hidden-final', split='test')
        outcome['metrics']['pnl'] = 912345678
        write(directory / 'outcome.json', outcome)
        write(directory / 'result.json', {'pnl': 912345678})
        client = create_app(self.root).test_client()
        responses = [client.get('/api/state'), client.get('/api/runs', query_string={'dataset': self.dataset_id}),
                     client.get('/api/series', query_string={'dataset': self.dataset_id, 'split': 'test'}),
                     client.get('/api/series', query_string={'dataset': self.dataset_id, 'split': 'train', 'runs': 'hidden-final'}),
                     client.get('/api/compare', query_string={'dataset': self.dataset_id, 'runs': 'hidden-final'}),
                     client.get('/api/run', query_string={'dataset': self.dataset_id, 'id': 'hidden-final'}),
                     client.get('/api/fills', query_string={'dataset': self.dataset_id, 'run': 'hidden-final', 't0': 0, 't1': 10**12})]
        self.assertEqual([r.status_code for r in responses], [200, 200, 403, 404, 404, 404, 404])
        for response in responses:
            self.assertNotIn('912345678', response.get_data(as_text=True))
        state = responses[0].get_json()
        self.assertTrue(next(s for s in state['datasets'][0]['segments'] if s['name'] == 'test')['locked'])
        for path in ('/experiments/runs/hidden-final/outcome.json', '/data/snapshots/tape.csv', '/static/../experiments/runs/hidden-final/outcome.json'):
            self.assertNotIn('912345678', client.get(path).get_data(as_text=True))

    def test_round1_market_is_train_only_over_http(self):
        client = create_app(ROOT).test_client()
        train = client.get('/api/series', query_string={'dataset': market.ROUND1, 'split': 'train', 'block': 300}).get_json()
        self.assertEqual(train['market']['status'], 'ověřeno')
        self.assertEqual(len(train['market']['t']), 7199)
        self.assertEqual(len(train['blocks']), 24)
        validation = client.get('/api/series', query_string={'dataset': market.ROUND1, 'split': 'validation'}).get_json()
        self.assertEqual(validation['market']['t'], [])
        self.assertIn('jen na train', validation['market']['status'])
        with patch('dashboard.sources.Sources.opening', return_value=None):
            self.assertEqual(client.get('/api/series', query_string={'dataset': market.ROUND1, 'split': 'test'}).status_code, 403)

    def test_security_headers_and_report_sanitizing(self):
        response = self.client.get('/api/state')
        self.assertIn("default-src 'self'", response.headers['Content-Security-Policy'])
        self.assertEqual(response.headers['Cache-Control'], 'no-store')
        self.assertEqual(safe_markdown('![x](https://outside/x.png) [y](javascript:alert)\n[x]: https://outside'), 'x y\n')
        self.get('/api/report', 400, id='../etc')

    def test_corrupt_record_and_empty_store_survive(self):
        directory, _, _ = self.make_run('bad')
        (directory / 'request.json').write_text('not json')
        runs = self.get('/api/runs', dataset=self.dataset_id)['runs']
        self.assertEqual(next(r for r in runs if r['id'] == 'bad')['status'], 'corrupt_or_incomplete')
        for path in (self.root / 'experiments/datasets').glob('*'):
            path.unlink()
        self.assertEqual(self.get('/api/state')['datasets'], [])
        self.assertIn('není registrovaný', self.get('/api/runs', 404)['error'])
