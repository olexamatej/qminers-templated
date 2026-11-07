"""A1/A5/A8/A9/A12: exercise the safe public reader, not Store.list_runs."""
import copy
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from dashboard.sources import Sources, JSON_LIMIT, read_bytes, fingerprint

ROOT = Path(__file__).resolve().parents[1]
REAL_ID = '20261107T113303592051Z-7254ee725782'
REAL_REQUEST = json.loads((ROOT / 'experiments/runs' / REAL_ID / 'request.json').read_text())
REAL_OUTCOME = json.loads((ROOT / 'experiments/runs' / REAL_ID / 'outcome.json').read_text())


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, allow_nan=True))


class Fixture(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.dataset = copy.deepcopy(REAL_REQUEST['dataset'])
        write(self.root / 'experiments/datasets' / (self.dataset['id'] + '.json'), self.dataset)
        self.sources = Sources(self.root)

    def make_run(self, run_id='run1', *, split='train', status='completed', created='2026-01-01T00:00:00+00:00'):
        request = copy.deepcopy(REAL_REQUEST)
        request.update(id=run_id, dataset=copy.deepcopy(self.dataset), created_utc=created)
        request['candidate']['dataset'] = self.dataset['id']
        request['segment'] = next(s for s in self.dataset['segments'] if s['name'] == split)
        request['final'] = split == 'test'
        request['parent'] = None
        request['retry'] = None
        request['worker_command'] = []
        request['bundle'] = fingerprint({k: request[k] for k in ('candidate', 'dataset', 'hypothesis', 'environment', 'account_mode')})
        directory = self.root / 'experiments/runs' / run_id
        write(directory / 'request.json', request)
        outcome = copy.deepcopy(REAL_OUTCOME)
        outcome['last_market_event_us'] = request['segment']['end_us'] - 1
        outcome['actual_end_us'] = request['segment']['end_us'] + 5000
        if status != 'unfinished':
            outcome['status'] = status
            if status == 'failed':
                outcome['error'] = {'type': 'ValueError', 'message': 'fixture failure'}
            write(directory / 'outcome.json', outcome)
        write(directory / 'result.json', {'pnl': 0})
        write(directory / 'metadata.json', {})
        return directory, request, outcome

    def make_logs(self, directory, request, outcome, *, fills=None, pnl=None, target=None):
        target = target or self.root / 'logs/experiments' / request['id']
        target.mkdir(parents=True)
        start = request['segment']['start_us']
        last = outcome['last_market_event_us']
        content = pnl or f'timestamp_us,elapsed_s,pnl\n{start},0,0\n{last},1,{outcome["metrics"]["pnl"]}\n'
        (target / 'pnl.csv').write_text(content)
        (target / 'fills.csv').write_text('timestamp_us,order_id,side,price,quantity,cash,inventory\n' + (fills or ''))
        for name in ('pnl.csv', 'fills.csv'):
            outcome['output_sha256'][name] = hashlib.sha256((target / name).read_bytes()).hexdigest()
        write(directory / 'outcome.json', outcome)
        return target


class SourceTests(Fixture):
    def test_short_completed_run_can_have_no_pnl_standard_error(self):
        directory, _, outcome = self.make_run('short')
        outcome['metrics']['pnl_se'] = None
        write(directory / 'outcome.json', outcome)
        run = self.sources.runs()[0]
        self.assertEqual(run.status, 'completed')
        self.assertIsNone(run.metrics['pnl_se'])

    def test_malformed_nested_metadata_stays_with_its_record(self):
        self.make_run('good')
        for name, field, value in [('badgit', 'git', []), ('badcommand', 'worker_command', {})]:
            directory, request, _ = self.make_run(name)
            request[field] = value
            write(directory / 'request.json', request)
        write(self.root / 'experiments/runs/good/notes/bad-time.json',
              {'run': 'good', 'created_utc': {}, 'text': 'bad time', 'conclusion': 'comment'})
        runs = {r.id: r for r in self.sources.runs()}
        self.assertEqual(runs['good'].status, 'completed')
        self.assertEqual(runs['good'].warnings, ['Poškozená poznámka'])
        for name in ('badgit', 'badcommand'):
            self.assertEqual(runs[name].status, 'corrupt_or_incomplete')

    def test_a1_all_attempt_states_and_corruptions_are_isolated(self):
        self.make_run('completed')
        self.make_run('failed', status='failed')
        self.make_run('old', status='unfinished')
        self.make_run('fresh', status='unfinished', created='2999-01-01T00:00:00+00:00')
        directory, _, _ = self.make_run('badrequest')
        (directory / 'request.json').write_text('[')
        directory, _, outcome = self.make_run('nometrics')
        outcome.pop('metrics')
        write(directory / 'outcome.json', outcome)
        directory, _, _ = self.make_run('mismatch')
        write(directory / 'result.json', {'pnl': 7})
        runs = {r.id: r for r in self.sources.runs()}
        self.assertEqual(len(runs), 7)
        self.assertEqual(runs['completed'].status, 'completed')
        self.assertEqual(runs['failed'].status, 'failed')
        self.assertEqual(runs['old'].warnings, ['pravděpodobně přerušeno'])
        self.assertEqual(runs['fresh'].warnings, ['možná běží'])
        for name in ('badrequest', 'nometrics', 'mismatch'):
            self.assertEqual(runs[name].status, 'corrupt_or_incomplete')

    def test_a9_symlink_huge_infinite_invalid_id_and_bad_notes(self):
        self.make_run('good')
        directory, _, _ = self.make_run('nan')
        write(directory / 'outcome.json', {'status': 'completed', 'metrics': {'pnl': float('inf')}})
        directory, _, _ = self.make_run('huge')
        (directory / 'request.json').write_bytes(b'x' * (JSON_LIMIT + 1))
        directory, _, _ = self.make_run('bad.id')
        directory, _, _ = self.make_run('linked')
        (directory / 'request.json').unlink()
        (directory / 'request.json').symlink_to(self.root / 'experiments/runs/good/request.json')
        write(self.root / 'experiments/runs/good/notes/bad.json', [])
        (self.root / 'experiments/runs/escape').symlink_to(self.root / 'experiments/runs/good', target_is_directory=True)
        runs = {r.id: r for r in self.sources.runs()}
        self.assertEqual(len(runs), 6)
        self.assertEqual(runs['good'].status, 'completed')
        self.assertEqual(runs['good'].warnings, ['Poškozená poznámka'])
        for name in ('nan', 'huge', 'bad.id', 'linked', 'escape'):
            self.assertEqual(runs[name].status, 'corrupt_or_incomplete', name)
        for path in (self.root / '../anything', self.root / 'experiments/runs/escape/result.json'):
            with self.assertRaises((OSError, ValueError)):
                read_bytes(path)

    def test_a5_hash_corruption_and_missing_logs_keep_metrics(self):
        directory, request, outcome = self.make_run()
        run = self.sources.runs()[0]
        self.assertEqual(self.sources.logs(run)['status'], 'chybí')
        target = self.make_logs(directory, request, outcome)
        run = self.sources.runs()[0]
        self.assertEqual(self.sources.logs(run)['status'], 'ověřeno')
        with (target / 'pnl.csv').open('a') as stream:
            stream.write('x')
        self.assertEqual(self.sources.logs(run)['status'], 'nesedí hash')
        self.assertEqual(run.metrics['pnl'], 0)

    def test_a5_eof_fills_after_segment_are_legitimate(self):
        directory, request, outcome = self.make_run()
        timestamp = outcome['actual_end_us']
        outcome['metrics'].update(cash=-20, inventory=2, pnl=0, own_fill_events=1)
        self.make_logs(directory, request, outcome, fills=f'{timestamp},x,B,10,2,-20,2\n')
        run = self.sources.runs()[0]
        logs = self.sources.logs(run)
        self.assertEqual(logs['status'], 'ověřeno')
        self.assertGreater(logs['fills'][-1]['timestamp_us'], request['segment']['end_us'])
        self.assertEqual(logs['pnl'][-1]['timestamp_us'], outcome['last_market_event_us'])
        self.assertEqual(logs['pnl'][-1]['pnl'], 0)

    def test_a5_fills_after_actual_end_are_rejected(self):
        directory, request, outcome = self.make_run()
        self.make_logs(directory, request, outcome, fills=f'{outcome["actual_end_us"] + 1},x,B,10,2,0,0\n')
        self.assertIn('mimo rozsah', self.sources.logs(self.sources.runs()[0])['status'])

    def test_a5_external_saved_path_and_repeated_logs_roots_require_hash(self):
        directory, request, outcome = self.make_run()
        target = self.root / 'other/logs/experiments/run1'
        self.make_logs(directory, request, outcome, target=target)
        request['worker_command'] = ['ignored', str(target)]
        write(directory / 'request.json', request)
        self.assertEqual(self.sources.logs(self.sources.runs()[0])['status'], 'ověřeno')
        request['worker_command'] = []
        write(directory / 'request.json', request)
        sources = Sources(self.root, [self.root / 'missing', target.parent])
        self.assertEqual(sources.logs(sources.runs()[0])['status'], 'ověřeno')
        (target / 'fills.csv').unlink()
        (target / 'fills.csv').symlink_to(target / 'pnl.csv')
        self.assertNotEqual(sources.logs(sources.runs()[0])['status'], 'ověřeno')

    def test_a12_real_three_completed_zero_runs_and_note(self):
        sources = Sources(ROOT)
        runs = [r for r in sources.runs()
                if r.request.get('candidate', {}).get('candidate') == 'r0-tracker-smoke-C001']
        self.assertEqual(len(runs), 3)
        self.assertEqual([r.status for r in runs], ['completed'] * 3)
        self.assertEqual([r.metrics['pnl'] for r in runs], [0] * 3)
        self.assertEqual([n['conclusion'] for r in runs for n in r.notes], ['supported'])
        for run in runs:
            self.assertIn(sources.logs(run)['status'], ('ověřeno', 'chybí'))


if __name__ == '__main__':
    unittest.main()
