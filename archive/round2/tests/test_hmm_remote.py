import importlib.util
import json
from pathlib import Path
import sys
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import urllib.error

HERE = Path(__file__).resolve().parents[1] / 'experiments/r2-20261107-225600z-hmm-regimes'
# These standalone CLIs deliberately share only the frozen contract, not trainer code.
spec = importlib.util.spec_from_file_location('run_remote', HERE / 'run_remote.py')
remote = importlib.util.module_from_spec(spec)
spec.loader.exec_module(remote)
with patch.dict(sys.modules, {'run_remote': remote}):
    spec = importlib.util.spec_from_file_location('hmm_summarize', HERE / 'summarize.py')
    summary = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(summary)


def completed(pnl=10):
    folds = [dict(fold=f['fold'], validation=f['validation'], metrics=dict(
        pnl=pnl, breach_penalty=0, fills=2, traded_volume=4, drawdown_sampled=3)) for f in remote.fold_plan()]
    return dict(outcome=dict(status='completed', folds=folds, execution_config=remote.SETTINGS,
        metrics=dict(pnl=5*pnl, breach_penalty=0, fills=10, traded_volume=20, drawdown_sampled=3)))


class FakeHTTP:
    def __init__(self):
        self.posts = []
        self.jobs = {}
        self.capacity = 13
        self.reject = 0
        self.uncertain = False
        self.fail = False
        self.hold = False
        self.max_active = 0
        self.polls = []

    def __call__(self, route, data=None, headers=None):
        if route == '/health':
            return dict(protocol=remote.PROTOCOL, folds=5, initial_train_fraction=.375,
                        dataset=remote.DATASET, active_evaluations=sum(self.jobs.values()),
                        max_parallel_evaluations=self.capacity)
        if route == '/jobs':
            self.posts.append((data, headers))
            if self.reject:
                self.reject -= 1
                raise urllib.error.HTTPError('https://secret/credential/jobs', 409, 'capacity', {}, None)
            job = f'{len(self.posts):032x}'
            self.jobs[job] = True
            self.max_active = max(self.max_active, sum(self.jobs.values()))
            if self.uncertain:
                raise TimeoutError('https://secret/credential/jobs')
            return dict(job=job, poll='/credential/jobs/' + job)
        job = route.split('/')[-1]
        self.polls.append(job)
        if self.hold:
            return dict(outcome=dict(status='running'))
        self.jobs[job] = False
        if self.fail and job == f'{1:032x}':
            return dict(outcome=dict(status='failed', error='worker failed', folds=completed()['outcome']['folds'][:2]))
        return completed()


class RemoteTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.out = self.root / 'out'
        self.out.mkdir()
        self.source = {name: b'X = 1\n' for name in remote.NAMES}
        self.manifest = dict(schema_version=1, baseline_name='baseline', parent_source_sha256=remote.BASELINE,
            models_sha256='a'*64, variants=[dict(name=n, file=n+'.py', sha256=remote.sha(s)) for n,s in self.source.items()])
        self.http = FakeHTTP()
        self.time = 0
        self.attribution = dict(member='Test Member', model='gpt-6-astra', reasoning_effort='high')

    def sleep(self, duration):
        self.time += duration

    def batch(self, **kwargs):
        return remote.Batch(self.manifest, self.source, self.out, self.attribution, self.http,
            root=self.root, clock=lambda: self.time, sleep=self.sleep, jitter=lambda a,b: 1,
            interval=1, **kwargs)

    def test_thirteen_parallel_attribution_and_summary(self):
        journal = self.batch().run()
        self.assertEqual(len(self.http.posts), 13)
        self.assertEqual(self.http.max_active, 13)
        self.assertEqual({r['status'] for r in journal['jobs'].values()}, {'completed'})
        for _, headers in self.http.posts:
            self.assertEqual(headers['X-Member'], 'Test Member')
            self.assertEqual(headers['X-Model'], 'gpt-6-astra')
            self.assertEqual(headers['X-Reasoning-Effort'], 'high')
        result = summary.summarize(self.out, self.root)
        self.assertEqual(len(result['rows']), 13)
        self.assertEqual(result['rows'][2]['versus_baseline']['per_fold_pnl_delta'], [0]*5)
        self.assertIsNone(result['rows'][2]['full_pnl'])
        request = remote.read(self.root / 'experiments/runs' / journal['jobs']['full']['run'] / 'request.json')
        self.assertEqual(request['baseline_identity']['source_sha256'], remote.BASELINE)
        self.assertEqual(request['evaluation']['folds'][0]['validation'], [1350000041, 1800000032])
        self.assertEqual(request['candidate']['source_sha256']['strategy.py'], remote.sha(self.source['full']))
        self.batch().run()
        self.assertEqual(len(self.http.posts), 13)

    def test_capacity_409_then_success(self):
        self.http.capacity = 2
        self.http.reject = 2
        journal = self.batch().run()
        self.assertEqual(len(self.http.posts), 15)
        self.assertEqual(self.http.max_active, 2)
        self.assertTrue(all(r['status'] == 'completed' for r in journal['jobs'].values()))
        self.assertGreaterEqual(self.time, 2)

    def test_finite_capacity_retry_budget(self):
        self.http.reject = 1000
        journal = self.batch(retries=2).run()
        self.assertEqual(len(self.http.posts), 26)
        self.assertTrue(all(r['status'] == 'capacity-exhausted' for r in journal['jobs'].values()))
        self.batch(retries=2).run()
        self.assertEqual(len(self.http.posts), 26)

    def test_resume_pending_without_upload(self):
        self.http.hold = True
        journal = self.batch(budget=2).run()
        self.assertTrue(all(r['status'] == 'running' for r in journal['jobs'].values()))
        self.http.hold = False
        journal = self.batch().run()
        self.assertEqual(len(self.http.posts), 13)
        self.assertTrue(all(r['status'] == 'completed' for r in journal['jobs'].values()))
        self.assertEqual(set(self.http.polls), set(self.http.jobs))

    def test_uncertain_post_never_retried(self):
        self.http.uncertain = True
        journal = self.batch().run()
        self.assertEqual(len(self.http.posts), 13)
        self.assertTrue(all(r['status'] == 'upload-uncertain' for r in journal['jobs'].values()))
        self.batch().run()
        self.assertEqual(len(self.http.posts), 13)
        for path in self.root.rglob('*.json'):
            self.assertNotIn('credential', path.read_text())
            self.assertNotIn('https://secret', path.read_text())

    def test_interruption_during_post_does_not_repeat_effect(self):
        original = self.http
        class Crash:
            def __call__(inner, route, data=None, headers=None):
                result = original(route, data, headers)
                if data is not None:
                    raise KeyboardInterrupt()
                return result
        self.http = Crash()
        with self.assertRaises(KeyboardInterrupt):
            self.batch().run()
        self.http = original
        journal = self.batch().run()
        self.assertEqual(journal['jobs']['baseline']['status'], 'upload-uncertain')
        self.assertEqual(len(original.posts), 13)

    def test_process_death_after_post_retains_intent(self):
        remote.save(self.out / 'fixture.json', self.manifest)
        script = '''
import os, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import run_remote as r
root = Path(sys.argv[2])
out = root / 'out'
def http(route, data=None, headers=None):
    if route == '/health':
        return dict(protocol=r.PROTOCOL, folds=5, initial_train_fraction=.375,
                    dataset=r.DATASET, active_evaluations=0, max_parallel_evaluations=13)
    (out / 'accepted-effect').write_bytes(data)
    os._exit(19)
r.Batch(r.read(out / 'fixture.json'), {n:b'X = 1\\n' for n in r.NAMES}, out,
        dict(member='Test Member', model='gpt-6-astra', reasoning_effort='high'),
        http, root=root).run()
'''
        result = subprocess.run([sys.executable, '-c', script, str(HERE), str(self.root)], capture_output=True)
        self.assertEqual(result.returncode, 19, result.stderr.decode())
        self.assertEqual((self.out / 'accepted-effect').read_bytes(), b'X = 1\n')
        self.assertEqual(remote.read(self.out / 'remote-jobs.json')['jobs']['baseline']['status'], 'uploading')
        journal = self.batch().run()
        self.assertEqual(journal['jobs']['baseline']['status'], 'upload-uncertain')
        self.assertEqual(len(self.http.posts), 12)

    def test_gateway_error_is_ambiguous_not_capacity(self):
        batch = self.batch()
        record = batch.prepare('baseline')
        def gateway(*args, **kwargs):
            raise urllib.error.HTTPError('https://secret/credential/jobs', 503, 'upstream failed', {}, None)
        batch.http = gateway
        self.assertFalse(batch.upload('baseline', record))
        self.assertEqual(record['status'], 'upload-uncertain')
        journal = self.batch().run()
        self.assertEqual(journal['jobs']['baseline']['status'], 'upload-uncertain')
        self.assertEqual(len(self.http.posts), 12)

    def test_protocol_mismatch_stops_before_upload(self):
        batch = self.batch()
        batch.http = lambda *args: dict(protocol='wrong', folds=5)
        with self.assertRaisesRegex(ValueError, 'contract'):
            batch.run()
        self.assertFalse(self.http.posts)
        rows = summary.summarize(self.out, self.root)['rows']
        self.assertEqual(len(rows), 13)
        self.assertTrue(all('contract mismatch' in row['reason'] for row in rows))

    def test_cli_invalid_evidence_returns_failure_and_writes_table(self):
        original = self.http
        class WrongSettings:
            def __call__(inner, route, data=None, headers=None):
                result = original(route, data, headers)
                if result.get('outcome', {}).get('status') == 'completed':
                    result['outcome']['execution_config'] = {'public_depth': 99}
                return result
        self.http = WrongSettings()
        batch = self.batch()
        with patch.object(remote, 'Batch', return_value=batch), \
             patch.object(remote, 'HTTP', return_value=self.http), \
             patch.object(remote, 'ROOT', self.root), \
             patch.object(remote, 'load_sources', return_value=(self.manifest, self.source)), \
             patch.dict(sys.modules, {'summarize': summary}), \
             patch.object(sys, 'argv', ['run_remote.py', '--sources', str(self.root), '--out', str(self.out),
                                       '--member', 'Test Member', '--model', 'gpt-6-astra', '--effort', 'high']):
            self.assertEqual(remote.main(), 1)
        self.assertTrue((self.out / 'results.md').exists())
        self.assertEqual(len(remote.read(self.out / 'results.json')['rows']), 13)

    def test_summary_gate_and_negative_ablations(self):
        self.batch().run()
        journal = remote.read(self.out / 'remote-jobs.json')
        for name, pnl in [('baseline', 10000), ('full', 17000), ('a01_one_state', 9000)]:
            path = self.root / 'experiments/runs' / journal['jobs'][name]['run'] / 'remote-response.json'
            remote.save(path, completed(pnl))
        rows = summary.summarize(self.out, self.root)['rows']
        self.assertTrue(rows[2]['contribution_gate'])
        self.assertTrue(rows[2]['goal_30000'])
        self.assertEqual(rows[3]['versus_full']['pnl_delta'], -40000)
        self.assertFalse(rows[3]['contribution_gate'])

    def test_partial_remote_failure_retained(self):
        self.http.fail = True
        self.batch().run()
        rows = summary.summarize(self.out, self.root)['rows']
        self.assertEqual(rows[0]['status'], 'failed')
        self.assertEqual(len(rows[0]['folds']), 2)
        self.assertEqual(rows[0]['reason'], 'worker failed')
        self.assertIsNone(rows[2]['versus_baseline'])
        self.batch().run()
        self.assertEqual(len(self.http.posts), 13)

    def test_changed_source_or_manifest_fails_before_post(self):
        self.batch().run()
        self.source['full'] = b'X = 2\n'
        with self.assertRaisesRegex(ValueError, 'hash mismatch'):
            self.batch()
        self.assertEqual(len(self.http.posts), 13)
        self.source['full'] = b'X = 1\n'
        self.manifest['models_sha256'] = 'b'*64
        with self.assertRaisesRegex(ValueError, 'Manifest changed'):
            self.batch()

    def test_manifest_checks_real_baseline_and_exact_names(self):
        directory = self.root / 'sources'
        directory.mkdir()
        baseline = (HERE / 'baseline.py').read_bytes()
        self.source['baseline'] = baseline
        for entry in self.manifest['variants']:
            entry['sha256'] = remote.sha(self.source[entry['name']])
            (directory / entry['file']).write_bytes(self.source[entry['name']])
        remote.save(directory / 'manifest.json', self.manifest)
        manifest, sources = remote.load_sources(directory)
        self.assertEqual(len(sources), 13)
        (directory / 'full.py').write_text('X=2\n')
        with self.assertRaisesRegex(ValueError, 'hash mismatch'):
            remote.load_sources(directory)
        (directory / 'full.py').write_bytes(self.source['full'])
        manifest['variants'][-1]['name'] = 'extra'
        remote.save(directory / 'manifest.json', manifest)
        with self.assertRaisesRegex(ValueError, 'thirteen-source'):
            remote.load_sources(directory)

    def test_http_boundary_redacts_secrets_and_uses_attribution(self):
        client = remote.HTTP('https://private.example/credential-token/')
        class Reply:
            def __enter__(self):
                return self
            def __exit__(self, *args):
                pass
            def read(self):
                return json.dumps(dict(job='a'*32, poll='/credential-token/jobs/a',
                    outcome=dict(error='https://private.example/credential-token/ and credential-token'))).encode()
        with patch.object(client.opener, 'open', return_value=Reply()) as opened:
            result = client('/jobs', b'X=1', {'X-Member':'Tester'})
        self.assertEqual(opened.call_args[0][0].get_header('X-member'), 'Tester')
        self.assertNotIn('poll', result)
        self.assertNotIn('credential-token', json.dumps(result))
        self.assertNotIn('private.example', json.dumps(result))

    def test_invalid_completed_evidence_cannot_win(self):
        self.batch().run()
        journal = remote.read(self.out / 'remote-jobs.json')
        path = self.root / 'experiments/runs' / journal['jobs']['full']['run'] / 'remote-response.json'
        response = remote.read(path)
        response['outcome']['folds'][0]['validation'][0] += 1
        remote.save(path, response)
        row = summary.summarize(self.out, self.root)['rows'][2]
        self.assertEqual(row['status'], 'invalid-evidence')
        self.assertIsNone(row['contribution_gate'])

    def test_single_uploader_lock(self):
        with remote.single_uploader(self.out):
            with self.assertRaisesRegex(ValueError, 'Another uploader'):
                with remote.single_uploader(self.out):
                    self.fail('lock unexpectedly acquired')

    def test_saturated_health_has_finite_budget_and_no_upload(self):
        self.http.capacity = 0
        journal = self.batch(budget=3).run()
        self.assertFalse(self.http.posts)
        self.assertEqual(self.time, 3)
        self.assertTrue(all(r['status'] == 'queued' for r in journal['jobs'].values()))

    def test_nonfinite_budget_rejected(self):
        for budget in (float('inf'), float('nan'), 0, -1):
            with self.assertRaisesRegex(ValueError, 'finite'):
                self.batch(budget=budget)


if __name__ == '__main__':
    unittest.main()
