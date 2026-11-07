from concurrent.futures import ThreadPoolExecutor
import gzip
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from threading import Barrier
import unittest
from unittest.mock import patch

from experiment_tools.models import Attribution
from experiment_tools.runner import open_final, run_candidate
from experiment_tools.store import Store, digest, json_bytes, publish, read_json


PROJECT = Path(__file__).resolve().parents[1]
TAPE = ('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n'
        '0,Insert,b,B,10,99,G\n'
        '0.001,Insert,a,A,10,101,G\n'
        '1,Insert,b2,B,10,98,G\n'
        '1.5,Insert,a2,A,10,102,G\n'
        '2,Insert,b3,B,10,97,G\n'
        '2.5,Insert,a3,A,10,103,G\n')
ATTRIBUTION = Attribution(member='tester', model='none', reasoning_effort='none')
NO_TRADE = 'from simulator.strategy import BaseStrategy\nclass Strategy(BaseStrategy):\n pass\n'


class Experiments(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        for folder in ('simulator', 'experiment_tools'):
            shutil.copytree(PROJECT / folder, self.root / folder, ignore=shutil.ignore_patterns('__pycache__'))
        (self.root / 'simulator/_native_manifest.py').unlink(missing_ok=True)
        shutil.copy2(PROJECT / 'experiment.py', self.root / 'experiment.py')
        (self.root / 'strategies').mkdir()
        self.strategy = self.root / 'strategies' / 'probe.py'
        self.strategy.write_text(NO_TRADE)
        self.tape = self.root / 'tape.csv'
        self.tape.write_text(TAPE)
        self.store = Store(self.root)
        self.segments = [dict(name=name, start_us=a, end_us=b, initial_exposure='explored')
                         for name, a, b in [('train', 0, 1000000), ('validation', 1000000, 2000000),
                                            ('check', 2000000, 2500001)]]

    def register(self, *, reserved=False):
        if reserved:
            self.segments[-1] = {**self.segments[-1], 'name': 'test', 'initial_exposure': 'uninspected'}
        self.dataset = self.store.register_dataset(self.tape, name='fixture', provenance='synthetic test',
                                                   segments=self.segments)
        self.store.add_hypothesis({'id': 'H001', 'revision': 1, 'claim': 'No trading yields zero PnL',
                                  'rationale': 'Accounting reference', 'success_criterion': 'PnL=0'})
        self.candidate = self.store.add_candidate({'candidate': 'C001', 'hypothesis_revision': 'H001-r1',
            'dataset': self.dataset.id, 'strategy': 'strategies/probe.py', 'params': {}})
        self.config = self.store.base / 'configs' / 'C001.json'

    def run_train(self):
        return run_candidate(self.store, attribution=ATTRIBUTION, config=self.config, split='train')

    def outcome(self, run_id):
        return read_json(self.store.run_dir(run_id) / 'outcome.json')

    def test_native_build_inputs_are_frozen_and_build_failure_is_retained(self):
        (self.root / 'build_native.py').write_text("raise RuntimeError('native build fixture failure')\n")
        self.register()
        sources = self.candidate.source_sha256
        self.assertIn('build_native.py', sources)
        self.assertIn('simulator/_engine_native_helpers.pxi', sources)
        self.assertNotIn('simulator/_native_manifest.py', sources)
        run = self.run_train()
        self.assertEqual(self.outcome(run)['status'], 'failed')
        self.assertIn('native build fixture failure', self.outcome(run)['stderr_tail'])

    def test_reference_snapshot_records_actual_backend(self):
        self.register()
        run = self.run_train()
        self.assertEqual(self.outcome(run)['status'], 'completed')
        self.assertEqual(self.outcome(run)['backend'], 'simulator.simulator')
        self.assertEqual(self.store.request(run)['expected_backend'], 'simulator.simulator')

    def test_native_snapshot_rebuilds_frozen_sources_and_detects_input_changes(self):
        manifest = PROJECT / 'simulator/_native_manifest.py'
        if not manifest.is_file():
            self.skipTest('Native build is not present')
        import ast
        sources = ast.literal_eval(ast.parse(manifest.read_text()).body[0].value)
        if any(not (PROJECT / name).is_file() or digest(PROJECT / name) != value
               for name, value in sources.items()):
            self.skipTest('Native build is stale')
        for name in [*sources, 'simulator/_native_manifest.py']:
            destination = self.root / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(PROJECT / name, destination)
        with patch.dict(os.environ, {'QMINERS_PYTHON': '0'}):
            self.register()
        binaries = [name for name in self.candidate.source_sha256 if name.endswith(('.so', '.pyd'))]
        self.assertEqual(binaries, [])
        self.assertIn('build_native.py', self.candidate.source_sha256)
        with patch.dict(os.environ, {'QMINERS_PYTHON': '1'}):
            run = self.run_train()
        self.assertEqual(self.outcome(run)['status'], 'completed', self.outcome(run))
        self.assertEqual(self.outcome(run)['backend'], 'simulator._engine_native')
        self.assertEqual(self.outcome(run)['metrics']['pnl'], 0)
        saved = self.store.run_dir(run) / 'source'
        self.assertEqual(digest(saved / 'build_native.py'), self.candidate.source_sha256['build_native.py'])
        source_input = self.root / 'simulator/_engine_native_helpers.pxi'
        source_input.write_bytes(source_input.read_bytes() + b'changed')
        failed = self.run_train()
        self.assertEqual(self.outcome(failed)['status'], 'failed')
        self.assertIn('Source changed', self.outcome(failed)['error']['message'])

    def test_archived_curves_survive_without_local_logs(self):
        from dashboard.sources import Sources
        from dashboard.app import create_app
        self.register()
        run = self.run_train()
        self.assertEqual(self.outcome(run)['status'], 'completed')
        for name in ('pnl.csv', 'fills.csv'):
            self.assertEqual(digest(self.store.run_dir(run) / name),
                             self.outcome(run)['output_sha256'][name])
        shutil.rmtree(self.root / 'logs')
        sources = Sources(self.root)
        record = sources.runs()[0]
        self.assertEqual(sources.logs(record)['status'], 'ověřeno')
        client = create_app(self.root).test_client()
        response = client.get('/api/series', query_string={
            'dataset': self.dataset.id, 'split': 'train', 'runs': run})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['runs'][run]['pnl'][-1], self.outcome(run)['metrics']['pnl'])
        (self.store.run_dir(run) / 'pnl.csv').write_text('tampered')
        self.assertNotEqual(Sources(self.root).logs(record)['status'], 'ověřeno')

    def test_one_partition_for_plain_csv_and_different_gzip_packaging(self):
        self.register()
        before = (self.store.base / 'datasets' / f'{self.dataset.id}.json').read_bytes()
        packed = self.root / 'another-name.csv.gz'
        packed.write_bytes(gzip.compress(TAPE.encode(), mtime=123))
        with self.assertRaises(FileExistsError):
            self.store.register_dataset(packed, name='second', provenance='same content', segments=self.segments)
        self.assertEqual(before, (self.store.base / 'datasets' / f'{self.dataset.id}.json').read_bytes())
        self.assertEqual(digest(self.root / 'data' / 'snapshots' / f'{self.dataset.id}.csv'), self.dataset.id)

    def test_bad_partition_and_explored_final_are_rejected(self):
        for field, value in [('start_us', 999999), ('end_us', 2000001)]:
            segments = [dict(s) for s in self.segments]
            segments[1][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.store.register_dataset(self.tape, name='bad', provenance='test', segments=segments)
        self.segments[-1]['name'] = 'test'
        with self.assertRaises(ValueError):
            self.store.register_dataset(self.tape, name='bad', provenance='test', segments=self.segments)
        self.assertEqual(list((self.store.base / 'datasets').glob('*.json')), [])

    def test_restore_local_cache_keeps_the_locked_registration(self):
        self.register()
        record_path = self.store.base / 'datasets' / f'{self.dataset.id}.json'
        original = record_path.read_bytes()
        cached = self.root / 'data/snapshots' / f'{self.dataset.id}.csv'
        cached.unlink()
        restored = self.store.restore_dataset(self.dataset.id, self.tape)
        self.assertEqual(restored.id, digest(cached))
        self.assertEqual(original, record_path.read_bytes())
        self.tape.write_text('bad replacement')
        with self.assertRaises(ValueError):
            self.store.restore_dataset(self.dataset.id, self.tape)
        self.assertEqual(original, record_path.read_bytes())

    def test_different_frozen_candidate_cannot_replace_final_selection(self):
        self.register(reserved=True)
        train = self.run_train()
        validation = run_candidate(self.store, attribution=ATTRIBUTION, parent=train, split='validation')
        final = run_candidate(self.store, attribution=ATTRIBUTION, parent=validation, split='test', final=True)
        self.assertEqual(self.outcome(final)['status'], 'completed')
        other_spec = {k: v for k, v in self.candidate.model_dump().items()
                      if k not in ('source_sha256', 'created_utc')}
        other_spec['candidate'] = 'C002'
        self.store.add_candidate(other_spec)
        second_train = run_candidate(self.store, attribution=ATTRIBUTION, config=self.store.base / 'configs/C002.json')
        second_validation = run_candidate(self.store, attribution=ATTRIBUTION, parent=second_train, split='validation')
        denied = run_candidate(self.store, attribution=ATTRIBUTION, parent=second_validation, split='test', final=True)
        self.assertEqual(self.outcome(denied)['status'], 'failed')
        self.assertFalse((self.store.run_dir(denied) / 'final_authorization.json').exists())

    def test_revision_history_candidates_results_and_notes_remain_linked(self):
        self.register()
        first = self.run_train()
        original = (self.store.base / 'hypotheses/H001/r1.json').read_bytes()
        self.store.add_note(first, text='Reference behaved as expected', conclusion='supported', attribution=ATTRIBUTION)
        revision = {'id': 'H001', 'revision': 2, 'parent': 'H001-r1', 'change_reason': 'Probe another size',
                    'based_on_runs': [first], 'claim': 'Revised claim', 'rationale': 'Observed reference',
                    'success_criterion': 'Explicit next criterion'}
        self.store.add_hypothesis(revision)
        with self.assertRaises(FileExistsError):
            self.store.add_hypothesis(revision)
        self.assertEqual(original, (self.store.base / 'hypotheses/H001/r1.json').read_bytes())
        history = self.store.history('H001')
        self.assertEqual([r['revision'] for r in history['revisions']], [1, 2])
        self.assertEqual(history['revisions'][1]['based_on_runs'], [first])
        self.assertEqual(history['runs'][0]['notes'][0]['conclusion'], 'supported')
        self.assertEqual(history['candidates'][0]['candidate'], 'C001')

    def test_rerun_uses_saved_code_data_and_environment(self):
        self.register()
        first = self.run_train()
        self.assertEqual(self.outcome(first)['status'], 'completed')
        self.strategy.write_text('raise RuntimeError("working tree changed")\n')
        self.tape.write_text('replacement\n')
        second = run_candidate(self.store, attribution=ATTRIBUTION, parent=first, split='train')
        self.assertEqual(self.outcome(first)['metrics'], self.outcome(second)['metrics'])
        self.assertEqual(self.outcome(second)['status'], 'completed')
        third = self.run_train()
        self.assertEqual(self.outcome(third)['status'], 'failed')
        self.assertIn('Source changed', self.outcome(third)['error']['message'])
        self.assertEqual(len(self.store.list_runs()), 3)

    def test_train_validation_check_chain_has_fresh_accounts(self):
        self.register()
        train = self.run_train()
        validation = run_candidate(self.store, attribution=ATTRIBUTION, parent=train, split='validation')
        check = run_candidate(self.store, attribution=ATTRIBUTION, parent=validation, split='check')
        for run_id in (train, validation, check):
            result = self.outcome(run_id)
            self.assertEqual(result['status'], 'completed')
            self.assertEqual(result['metrics']['pnl'], 0)
            self.assertEqual(result['metrics']['inventory'], 0)
        self.assertEqual(self.store.request(check)['parent'], validation)
        with self.assertRaises(ValueError):
            run_candidate(self.store, attribution=ATTRIBUTION, parent=train, split='check')

    def test_worker_fill_ledger_and_retained_original_results(self):
        self.strategy.write_text('from simulator.strategy import BaseStrategy\n'
            'from simulator.models import OrderRequest, Side, OrderType\n'
            'class Strategy(BaseStrategy):\n'
            ' def __init__(self):\n  super().__init__()\n  self.sent=False\n'
            ' def on_order_book_change(self,snapshot,trades):\n'
            '  if snapshot.asks and not self.sent:\n'
            '   self.sent=True\n'
            '   self.send_order(OrderRequest(side=Side.BUY,price=101,quantity=2,order_type=OrderType.IOC))\n')
        self.register()
        run_id = self.run_train()
        outcome = self.outcome(run_id)
        self.assertEqual(outcome['status'], 'completed')
        self.assertEqual([outcome['metrics'][key] for key in ('cash','inventory','pnl','own_fill_events')],
                         [-202, 2, -4, 1])
        self.assertEqual(read_json(self.store.run_dir(run_id) / 'result.json')['cash'], -202)
        self.assertTrue((self.store.run_dir(run_id) / 'metadata.json').exists())
        self.assertEqual(outcome['exit_code'], 0)
        self.assertGreater(outcome['runtime_seconds'], 0)

    def test_changed_environment_is_a_recorded_failure(self):
        self.register()
        train = self.run_train()
        with patch('experiment_tools.runner.environment', return_value={'python': 'different'}):
            denied = run_candidate(self.store, attribution=ATTRIBUTION, parent=train, split='validation')
        self.assertEqual(self.outcome(denied)['status'], 'failed')
        self.assertIn('Environment differs', self.outcome(denied)['error']['message'])

    def test_worker_exception_keeps_trace_and_failed_parent_cannot_advance(self):
        self.strategy.write_text(NO_TRADE.replace(' pass', ' def __init__(self):\n  raise RuntimeError("injected failure")'))
        self.register()
        failed = self.run_train()
        self.assertEqual(self.outcome(failed)['status'], 'failed')
        stderr = self.root / 'logs/experiments' / failed / 'stderr.txt'
        self.assertIn('injected failure', stderr.read_text())
        with self.assertRaises(ValueError):
            run_candidate(self.store, attribution=ATTRIBUTION, parent=failed, split='validation')

    def test_actual_timeout_kills_worker_and_preserves_attempt(self):
        self.strategy.write_text('from simulator.strategy import BaseStrategy\n'
            'import os\nfrom pathlib import Path\nclass Strategy(BaseStrategy):\n'
            ' def on_order_book_change(self, snapshot, trades):\n'
            '  Path("entered.pid").write_text(str(os.getpid()))\n'
            '  while True: pass\n')
        self.register()
        run_id = run_candidate(self.store, attribution=ATTRIBUTION, config=self.config, timeout=2)
        self.assertEqual(self.outcome(run_id)['error']['type'], 'TimeoutExpired')
        pid = int((self.store.run_dir(run_id) / 'source/entered.pid').read_text())
        with self.assertRaises(ProcessLookupError):
            os.kill(pid, 0)
        self.assertEqual(self.store.list_runs()[0]['status'], 'failed')

    def test_process_death_after_request_is_visible_and_new_attempt_can_succeed(self):
        self.register()
        script = ('from pathlib import Path\nfrom experiment_tools import runner\n'
                  'from experiment_tools.store import Store\nimport sys\n'
                  'original=runner.publish\n'
                  'def stop(path,content):\n original(path,content)\n'
                  ' if Path(path).name=="request.json":\n  print("REQUEST_DURABLE",flush=True)\n  input()\n'
                  'runner.publish=stop\n'
                  'runner.run_candidate(Store(sys.argv[1]),attribution=runner.Attribution(member="t",model="none",reasoning_effort="none"),config=Path(sys.argv[2]))\n')
        with subprocess.Popen([sys.executable, '-c', script, str(self.root), str(self.config)],
                              cwd=PROJECT, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, text=True) as process:
            self.assertEqual(process.stdout.readline().strip(), 'REQUEST_DURABLE')
            process.kill()
            process.communicate(timeout=5)
        records = self.store.list_runs()
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]['status'], 'unfinished')
        successful = self.run_train()
        self.assertEqual(self.outcome(successful)['status'], 'completed')
        self.assertEqual(len(self.store.list_runs()), 2)

    def test_concurrent_publication_has_one_winner_and_complete_json(self):
        barrier = Barrier(2)
        path = self.root / 'record.json'
        def attempt(number):
            barrier.wait(timeout=5)
            try:
                publish(path, json_bytes({'winner': number, 'payload': 'x' * 20000}))
                return number
            except FileExistsError:
                return None
        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = [pool.submit(attempt, number) for number in (1, 2)]
            results = [f.result(timeout=5) for f in futures]
        winner = next(x for x in results if x is not None)
        self.assertEqual(sum(x is not None for x in results), 1)
        self.assertEqual(read_json(path), {'winner': winner, 'payload': 'x' * 20000})

    def test_one_final_opening_with_controlled_concurrency(self):
        self.register(reserved=True)
        barrier = Barrier(2)
        def attempt(run_id):
            request = {'candidate': {'dataset': self.dataset.id}, 'id': run_id, 'bundle': run_id}
            barrier.wait(timeout=5)
            try:
                open_final(self.store, request, None)
                return run_id
            except FileExistsError:
                return None
        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = [pool.submit(attempt, name) for name in ('one', 'two')]
            winners = [f.result(timeout=5) for f in futures]
        self.assertEqual(sum(x is not None for x in winners), 1)
        opening = read_json(self.store.base / 'final' / self.dataset.id / 'opening.json')
        self.assertIn(opening['run'], winners)

    def test_test_requires_final_and_second_candidate_cannot_use_it(self):
        self.register(reserved=True)
        train = self.run_train()
        validation = run_candidate(self.store, attribution=ATTRIBUTION, parent=train, split='validation')
        with self.assertRaises(ValueError):
            run_candidate(self.store, attribution=ATTRIBUTION, parent=validation, split='test')
        final = run_candidate(self.store, attribution=ATTRIBUTION, parent=validation, split='test', final=True)
        self.assertEqual(self.outcome(final)['status'], 'completed')
        duplicate = run_candidate(self.store, attribution=ATTRIBUTION, parent=validation, split='test', final=True)
        self.assertEqual(self.outcome(duplicate)['status'], 'failed')
        self.assertFalse((self.store.run_dir(duplicate) / 'final_authorization.json').exists())
        rejected_retry = run_candidate(self.store, attribution=ATTRIBUTION, parent=validation, split='test', final=True, retry=duplicate)
        self.assertEqual(self.outcome(rejected_retry)['status'], 'failed')

    def test_failed_authorized_final_can_retry_once_without_changing_bundle(self):
        self.strategy.write_text('from simulator.strategy import BaseStrategy\nclass Strategy(BaseStrategy):\n'
            ' def on_order_book_change(self, snapshot, trades):\n'
            '  if snapshot.timestamp_us >= 2000000: raise RuntimeError("final execution failure")\n')
        self.register(reserved=True)
        train = self.run_train()
        validation = run_candidate(self.store, attribution=ATTRIBUTION, parent=train, split='validation')
        failed = run_candidate(self.store, attribution=ATTRIBUTION, parent=validation, split='test', final=True)
        self.assertEqual(self.outcome(failed)['status'], 'failed')
        self.assertTrue((self.store.run_dir(failed) / 'final_authorization.json').exists())
        retry = run_candidate(self.store, attribution=ATTRIBUTION, parent=validation, split='test', final=True, retry=failed)
        self.assertEqual(self.outcome(retry)['status'], 'failed')
        self.assertTrue((self.store.run_dir(retry) / 'final_authorization.json').exists())
        duplicate = run_candidate(self.store, attribution=ATTRIBUTION, parent=validation, split='test', final=True, retry=failed)
        self.assertFalse((self.store.run_dir(duplicate) / 'final_authorization.json').exists())

    def test_candidate_cannot_be_overwritten_and_missing_evidence_is_rejected(self):
        self.register()
        with self.assertRaises(FileExistsError):
            self.store.add_candidate({k: v for k, v in self.candidate.model_dump().items()
                                      if k not in ('source_sha256', 'created_utc')})
        with self.assertRaises(OSError):
            self.store.add_hypothesis({'id': 'H001', 'revision': 2, 'parent': 'H001-r1',
                'change_reason': 'New evidence', 'based_on_runs': ['missing'], 'claim': 'Claim',
                'rationale': 'Reason', 'success_criterion': 'Criterion'})


if __name__ == '__main__':
    unittest.main()
