"""HTTP upload results are visible without being certified as complete worker records."""
import copy
import json
from pathlib import Path
import tempfile
import unittest

from dashboard.app import create_app
from dashboard.sources import Sources, REMOTE_RECEIPT
from experiment_tools.store import Store
from experiment_tools.workflow import compare

ROOT = Path(__file__).resolve().parents[1]
BEST = json.loads((ROOT / 'experiments/r2-20261107-205000z-fill-feedback/best-observation.json').read_text())
RECORD = ROOT / 'experiments/runs' / BEST['run']


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value))


class RemoteReceiptTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.request = json.loads((RECORD / 'request.json').read_text())
        self.dataset = self.request['dataset']
        self.directory = self.root / 'experiments/runs' / self.request['id']
        for name in ('request.json', 'outcome.json', 'remote-response.json', 'source/strategy.py'):
            target = self.directory / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes((RECORD / name).read_bytes())
        write(self.root / 'experiments/datasets' / (self.dataset['id'] + '.json'), self.dataset)
        self.sources = Sources(self.root)
        self.client = create_app(self.root).test_client()

    def test_exported_metrics_appear_in_api_with_provenance_warning_and_no_fake_curve(self):
        response = self.client.get('/api/runs', query_string={'dataset': self.dataset['id']})
        self.assertEqual(response.status_code, 200)
        run, = response.json['runs']
        self.assertEqual(run['status'], 'completed')
        self.assertEqual(run['split'], 'walk-forward')
        self.assertEqual(run['metrics']['pnl'], 98180)
        self.assertTrue(any('Remote HTTP upload' in warning for warning in run['warnings']))
        detail = self.client.get('/api/run', query_string={'dataset': self.dataset['id'], 'id': run['id']})
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(detail.json['environment'], {'remote_environment_not_exported': True})
        self.assertNotEqual(detail.json['log_status'], 'ověřeno')

    def test_partial_receipt_never_gets_a_verified_comparison(self):
        response = self.client.get('/api/compare', query_string={
            'dataset': self.dataset['id'], 'runs': self.request['id'] + ',' + self.request['id']})
        self.assertEqual(response.status_code, 200)
        # Even self-comparison cannot supply the missing worker provenance.
        from dashboard.compare import compare as dashboard_compare
        run, = self.sources.runs()
        result = dashboard_compare(run, run)
        self.assertEqual(result.level, 'incompatible')
        self.assertIsNone(result.delta)
        self.assertTrue(any(c['name'] == 'úplná provenance vzdáleného běhu' and c['status'] == '✗' for c in result.checks))
        with self.assertRaisesRegex(ValueError, 'original worker provenance'):
            compare(Store(self.root), [run.id], run.id)

    def test_changed_source_or_mismatched_response_is_rejected(self):
        for name in ('source/strategy.py', 'remote-response.json'):
            path = self.directory / name
            original = path.read_bytes()
            with self.subTest(file=name):
                if name.endswith('.py'):
                    path.write_bytes(original + b'\n# changed\n')
                else:
                    value = json.loads(original)
                    value['outcome']['metrics']['pnl'] += 1
                    write(path, value)
                run, = self.sources.runs()
                self.assertEqual(run.status, 'corrupt_or_incomplete')
                self.assertEqual(run.metrics, {})
            path.write_bytes(original)

    def test_receipt_cannot_bypass_holdout_or_schedule_guards(self):
        for change in ('validation', 'final', 'schedule', 'environment'):
            request = copy.deepcopy(self.request)
            if change == 'validation':
                request['segment'] = self.dataset['segments'][1]
            elif change == 'final':
                request['final'] = True
            elif change == 'schedule':
                request['evaluation']['folds'][0]['validation'][0] -= 1
            else:
                request['environment'] = []
            write(self.directory / 'request.json', request)
            run, = self.sources.runs()
            self.assertEqual(run.status, 'corrupt_or_incomplete', change)
            self.assertEqual(run.metrics, {})
            self.assertNotEqual(run.request.get('evidence_origin'), REMOTE_RECEIPT)


if __name__ == '__main__':
    unittest.main()
