import importlib.util
import json
from pathlib import Path
import tempfile
import threading
import time
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import urlopen

spec = importlib.util.spec_from_file_location('runner_dashboard', Path(__file__).parents[1] / 'runner/dashboard.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class DashboardTests(unittest.TestCase):
    def test_slow_archive_scan_does_not_block_status(self):
        release = threading.Event()
        with tempfile.TemporaryDirectory() as temporary:
            server = module.Dashboard(('127.0.0.1', 0), Path(temporary), 'b' * 64, 1)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            def slow_snapshot():
                release.wait(3)
                return {'jobs': []}
            try:
                with patch.object(server, 'snapshot', side_effect=slow_snapshot):
                    with urlopen(f'http://127.0.0.1:{server.server_port}/' + 'b' * 64 + '/status', timeout=0.5) as response:
                        self.assertTrue(json.load(response)['loading'])
            finally:
                release.set()
                server.shutdown()
                server.server_close()
                thread.join()

    def test_auth_metrics_and_live_fold_progress(self):
        with tempfile.TemporaryDirectory() as temporary:
            state = Path(temporary)
            job = 'a' * 32
            (state / (job + '.json')).write_text(json.dumps({'outcome': {'status': 'running'}}))
            directory = state / job
            fold = directory / 'experiments/runs/run/folds/1'
            fold.mkdir(parents=True)
            (fold / 'outcome.json').write_text('{}')
            (directory / 'upload.json').write_text(json.dumps({'hypothesis': '<script>unsafe</script>', 'member': 'test'}))
            server = module.Dashboard(('127.0.0.1', 0), state, 'b' * 64, 1)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            base = f'http://127.0.0.1:{server.server_port}/'
            try:
                with self.assertRaises(HTTPError) as error:
                    urlopen(base + 'wrong/status')
                self.assertEqual(error.exception.code, 404)
                for attempt in range(20):
                    with urlopen(base + 'b' * 64 + '/status') as response:
                        snapshot = json.load(response)
                    if not snapshot.get('loading'):
                        break
                    time.sleep(0.01)
                self.assertEqual(snapshot['jobs'][0]['folds'], 1)
                self.assertEqual(snapshot['jobs'][0]['status'], 'running')
                self.assertTrue(snapshot['cpus'])
                self.assertGreater(snapshot['memory_total_kb'], 0)
                second = server.snapshot()
                self.assertIsNotNone(second['cpus'][0]['percent'])
                with urlopen(base + 'b' * 64) as response:
                    self.assertEqual(response.headers['Content-Type'], 'text/html; charset=utf-8')
                    self.assertIn(b'live operations', response.read())
            finally:
                server.shutdown()
                server.server_close()
                thread.join()


if __name__ == '__main__':
    unittest.main()
