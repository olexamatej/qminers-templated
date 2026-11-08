import importlib.util
import json
from pathlib import Path
import tempfile
import threading
import time
import unittest
import shutil
import subprocess
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import urlopen

spec = importlib.util.spec_from_file_location('runner_dashboard', Path(__file__).parents[1] / 'runner/dashboard.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class DashboardTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which('node'), 'Node required for dashboard JavaScript checks')
    def test_top_pnl_uses_only_complete_finite_five_fold_results(self):
        html = (Path(__file__).parents[1] / 'runner/dashboard.html').read_text()
        function = 'function topPnl' + html.split('function topPnl', 1)[1].split('function details', 1)[0]
        checks = '''
const assert=require('node:assert/strict');
const job=(pnl,status='completed',folds=5)=>({status,folds,fit_policy:'auto',metrics:{pnl}});
assert.equal(topPnl([]),null);
assert.equal(topPnl([job(99,'running'),job(99,'failed'),job(99,'completed',4),job(NaN),job(Infinity),job(null)]),null);
assert.equal(topPnl([job(-5),job(-2)]).metrics.pnl,-2);
assert.equal(topPnl([job(-1),job(0)]).metrics.pnl,0);
assert.equal(topPnl([job(8),job(20),job(10)]).metrics.pnl,20);
const full={...job(8),full_tape:{metrics:{pnl:25}}};
assert.equal(topPnl([job(99),full],true),full);
const fixed={...job(1000),fit_policy:'fixed'};
assert.equal(topPnl([job(8),fixed]).metrics.pnl,8);
assert.equal(topPnl([job(8),fixed],false,'fixed'),fixed);
assert.equal(topPnl([fixed],false,'all'),null);
assert.equal(topPnl([{...fixed,fit_policy:'unknown'}]),null);
'''
        subprocess.run(['node', '-e', function + checks], check=True)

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
            (state / (job + '.json')).write_text(json.dumps({'dataset': module.DATASET, 'outcome': {'status': 'running'}}))
            (state / ('c' * 32 + '.json')).write_text(json.dumps({'dataset': 'round2', 'outcome': {'status': 'completed'}}))
            directory = state / job
            fold = directory / 'experiments/runs/run/folds/1'
            fold.mkdir(parents=True)
            (fold / 'outcome.json').write_text('{}')
            (directory / 'upload.json').write_text(json.dumps({'hypothesis': '<script>unsafe</script>', 'member': 'test'}))
            run_dir = directory / 'experiments/runs/run'
            (run_dir / 'request.json').write_text(json.dumps({'evaluation': {'fit': 'fixed', 'model_available_us': 1350000000}}))
            result = json.loads((state / (job + '.json')).read_text())
            result['run'] = 'run'
            (state / (job + '.json')).write_text(json.dumps(result))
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
                self.assertEqual(len(snapshot['jobs']), 1)
                self.assertEqual(snapshot['jobs'][0]['status'], 'running')
                self.assertEqual(snapshot['jobs'][0]['fit_policy'], 'fixed')
                self.assertEqual(snapshot['jobs'][0]['model_available_us'], 1350000000)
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
