import copy
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import unittest
from unittest.mock import patch

import test_experiments as fixtures
from experiment_tools.runner import run_candidate
from experiment_tools.store import json_bytes, publish, read_json
from experiment_tools.workflow import compare, comparison_table, doctor, scaffold


class Workflow(unittest.TestCase):
    register = fixtures.Experiments.register
    run_train = fixtures.Experiments.run_train
    outcome = fixtures.Experiments.outcome

    def setUp(self):
        fixtures.Experiments.setUp(self)
        (self.root / 'experiments').mkdir()
        shutil.copy2(fixtures.PROJECT / 'experiments/TEMPLATE.md', self.root / 'experiments/TEMPLATE.md')
        shutil.copy2(fixtures.PROJECT / 'strategies/template_strategy.py', self.root / 'strategies/template_strategy.py')
        shutil.copy2(fixtures.PROJECT / 'pyproject.toml', self.root / 'pyproject.toml')

    def test_scaffold_does_not_register_or_overwrite_and_filled_drafts_can_run(self):
        self.register()
        result = scaffold(self.store, 'new-hypothesis', self.dataset.id, fixtures.ATTRIBUTION)
        directory = Path(result['directory'])
        self.assertFalse(result['registered'])
        self.assertFalse((directory / 'index-row.md').exists())
        self.assertTrue(any('experiment.py try' in step for step in result['next']))
        self.assertFalse((self.store.base / 'hypotheses/new-hypothesis').exists())
        original = (directory / 'README.md').read_bytes()
        self.assertIn('| Člen tímu / model / reasoning effort | tester / `none` / `none` |', original.decode())
        with self.assertRaises(FileExistsError):
            scaffold(self.store, 'new-hypothesis', self.dataset.id, fixtures.ATTRIBUTION)
        self.assertEqual(original, (directory / 'README.md').read_bytes())
        hypothesis = read_json(directory / 'hypothesis.json')
        with self.assertRaises(ValueError):
            self.store.add_hypothesis(hypothesis)
        hypothesis.update(claim='No trades means zero PnL', rationale='Smoke reference', success_criterion='PnL=0')
        self.store.add_hypothesis(hypothesis)
        self.store.add_candidate(read_json(directory / 'candidate.json'))
        run = run_candidate(self.store, attribution=fixtures.ATTRIBUTION, config=self.store.base / 'configs/new-hypothesis-C001.json')
        self.assertEqual(self.outcome(run)['status'], 'completed')
        self.assertEqual(self.outcome(run)['metrics']['pnl'], 0)

    def test_cli_run_requires_model_and_effort_and_records_them(self):
        self.register()
        def run(*flags, **env):
            environment = {k: v for k, v in os.environ.items() if not k.startswith(('QMINERS_', 'CLAUDE', 'CODEX_'))}
            return subprocess.run([sys.executable, str(self.root / 'experiment.py'), '--root', str(self.root), 'run',
                                   '--config', str(self.config), '--split', 'train', '--legacy-replay', *flags],
                                  capture_output=True, text=True, env={**environment, **env})
        missing = run('--member', 'tester', '--model', 'claude-opus-5-5')
        self.assertEqual(missing.returncode, 2)
        self.assertIn('--effort', missing.stderr)
        self.assertEqual(self.store.list_runs(), [])
        completed = run('--member', 'tester', '--effort', 'high', QMINERS_MODEL='claude-opus-5-5')
        self.assertEqual(completed.returncode, 0, completed.stderr)
        request = self.store.request(json.loads(completed.stdout)['run'])
        self.assertEqual(request['attribution'],
                         {'member': 'tester', 'model': 'claude-opus-5-5', 'reasoning_effort': 'high'})

    def test_invalid_scaffold_and_unknown_baseline_leave_no_draft(self):
        self.register()
        for identifier, baseline in [('../escape', None), ('x' * 100, None), ('valid', 'absent')]:
            with self.subTest(identifier=identifier), self.assertRaises((ValueError, OSError)):
                scaffold(self.store, identifier, self.dataset.id, fixtures.ATTRIBUTION, baseline)
        self.assertFalse((self.store.base / 'valid').exists())

    def test_doctor_checks_import_versions_and_the_actual_cached_bytes(self):
        self.register()
        self.assertTrue(doctor(self.store)['ready'])
        original_version = __import__('importlib.metadata', fromlist=['version']).version
        def missing(name):
            if name == 'numpy':
                return '0.0.1'
            return original_version(name)
        with patch('experiment_tools.workflow.importlib.metadata.version', side_effect=missing):
            report = doctor(self.store, self.dataset.id)
        self.assertFalse(report['ready'])
        self.assertFalse(next(c for c in report['checks'] if c['name'] == 'numpy')['ok'])
        cached = self.root / 'data/snapshots' / f'{self.dataset.id}.csv'
        cached.write_text('corrupt')
        self.assertFalse(doctor(self.store, self.dataset.id)['ready'])

    def test_compare_real_loss_to_zero_baseline_and_json_cli(self):
        self.register()
        baseline = self.run_train()
        self.strategy.write_text('from simulator.strategy import BaseStrategy\n'
            'from simulator.models import OrderRequest,Side,OrderType\n'
            'class Strategy(BaseStrategy):\n'
            ' def __init__(self):\n  super().__init__()\n  self.sent=False\n'
            ' def on_order_book_change(self,snapshot,trades):\n'
            '  if snapshot.asks and not self.sent:\n'
            '   self.sent=True\n'
            '   self.send_order(OrderRequest(side=Side.BUY,price=101,quantity=2,order_type=OrderType.IOC))\n')
        self.store.add_candidate({'candidate':'C002', 'hypothesis_revision':'H001-r1',
                                 'dataset':self.dataset.id, 'strategy':'strategies/probe.py'})
        candidate = run_candidate(self.store, attribution=fixtures.ATTRIBUTION, config=self.store.base / 'configs/C002.json')
        comparison = compare(self.store, [candidate], baseline)
        self.assertEqual([r['delta_pnl'] for r in comparison['rows']], [0, -4])
        self.assertEqual(comparison['rows'][1]['metrics']['inventory'], 2)
        self.assertIn('-4', comparison_table(comparison))
        result = subprocess.run([sys.executable, str(self.root / 'experiment.py'), '--root', str(self.root),
                                 'compare', candidate, '--baseline', baseline, '--json'],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)['rows'][1]['delta_pnl'], -4)

    def test_comparison_rejects_each_changed_condition_and_never_reads_final_results(self):
        self.register()
        baseline = self.run_train()
        request, outcome = self.store.request(baseline), self.outcome(baseline)
        for field in ('dataset', 'segment', 'environment', 'account_mode', 'backend', 'execution_config',
                      'execution_source', 'measured_events', 'last_market_event_us'):
            other_request, other_outcome = copy.deepcopy(request), copy.deepcopy(outcome)
            if field == 'dataset': other_request['dataset']['id'] = 'a' * 64
            elif field == 'segment': other_request['segment']['end_us'] += 1
            elif field == 'environment': other_request['environment']['python'] = '0.0.0'
            elif field == 'account_mode': other_request['account_mode'] = 'other'
            elif field == 'backend': other_outcome['backend'] = 'simulator._engine_native'
            elif field == 'execution_config': other_outcome['execution_config']['max_position'] += 1
            elif field == 'execution_source': other_request['candidate']['source_sha256']['simulator/simulator.py'] = 'b' * 64
            else: other_outcome[field] += 1
            identifier = field.replace('_', '-')
            publish(self.store.run_dir(identifier) / 'request.json', json_bytes(other_request))
            publish(self.store.run_dir(identifier) / 'outcome.json', json_bytes(other_outcome))
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, field):
                compare(self.store, [identifier], baseline)
        final = copy.deepcopy(request)
        final['final'] = True
        final['segment']['name'] = 'test'
        publish(self.store.run_dir('closed-final') / 'request.json', json_bytes(final))
        with self.assertRaisesRegex(ValueError, 'Final/test'):
            compare(self.store, ['closed-final'], baseline)
        self.assertFalse((self.store.run_dir('closed-final') / 'outcome.json').exists())

    def test_comparison_refuses_failed_and_cross_split_runs(self):
        self.register()
        train = self.run_train()
        validation = run_candidate(self.store, attribution=fixtures.ATTRIBUTION, parent=train, split='validation')
        with self.assertRaisesRegex(ValueError, 'segment'):
            compare(self.store, [validation], train)
        self.strategy.write_text('raise RuntimeError("changed")')
        failed = self.run_train()
        with self.assertRaisesRegex(ValueError, 'not completed'):
            compare(self.store, [failed], train)


if __name__ == '__main__':
    unittest.main()
