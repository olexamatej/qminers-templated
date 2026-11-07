"""Continuous Round 2 evidence stays distinct from refitted, reset-account totals."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from dashboard.app import create_app
from dashboard.transfer import DATASET, EXECUTION, EXPERIMENT, PROTOCOL, RUN_PREFIX, STRATEGIES


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value))


class TransferTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.base = self.root / 'experiments' / EXPERIMENT
        write(self.root / 'experiments/datasets' / f'{DATASET}.json', {
            'id': DATASET, 'rows': 2, 'first_us': 67, 'last_us': 2000067,
        })
        self.directories = {}
        for strategy in STRATEGIES:
            directory = self.base / 'runs' / (RUN_PREFIX + strategy)
            self.directories[strategy] = directory
            write(directory / 'request.json', {
                'id': RUN_PREFIX + strategy, 'candidate': strategy, 'dataset': DATASET, 'protocol': PROTOCOL,
                'authorization': 'Recorded user-authorized replay', 'rows': 2, 'first_us': 67, 'last_us': 2000067,
                'account_mode': 'continuous-flat-start-eof-drain', 'execution_config': EXECUTION,
                'strategy_sha256': hashlib.sha256(b'frozen source').hexdigest(),
                'attribution': {'member': 'LufyCZ', 'model': 'gpt-6.1-sol', 'reasoning_effort': 'xhigh'},
            })
            metrics = {'pnl': -2, 'breach_penalty': 1, 'fills': 2, 'traded_volume': 4, 'inventory': 0}
            write(directory / 'result.json', metrics)
            write(directory / 'outcome.json', {
                'status': 'completed', 'exit_code': 0, 'backend': 'simulator._engine_native',
                'metrics': metrics, 'runtime_seconds': 1, 'finished_utc': '2026-11-07T18:43:00+00:00',
            })
            write(directory / 'verification.json', {
                'source_hash_verified': True, 'data_hash_verified_before_and_after': True,
                'result_matches_last_pnl': True, 'measured_events': 2, 'progress_total': 2,
                'progress_percent': 100, 'drawdown_sampled': 12,
            })
            (directory / 'strategy.py').write_text('frozen source')
            (directory / 'pnl.csv').write_text('elapsed_s,pnl\n0,0\n1,10\n2,-2\n')
        write(self.base / 'comparison.json', {
            'context': {'dataset': DATASET, 'protocol': 'expanding-walk-forward-v1'},
            'rows': [{'candidate': EXPERIMENT + '-' + strategy, 'run': 'refitted-' + strategy,
                      'metrics': {'pnl': 100, 'breach_penalty': 0},
                      'folds': [{'pnl': 20} for _ in range(5)]} for strategy in STRATEGIES],
        })
        self.client = create_app(self.root).test_client()

    def response(self):
        response = self.client.get('/api/round2-transfer')
        self.assertEqual(response.status_code, 200)
        return response.get_json()

    def change(self, strategy, filename, **patch):
        path = self.directories[strategy] / filename
        write(path, {**json.loads(path.read_text()), **patch})

    def test_full_curves_and_fold_totals_are_separate_and_reads_do_not_write(self):
        before = {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        data = self.response()
        self.assertEqual(data['errors'], [])
        self.assertEqual([r['strategy'] for r in data['runs']], ['HB5', 'V', 'G'])
        self.assertEqual([r['metrics']['pnl'] for r in data['runs']], [-2] * 3)
        self.assertEqual([r['pnl'] for r in data['folds']], [100] * 3)
        self.assertEqual(data['runs'][0]['curve'], [[0, 0, 0], [1, 10, 0], [2, -2, -12]])
        self.assertEqual(before, {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()})

    def test_rejects_wrong_dataset_authorization_source_and_partial_completion(self):
        directory = self.directories['hb5']
        request = (directory / 'request.json').read_bytes()
        for patch in ({'dataset': 'wrong'}, {'authorization': ''}, {'protocol': 'train-only'},
                      {'rows': 1}, {'execution_config': {}}, {'strategy_sha256': '0' * 64}):
            with self.subTest(patch=patch):
                (directory / 'request.json').write_bytes(request)
                self.change('hb5', 'request.json', **patch)
                data = self.response()
                self.assertEqual([r['strategy'] for r in data['runs']], ['V', 'G'])
                self.assertTrue(data['errors'])
        (directory / 'request.json').write_bytes(request)
        self.change('hb5', 'verification.json', progress_percent=99)
        self.assertEqual(len(self.response()['runs']), 2)

    def test_rejects_inconsistent_result_and_curve_without_substituting_fold_totals(self):
        directory = self.directories['hb5']
        for content in ('elapsed_s,pnl\n0,0\n2,100\n', 'elapsed_s,pnl\n0,0\n2,nan\n',
                        'elapsed_s,pnl\n0,0\n1,-2\n', 'elapsed_s,pnl\n0,0\n2,-2\n'):
            with self.subTest(content=content):
                (directory / 'pnl.csv').write_text(content)
                data = self.response()
                self.assertEqual(len(data['runs']), 2)
                self.assertEqual(len(data['folds']), 3)
        (directory / 'pnl.csv').write_text('elapsed_s,pnl\n0,0\n1,10\n2,-2\n')
        self.change('hb5', 'result.json', pnl=99)
        self.assertEqual(len(self.response()['runs']), 2)

    def test_missing_run_and_symlink_are_visible_errors(self):
        directory = self.directories['v']
        (directory / 'result.json').unlink()
        source = self.directories['g'] / 'strategy.py'
        source.unlink()
        source.symlink_to(self.directories['hb5'] / 'strategy.py')
        data = self.response()
        self.assertEqual([r['strategy'] for r in data['runs']], ['HB5'])
        self.assertEqual(len(data['errors']), 2)

    def test_missing_experiment_returns_404_and_does_not_accept_arbitrary_paths(self):
        empty = create_app(self.root / 'empty').test_client()
        self.assertEqual(empty.get('/api/round2-transfer').status_code, 404)
        data = self.client.get('/api/round2-transfer?experiment=../secret&dataset=other').get_json()
        self.assertEqual(data['experiment'], EXPERIMENT)
        self.assertEqual(data['dataset'], DATASET)


if __name__ == '__main__':
    unittest.main()
