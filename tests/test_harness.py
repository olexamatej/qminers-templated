"""Continuous replay and the real CLI/HTTP consumer paths."""
import csv
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('service', REPO / 'runner/service.py')
service = importlib.util.module_from_spec(spec)
spec.loader.exec_module(service)

TAPE = '''Time,Operation,OrderId,Side,Volume,Price,Lifespan
0,Insert,1,B,20,99,G
0.001,Insert,2,A,20,100,G
1350,Insert,3,B,20,98,G
3600,Cancel,2,A,0,0,G
3700,Insert,4,A,20,120,G
4800,Insert,5,B,20,110,G
6000,Cancel,1,B,0,0,G
'''

STRATEGY = b'''from simulator.strategy import BaseStrategy
from simulator.models import OrderRequest, OrderType, Side

class Strategy(BaseStrategy):
    COEF = 2

    def __init__(self):
        super().__init__()
        self.bought = False
        self.sold = False
        self.callbacks = 0

    def on_order_book_change(self, snapshot, trades):
        self.callbacks += 1
        if snapshot.asks and snapshot.bids and not self.bought:
            self.send_order(OrderRequest(side=Side.BUY, price=100, quantity=self.COEF, order_type=OrderType.IOC))
            self.bought = True
        if self.now_us() >= 6000000000 and not self.sold:
            assert self.callbacks == 7 and self.bought
            self.send_order(OrderRequest(side=Side.SELL, price=110, quantity=self.COEF, order_type=OrderType.IOC))
            self.sold = True
'''


class HarnessTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.data = self.root / 'tape.csv'
        self.data.write_text(TAPE)
        self.strategy = self.root / 'strategy.py'
        self.strategy.write_bytes(STRATEGY)

    def cli(self, *args):
        return subprocess.run([sys.executable, str(REPO / 'evaluate.py'), str(self.strategy), str(self.data),
                               *map(str, args)], cwd=self.root, capture_output=True, text=True, timeout=10)

    def assert_metrics(self, metrics):
        self.assertEqual(metrics['pnl'], 20)
        self.assertEqual(metrics['cash'], 20)
        self.assertEqual(metrics['inventory'], 0)
        self.assertEqual(metrics['fills'], 2)
        self.assertEqual(metrics['traded_volume'], 4)
        self.assertEqual(metrics['breach_penalty'], 0)

    def test_cli_keeps_state_and_weights_through_whole_file_and_drains_last_order(self):
        result = self.cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        output, = (self.root / 'logs/evaluations').iterdir()
        metrics = json.loads((output / 'result.json').read_text())
        self.assert_metrics(metrics)
        self.assertEqual({p.name for p in output.iterdir()}, {'result.json', 'metadata.json', 'pnl.csv'})
        metadata = json.loads((output / 'metadata.json').read_text())
        self.assertEqual(metadata['latency'], 0.005)
        self.assertEqual(metadata['position_limit'], 100)
        self.assertEqual(metadata['max_potential_position'], 1000)
        self.assertEqual(metadata['position_breach_penalty_per_second'], 10000)
        with (output / 'pnl.csv').open() as file:
            rows = list(csv.DictReader(file))
        self.assertGreaterEqual(float(rows[-1]['elapsed_s']), 6000)
        self.assertEqual(float(rows[-1]['pnl']), 20)

    def test_logs_and_existing_simulator_cli_have_identical_results(self):
        output = self.root / 'detailed'
        result = self.cli('--output', output, '--logs')
        self.assertEqual(result.returncode, 0, result.stderr)
        for name in ('run.jsonl', 'events.csv', 'book_deltas.csv', 'trades.csv'):
            self.assertGreater((output / name).stat().st_size, 0)
        original = self.root / 'original'
        result = subprocess.run([sys.executable, '-m', 'simulator.main', '--strategy', str(self.strategy),
                                 '--backtest', str(self.data), '--log-dir', str(original), '--no-logs'],
                                cwd=REPO, capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((output / 'result.json').read_bytes(), (original / 'result.json').read_bytes())
        self.assertEqual((output / 'pnl.csv').read_bytes(), (original / 'pnl.csv').read_bytes())

    def test_cli_refuses_to_overwrite_an_existing_result(self):
        output = self.root / 'result'
        self.assertEqual(self.cli('--output', output).returncode, 0)
        before = (output / 'result.json').read_bytes()
        self.assertNotEqual(self.cli('--output', output).returncode, 0)
        self.assertEqual((output / 'result.json').read_bytes(), before)

    def test_cli_rejects_empty_tapes_instead_of_reporting_zero_pnl(self):
        for tape in ('', TAPE.splitlines()[0] + '\n'):
            with self.subTest(tape=tape):
                self.data.write_text(tape)
                result = self.cli()
                self.assertNotEqual(result.returncode, 0)
                self.assertIn('at least one market event', result.stderr)
                self.assertFalse((self.root / 'logs').exists())

    def start_server(self, timeout=10):
        server = service.Server(('127.0.0.1', 0), self.data, self.root / 'uploads', timeout=timeout)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        def cleanup():
            server.shutdown()
            server.server_close()
            thread.join()
        self.addCleanup(cleanup)
        self.base = f'http://127.0.0.1:{server.server_port}'
        return server

    def request(self, path, source=None, headers=None):
        try:
            response = urlopen(Request(self.base + path, data=source, headers=headers or {}), timeout=10)
        except HTTPError as error:
            response = error
        with response:
            return response.status, json.load(response)

    def test_http_upload_matches_cli_and_retains_source_results_and_curve(self):
        self.start_server()
        status, result = self.request('/evaluate', STRATEGY)
        self.assertEqual(status, 200, result)
        self.assertEqual(result['status'], 'completed')
        self.assert_metrics(result['metrics'])
        directory = self.root / 'uploads' / result['job']
        self.assertEqual((directory / 'strategy.py').read_bytes(), STRATEGY)
        self.assertEqual(json.loads((directory / 'response.json').read_text()), result)
        self.assertTrue((directory / 'result/pnl.csv').is_file())
        output = self.root / 'cli'
        self.assertEqual(self.cli('--output', output).returncode, 0)
        self.assertEqual(json.loads((output / 'result.json').read_text()), result['metrics'])

    def test_http_validation_and_busy_slot(self):
        server = self.start_server()
        status, health = self.request('/health')
        self.assertEqual(status, 200)
        self.assertEqual(health['mode'], 'full-tape-fixed-weights')
        self.assertFalse(health['busy'])
        self.assertEqual(self.request('/missing')[0], 404)
        self.assertEqual(self.request('/evaluate', b'invalid python!')[0], 400)
        self.assertEqual(self.request('/evaluate', b'')[0], 413)
        self.assertEqual(self.request('/evaluate', b'x', {'Content-Length': str(service.MAX_UPLOAD + 1)})[0], 413)
        with server.busy:
            self.assertTrue(self.request('/health')[1]['busy'])
            self.assertEqual(self.request('/evaluate', STRATEGY)[0], 409)
        self.assertEqual(self.request('/evaluate', STRATEGY)[0], 200)

    def test_http_strategy_error_is_retained_and_releases_slot(self):
        self.start_server()
        status, result = self.request('/evaluate', b'raise RuntimeError("broken strategy")')
        self.assertEqual(status, 500)
        self.assertEqual(result['status'], 'failed')
        directory = self.root / 'uploads' / result['job']
        self.assertIn('broken strategy', (directory / 'stderr.txt').read_text())
        self.assertEqual(self.request('/evaluate', STRATEGY)[0], 200)

    def test_http_timeout_kills_worker_and_releases_slot(self):
        server = self.start_server(timeout=0.2)
        status, result = self.request('/evaluate', b'while True: pass')
        self.assertEqual(status, 500)
        self.assertIn('exceeded', result['error'])
        self.assertFalse(self.request('/health')[1]['busy'])
        server.timeout = 10
        self.assertEqual(self.request('/evaluate', STRATEGY)[0], 200)


if __name__ == '__main__':
    unittest.main()
