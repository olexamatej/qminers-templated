"""The fast loop must distinguish evidence, risk, repeats and incompatible scores."""

import copy
import hashlib
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from experiment_tools.iteration import Screen, cohorts, focus, focus_table, idea, judge
from experiment_tools.models import Attribution
from experiment_tools.store import Store, json_bytes, read_json


PROJECT = Path(__file__).parents[1]
ATTRIBUTION = Attribution(member='tester', model='none', reasoning_effort='none')


class Iteration(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.store = Store(self.root)
        self.save('baseline')

    def save(self, identifier, pnls=None, penalty=0, dd=10, request_change=None):
        pnls = pnls or [100] * 5
        directory = self.store.run_dir(identifier)
        directory.mkdir(parents=True)
        content = f'# frozen {identifier}\n'.encode()
        source = directory / 'source/strategies/parent.py'
        source.parent.mkdir(parents=True)
        source.write_bytes(content)
        plan = [{'fold': i + 1, 'training': [[0, (i + 1) * 1000000]],
                 'validation': [(i + 1) * 1000000, (i + 2) * 1000000]} for i in range(5)]
        request = {'candidate': {'candidate': identifier, 'hypothesis_revision': 'hyp-r1',
                'strategy': 'strategies/parent.py', 'dataset': 'a' * 64, 'params': {'K': 2}, 'seed': 42,
                'artifacts': [], 'source_sha256': {'strategies/parent.py': hashlib.sha256(content).hexdigest(),
                                                  'simulator/simulator.py': 'b' * 64}},
            'dataset': {'id': 'a' * 64}, 'final': False, 'segment': {'name': 'train'},
            'account_mode': 'reset', 'environment': {'python': '3.13'},
            'evaluation': {'protocol': 'expanding-walk-forward-v1', 'fit': 'fixed',
                'plan_sha256': 'c' * 64, 'account_mode': 'reset', 'folds': plan,
                'requested_spec': {'protocol': 'expanding-walk-forward-v1', 'fit': 'fixed',
                    'folds': 5, 'initial_train_fraction': 0.375, 'model_available_us': 1,
                    'embargo_us': 0, 'training_window_us': None,
                    'observe_execution': False, 'observe_forecast': False}}}
        if request_change:
            request_change(request)
        folds = [{'fold': i + 1, 'validation': p['validation'],
                  'metrics': {'pnl': pnl, 'breach_penalty': penalty / 5, 'drawdown_sampled': dd}}
                 for i, (p, pnl) in enumerate(zip(plan, pnls, strict=True))]
        outcome = {'status': 'completed', 'planned_folds': 5, 'completed_folds': 5,
                   'folds': folds, 'validation_seconds': 5, 'runtime_seconds': 1,
                   'backend': 'simulator._engine_native', 'execution_config': {'latency': 5},
                   'metrics': {'pnl': sum(pnls), 'breach_penalty': penalty, 'drawdown_sampled': dd}}
        (directory / 'request.json').write_bytes(json_bytes(request))
        (directory / 'outcome.json').write_bytes(json_bytes(outcome))
        return request, outcome

    def test_real_store_and_cli_separate_gain_risk_concentration_and_plateau(self):
        self.save('gain', [104] * 5)
        self.save('risky', [110] * 5, penalty=1)
        self.save('concentrated', [130, 100, 100, 100, 100])
        self.save('tiny', [100.5] * 5)
        self.save('loss', [99] * 5)
        result = focus(self.store, 'baseline')
        states = {r['candidate']: r['screen'] for r in result['rows']}
        self.assertEqual(states, {'gain': 'advance', 'risky': 'inspect', 'concentrated': 'inspect',
                                  'tiny': 'stop', 'loss': 'stop'})
        self.assertEqual(result['rows'][0]['candidate'], 'gain')
        self.assertEqual(result['rows'][0]['paired_deltas'], [4] * 5)
        self.assertEqual(result['counts'], {'advance': 1, 'inspect': 2, 'stop': 2, 'repeat': 0})
        self.assertIn('disabled', result['next_questions'][-1]['question'])
        cli = subprocess.run([sys.executable, str(PROJECT / 'experiment.py'), '--root', str(self.root),
                              'focus', '--baseline', 'baseline', '--json'], capture_output=True, text=True)
        self.assertEqual(cli.returncode, 0, cli.stderr)
        self.assertEqual(json.loads(cli.stdout)['counts'], result['counts'])
        self.assertIn('inspect', focus_table(result))

    def test_held_out_results_are_never_opened_in_scan_or_as_baseline(self):
        for segment in ('validation', 'check', 'test'):
            self.save(segment, request_change=lambda r, s=segment: r['segment'].update(name=s))
        self.save('final', request_change=lambda r: r.update(final=True))
        original = __import__('experiment_tools.iteration', fromlist=['read_json']).read_json
        opened = []
        def read(path):
            opened.append(Path(path))
            return original(path)
        with patch('experiment_tools.iteration.read_json', side_effect=read):
            result = focus(self.store, 'baseline')
            for name in ('validation', 'check', 'test', 'final'):
                with self.assertRaisesRegex(ValueError, 'train only'):
                    focus(self.store, name)
        self.assertEqual(result['rows'], [])
        self.assertFalse(any(p.name == 'outcome.json' and p.parent.name != 'baseline' for p in opened))

    def test_provenance_different_context_corrupt_incomplete_and_shuffled_folds_are_excluded(self):
        self.save('remote', request_change=lambda r: r.update(evidence_origin='remote-http-client-receipt-v1'))
        self.save('other-engine', request_change=lambda r: r['environment'].update(python='0'))
        self.save('shuffled')
        path = self.store.run_dir('shuffled') / 'outcome.json'
        outcome = read_json(path)
        outcome['folds'].reverse()
        path.write_bytes(json_bytes(outcome))
        self.save('bad-sum')
        path = self.store.run_dir('bad-sum') / 'outcome.json'
        outcome = read_json(path)
        outcome['metrics']['pnl'] += 1
        path.write_bytes(json_bytes(outcome))
        self.save('pending')
        (self.store.run_dir('pending') / 'outcome.json').unlink()
        self.save('failed')
        (self.store.run_dir('failed') / 'outcome.json').write_text('{"status":"failed"}')
        self.save('corrupt')
        (self.store.run_dir('corrupt') / 'outcome.json').write_text('bad json')
        result = focus(self.store, 'baseline')
        self.assertEqual(result['rows'], [])
        self.assertEqual(len(result['excluded']), 7)
        reasons = ' '.join(r['reason'] for r in result['excluded'])
        for text in ('provenance', 'environment', 'Fold IDs', 'PnL sum', 'pending'):
            self.assertIn(text, reasons)

    def test_repeats_are_not_new_ideas_and_same_input_disagreement_needs_review(self):
        original = self.store.request('baseline')
        for name, pnls in [('repeat', [100] * 5), ('unstable', [110] * 5)]:
            self.save(name, pnls)
            request = self.store.request(name)
            request['candidate'] = copy.deepcopy(original['candidate'])
            (self.store.run_dir(name) / 'request.json').write_bytes(json_bytes(request))
        result = focus(self.store, 'baseline')
        rows = {r['run']: r for r in result['rows']}
        self.assertEqual(rows['repeat']['screen'], 'repeat')
        self.assertEqual(rows['unstable']['screen'], 'inspect')
        self.assertIn('reproducibility', rows['unstable']['reasons'][0])

    def test_baseline_menu_keeps_incompatible_high_scores_in_separate_cohorts(self):
        self.save('better', [110] * 5)
        self.save('different-engine', [1000] * 5, request_change=lambda r: r['environment'].update(python='0'))
        self.save('held-out', [10000] * 5, request_change=lambda r: r['segment'].update(name='test'))
        result = cohorts(self.store, 'a' * 64)
        self.assertEqual(len(result['cohorts']), 2)
        by_count = {g['count']: g for g in result['cohorts']}
        self.assertEqual(by_count[2]['run'], 'better')
        self.assertEqual(by_count[2]['top_pnl'], 550)
        self.assertEqual(by_count[1]['run'], 'different-engine')
        self.assertEqual(cohorts(self.store, 'f' * 64)['cohorts'], [])

    def test_idea_copies_exact_parent_params_plan_and_keeps_a_separate_baseline(self):
        request = self.store.request('baseline')
        spec = request['evaluation']['requested_spec']
        spec.update(observe_execution=True, embargo_us=17)
        (self.store.run_dir('baseline') / 'request.json').write_bytes(json_bytes(request))
        result = idea(self.store, 'r3-one-mechanism', 'baseline', 'Improve selection',
                      'Test one causal input', 'Disable only this input', ATTRIBUTION, Screen(min_gain_pct=3))
        directory = Path(result['directory'])
        self.assertFalse(result['registered'])
        self.assertEqual((directory / 'strategy.py').read_bytes(),
                         (self.store.run_dir('baseline') / 'source/strategies/parent.py').read_bytes())
        self.assertEqual((directory / 'baseline.py').read_bytes(), (directory / 'strategy.py').read_bytes())
        candidate = read_json(directory / 'candidate.json')
        self.assertEqual(candidate['params'], {'K': 2})
        self.assertEqual(candidate['seed'], 42)
        self.assertIn('--fit fixed', result['run_command'])
        self.assertIn('--observe-execution', result['run_command'])
        self.assertIn('--embargo-us 17', result['run_command'])
        self.assertIn('--min-gain-pct 3', result['focus_command'])
        self.assertEqual(read_json(directory / 'hypothesis.json')['based_on_runs'], ['baseline'])
        self.assertFalse((self.root / 'experiments/configs').exists())
        before = {p.name: p.read_bytes() for p in directory.iterdir()}
        with self.assertRaises(FileExistsError):
            idea(self.store, 'r3-one-mechanism', 'baseline', 'X', 'Y', 'Z', ATTRIBUTION)
        self.assertEqual(before, {p.name: p.read_bytes() for p in directory.iterdir()})

    def test_invalid_idea_leaves_no_draft_and_tampered_parent_is_rejected(self):
        for name, claim in [('../escape', 'claim'), ('empty', '  ')]:
            with self.assertRaises(ValueError):
                idea(self.store, name, 'baseline', claim, 'mechanism', 'control', ATTRIBUTION)
        (self.store.run_dir('baseline') / 'source/strategies/parent.py').write_text('changed')
        with self.assertRaisesRegex(ValueError, 'checksum'):
            idea(self.store, 'tampered', 'baseline', 'claim', 'mechanism', 'control', ATTRIBUTION)
        self.assertFalse((self.root / 'experiments/tampered').exists())

    def test_historical_default_is_recovered_only_when_every_interval_matches(self):
        from experiment_tools.evaluation import EvaluationSpec, make_plan
        from experiment_tools.models import Dataset
        request = self.store.request('baseline')
        request['dataset'] = dict(id='a' * 64, name='synthetic', provenance='test only', original_path='tape.csv',
            original_sha256='a' * 64, rows=20, first_us=0, last_us=10000000,
            segments=[dict(name=n, start_us=a, end_us=b, initial_exposure='explored')
                      for n, a, b in [('train', 0, 6000000), ('validation', 6000000, 8000000),
                                      ('check', 8000000, 10000001)]])
        request['evaluation'].pop('requested_spec')
        request['evaluation']['model_available_us'] = 1
        plan = json.loads(json_bytes([f.to_dict() for f in make_plan(Dataset.model_validate(request['dataset']), EvaluationSpec())]))
        request['evaluation']['folds'] = plan
        outcome = read_json(self.store.run_dir('baseline') / 'outcome.json')
        for f, p in zip(outcome['folds'], plan, strict=True):
            f['validation'] = p['validation']
        outcome['validation_seconds'] = 3.75
        (self.store.run_dir('baseline') / 'request.json').write_bytes(json_bytes(request))
        (self.store.run_dir('baseline') / 'outcome.json').write_bytes(json_bytes(outcome))
        result = idea(self.store, 'old-default', 'baseline', 'claim', 'mechanism', 'control', ATTRIBUTION)
        self.assertIn('--initial-train-fraction 0.375', result['run_command'])
        request['evaluation']['folds'][0]['training'][0][1] -= 1
        (self.store.run_dir('baseline') / 'request.json').write_bytes(json_bytes(request))
        with self.assertRaisesRegex(ValueError, 'differs from default'):
            idea(self.store, 'unrecoverable', 'baseline', 'claim', 'mechanism', 'control', ATTRIBUTION)
        self.assertFalse((self.root / 'experiments/unrecoverable').exists())

    def test_custom_risk_budget_changes_screen_without_hiding_the_cost(self):
        self.save('risk', [110] * 5, penalty=5, dd=20)
        result = focus(self.store, 'baseline', screen=Screen(max_penalty=5, max_drawdown=20))
        self.assertEqual(result['rows'][0]['screen'], 'advance')
        self.assertEqual(result['rows'][0]['metrics']['breach_penalty'], 5)
        for policy in (dict(min_gain_pct=float('nan')), dict(max_penalty=-1), dict(min_wins=0)):
            with self.assertRaises(ValueError):
                Screen(**policy)
        with self.assertRaisesRegex(ValueError, 'exceeds'):
            focus(self.store, 'baseline', screen=Screen(min_wins=6))

    def test_screen_properties_scaling_fold_permutation_and_negative_baselines(self):
        rng = random.Random(91043)
        for case in range(100):
            base_pnl = rng.choice([-500.0, 0.0, 500.0])
            deltas = [rng.randint(-30, 40) for _ in range(5)]
            baseline = {'metrics': {'pnl': base_pnl, 'breach_penalty': 5, 'drawdown_sampled': 10}}
            row = {'delta_pnl': sum(deltas), 'folds': [{'delta_pnl': d} for d in deltas],
                   'metrics': {'pnl': base_pnl + sum(deltas), 'breach_penalty': 4, 'drawdown_sampled': 9}}
            result = judge(row, baseline, Screen())
            with self.subTest(case=case):
                self.assertEqual(result['wins'], len([d for d in deltas if d > 0]))
                self.assertEqual(result['gain_threshold'], abs(base_pnl) * .02)
                shuffled = copy.deepcopy(row)
                rng.shuffle(shuffled['folds'])
                self.assertEqual(judge(shuffled, baseline, Screen())['screen'], result['screen'])
                scale = rng.choice([0.1, 2, 100])
                scaled_base, scaled_row = copy.deepcopy(baseline), copy.deepcopy(row)
                for metrics in (scaled_base['metrics'], scaled_row['metrics']):
                    for key in metrics:
                        metrics[key] *= scale
                scaled_row['delta_pnl'] *= scale
                for fold in scaled_row['folds']:
                    fold['delta_pnl'] *= scale
                self.assertEqual(judge(scaled_row, scaled_base, Screen())['screen'], result['screen'])


if __name__ == '__main__':
    unittest.main()
