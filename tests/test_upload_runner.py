"""HTTP trust boundaries; strategy execution belongs to the existing evaluator tests."""
import importlib.util
import json
from pathlib import Path
import tempfile
import sys
import subprocess
from types import SimpleNamespace
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('upload_service', Path(__file__).parents[1] / 'runner/service.py')
service = importlib.util.module_from_spec(spec)
spec.loader.exec_module(service)


class UploadTests(unittest.TestCase):
    def test_disabled_full_tape_returns_after_five_folds(self):
        fake_store = SimpleNamespace(Store=lambda root: SimpleNamespace(
            add_hypothesis=lambda value: None, add_candidate=lambda value: None,
            run_dir=lambda run: root / 'experiments/runs' / run))
        for status in ('completed', 'failed'):
            with self.subTest(status=status), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                (root / 'upload.json').write_text(json.dumps(
                    {'member': 'test', 'model': 'none', 'effort': 'none', 'hypothesis': 'Infrastructure test'}))
                result = {'run': 'fixture', 'outcome': {'status': status, 'metrics': {'pnl': 7}}}
                with patch.dict(sys.modules, {'experiment_tools.store': fake_store}), \
                        patch.object(sys, 'path', sys.path.copy()), \
                        patch.object(service, 'FULL_TAPE_ENABLED', False), \
                        patch.object(service.subprocess, 'run', return_value=SimpleNamespace(stdout=json.dumps(result), stderr='')), \
                        patch.object(service, 'full_replay') as replay:
                    code = service.evaluate(root)
                replay.assert_not_called()
                response = json.loads((root / 'response.json').read_text())
                self.assertEqual(response['full_tape']['status'], 'disabled')
                self.assertEqual(response['status'], status)
                self.assertEqual(code, 0 if status == 'completed' else 1)
                self.assertEqual(response['outcome']['metrics']['pnl'], 7)

    def test_fixed_fit_requires_provenance_and_is_stored_for_worker(self):
        path = 'a' * 64 + '/jobs'
        for extra in ({'X-Fit': 'anything'}, {'X-Fit': 'fixed'},
                      {'X-Fit': 'fixed', 'X-Model-Available-Us': '0'},
                      {'X-Fit': 'fixed', 'X-Model-Available-Us': '-1'}):
            self.assertEqual(self.request(path, b'pass', {**self.headers, **extra})[0], 400)
        headers = {**self.headers, 'X-Fit': 'fixed', 'X-Model-Available-Us': '1350000000'}
        with patch.object(self.server, 'execute'):
            code, result = self.request(path, b'pass', headers)
            self.assertEqual(code, 202)
            meta = json.loads((self.server.state / result['job'] / 'upload.json').read_text())
            self.assertEqual(meta['fit'], 'fixed')
            self.assertEqual(meta['model_available_us'], 1350000000)
            self.server.busy.release()

    def test_fixed_fit_is_forwarded_to_evaluator(self):
        root = self.server.state / 'fixed-worker'
        root.mkdir()
        (root / 'upload.json').write_text(json.dumps({'member': 'test', 'model': 'none', 'effort': 'none',
            'hypothesis': 'Fixed-fit smoke', 'fit': 'fixed', 'model_available_us': 1350000000}))
        fake_store = SimpleNamespace(Store=lambda root: SimpleNamespace(add_hypothesis=lambda v: None,
            add_candidate=lambda v: None, run_dir=lambda run: root / 'experiments/runs' / run))
        result = {'run': 'fixture', 'outcome': {'status': 'completed'}}
        with patch.dict(sys.modules, {'experiment_tools.store': fake_store}), \
                patch.object(sys, 'path', sys.path.copy()), \
                patch.object(service.subprocess, 'run', return_value=SimpleNamespace(stdout=json.dumps(result), stderr='')) as run:
            self.assertEqual(service.evaluate(root), 0)
        command = run.call_args.args[0]
        self.assertEqual(command[command.index('--fit')+1], 'fixed')
        self.assertEqual(command[command.index('--model-available-us')+1], '1350000000')

    def test_full_replay_retains_result_and_reports_timeout(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            captured = root / 'source'
            captured.mkdir()
            def replay(command, **kwargs):
                (root / 'full-tape/result.json').write_text('{"pnl": 123}')
                self.assertEqual(kwargs['cwd'], captured)
                self.assertEqual(kwargs['timeout'], 900)
                self.assertIn('--no-logs', command)
                return SimpleNamespace(returncode=0)
            with patch.object(service.subprocess, 'run', side_effect=replay):
                result = service.full_replay(root, captured)
            self.assertEqual(result['metrics']['pnl'], 123)
            self.assertEqual(result['coefficient_policy'], 'uploaded-weights-no-refit')
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            with patch.object(service.subprocess, 'run', side_effect=subprocess.TimeoutExpired('replay', 900)):
                result = service.full_replay(root, root)
            self.assertEqual(result['status'], 'failed')
            self.assertTrue((root / 'full-tape.json').exists())

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.server = service.Server(('127.0.0.1', 0), root, root, root, 'a' * 64, workers=2)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = f'http://127.0.0.1:{self.server.server_port}/'
        self.headers = {'X-Member': 'test', 'X-Model': 'none', 'X-Reasoning-Effort': 'none',
                        'X-Hypothesis': 'Smoke test only'}

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
        self.tmp.cleanup()

    def request(self, path, data=None, headers=None):
        try:
            response = urlopen(Request(self.base + path, data=data, headers=headers or {}))
        except HTTPError as error:
            response = error
        return response.status, json.load(response)

    def test_auth_validation_busy_and_poll(self):
        prefix = 'a' * 64 + '/'
        self.assertEqual(self.request('wrong/health')[0], 404)
        self.assertEqual(self.request(prefix + 'health')[1]['folds'], 5)
        self.assertEqual(self.request(prefix + 'jobs', b'pass')[0], 400)
        self.assertEqual(self.request(prefix + 'jobs', b'broken python!', self.headers)[0], 400)
        oversized = {**self.headers, 'Content-Length': str(service.MAX_UPLOAD + 1)}
        self.assertEqual(self.request(prefix + 'jobs', b'x', oversized)[0], 413)
        self.server.busy.acquire()
        self.server.busy.acquire()
        self.assertEqual(self.request(prefix + 'jobs', b'pass', self.headers)[0], 409)
        self.server.busy.release()
        self.server.busy.release()
        with patch.object(self.server, 'execute') as execute:
            code, result = self.request(prefix + 'jobs', b'pass', self.headers)
            self.assertEqual(code, 202)
            self.assertEqual(self.request(result['poll'].lstrip('/'))[1]['outcome']['status'], 'running')
            self.assertTrue(execute.called)
            self.server.busy.release()
        self.assertEqual(self.request(prefix + 'jobs/../../etc/passwd')[0], 404)

    def test_sandbox_excludes_credentials_and_secret(self):
        command = service.sandbox_command(Path('/runtime'), Path('/jobs/example'))
        self.assertIn('--unshare-all', command)
        self.assertIn('--clearenv', command)
        self.assertNotIn('/home', command)
        self.assertNotIn('--ro-bind / /', ' '.join(command))

    def test_two_uploads_execute_before_either_finishes(self):
        release = threading.Event()
        both_started = threading.Event()
        started = []

        def execute(directory):
            started.append(threading.current_thread())
            if len(started) == 2:
                both_started.set()
            try:
                release.wait(5)
            finally:
                self.server.busy.release()

        try:
            with patch.object(self.server, 'execute', side_effect=execute):
                first = self.request('a' * 64 + '/jobs', b'pass', self.headers)
                second = self.request('a' * 64 + '/jobs', b'pass', self.headers)
                self.assertEqual([first[0], second[0]], [202, 202])
                self.assertTrue(both_started.wait(1))
                self.assertEqual(len(started), 2)
                health = self.request('a' * 64 + '/health')[1]
                self.assertEqual(health['active_evaluations'], 2)
                self.assertEqual(health['max_parallel_evaluations'], 2)
                self.assertEqual(self.request('a' * 64 + '/jobs', b'pass', self.headers)[0], 409)
        finally:
            release.set()
            for thread in started:
                thread.join()

    def test_failed_worker_releases_its_slot(self):
        job = 'b' * 32
        self.server.busy.acquire()
        self.server.running.add(job)
        self.server.execute(self.server.state / job)
        self.assertEqual(self.request('a' * 64 + '/health')[1]['active_evaluations'], 0)
        self.assertEqual(self.request('a' * 64 + '/jobs/' + job)[1]['outcome']['status'], 'failed')
        self.assertTrue(self.server.busy.acquire(blocking=False))
        self.assertTrue(self.server.busy.acquire(blocking=False))
        self.server.busy.release()
        self.server.busy.release()


if __name__ == '__main__':
    unittest.main()
