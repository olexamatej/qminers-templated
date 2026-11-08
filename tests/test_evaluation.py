"""Observable default CLI, frozen evidence, chronological fitting and comparisons."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from experiment_tools.evaluation import EvaluationSpec, make_plan, run_evaluation
from experiment_tools.evaluation import resolve_fit
from experiment_tools.hb25 import fit
from experiment_tools.store import read_json
from experiment_tools.time_splits import Fold
from experiment_tools.workflow import compare, comparison_table
import test_experiments as fixtures


class Evaluation(unittest.TestCase):
    setUp = fixtures.Experiments.setUp
    register = fixtures.Experiments.register
    run_train = fixtures.Experiments.run_train
    outcome = fixtures.Experiments.outcome

    def test_single_window_research_requires_explicit_legacy_acknowledgement(self):
        import experiment
        for split in ('train', 'check'):
            with self.subTest(split=split), patch.object(sys, 'argv', [
                    'experiment.py', 'run', '--config', 'unused.json', '--split', split]), \
                    patch('sys.stderr'), patch.object(experiment, 'resolve_attribution') as attribution:
                with self.assertRaises(SystemExit) as error:
                    experiment.main()
                self.assertEqual(error.exception.code, 2)
                attribution.assert_not_called()

    def test_legacy_acknowledgement_only_applies_to_historical_windows(self):
        import experiment
        for extra in ([], ['--split', 'validation']):
            with self.subTest(extra=extra), patch.object(sys, 'argv', [
                    'experiment.py', 'run', '--config', 'unused.json', '--legacy-replay', *extra]), \
                    patch('sys.stderr'):
                with self.assertRaises(SystemExit) as error:
                    experiment.main()
                self.assertEqual(error.exception.code, 2)

    def test_legacy_replay_and_frozen_validation_still_dispatch(self):
        import experiment
        for extra in (['--split', 'train', '--legacy-replay'],
                      ['--split', 'check', '--legacy-replay'], ['--split', 'validation']):
            with self.subTest(extra=extra), patch.object(sys, 'argv', [
                    'experiment.py', 'run', '--config', 'unused.json', *extra]), \
                    patch.object(experiment, 'resolve_attribution', return_value=fixtures.ATTRIBUTION), \
                    patch.object(experiment, 'run_candidate', return_value='run') as replay, \
                    patch.object(experiment, 'read_json', return_value={'status': 'completed'}), \
                    patch('sys.stdout'), patch('sys.stderr'):
                self.assertEqual(experiment.main(), 0)
                self.assertEqual(replay.call_args.kwargs['split'], extra[1])

    def ready(self, strategy=fixtures.NO_TRADE):
        self.strategy.write_text(strategy)
        tape = fixtures.TAPE.replace('\n1,Insert', '\n0.4,Insert,x,B,1,95,G\n'
                '0.5,Insert,u,B,1,92,G\n0.6,Insert,y,B,1,94,G\n0.7,Insert,v,B,1,91,G\n0.8,Insert,z,B,1,93,G\n0.9,Insert,w,B,1,90,G\n1,Insert', 1)
        self.tape.write_text(tape)
        self.register()

    def evaluate(self, **kwargs):
        return run_evaluation(self.store, config=self.config, attribution=fixtures.ATTRIBUTION, **kwargs)

    def test_execution_observer_keeps_fold_results_and_publishes_bound_sidecars(self):
        from experiment_tools.store import digest
        self.ready("from simulator.strategy import BaseStrategy\n"
            "from simulator.models import OrderRequest, Side, OrderType\n"
            "class Strategy(BaseStrategy):\n"
            " def __init__(self):\n  super().__init__()\n  self.sent=False\n"
            " def on_order_book_change(self,snapshot,trades):\n"
            "  if snapshot.asks and not self.sent:\n"
            "   self.sent=True\n"
            "   self.send_order(OrderRequest(side=Side.BUY,price=101,quantity=2,order_type=OrderType.IOC))\n")
        off = self.evaluate()
        on = self.evaluate(spec=EvaluationSpec(observe_execution=True))
        self.assertEqual(self.outcome(off)['status'], 'completed')
        self.assertEqual(self.outcome(on)['status'], 'completed', self.outcome(on))
        self.assertEqual(self.outcome(off)['metrics'], self.outcome(on)['metrics'])
        for i in range(1, 6):
            a, b = (self.store.run_dir(run) / 'folds' / str(i) for run in (off, on))
            self.assertEqual(read_json(a / 'result.json'), read_json(b / 'result.json'))
            self.assertEqual((a / 'pnl.csv').read_bytes(), (b / 'pnl.csv').read_bytes())
            self.assertFalse((a / 'execution.json').exists())
            observed = read_json(b / 'execution.json')
            self.assertEqual((observed['run'], observed['fold']), (on, i))
            self.assertEqual(observed['source_sha256'], self.candidate.source_sha256)
            self.assertEqual(observed['actions'], {'submit': 1})
            self.assertEqual(observed['filled_lots'], 2)
            self.assertEqual(observed['fill_matches'], 1)
            self.assertEqual(read_json(b / 'outcome.json')['output_sha256']['execution.json'],
                             digest(b / 'execution.json'))
        self.assertEqual(compare(self.store, [on], off)['rows'][1]['delta_pnl'], 0)

    def test_default_cli_runs_five_future_folds_and_keeps_reserves_closed(self):
        self.ready()
        proc = subprocess.run([sys.executable, str(fixtures.PROJECT / 'experiment.py'), '--root', str(self.root),
                'run', '--config', str(self.config), '--member', 'tester', '--model', 'none', '--effort', 'none'],
                capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
        run = json.loads(proc.stdout)['run']
        outcome = self.outcome(run)
        self.assertEqual(outcome['completed_folds'], 5)
        self.assertEqual(outcome['metrics']['pnl'], 0)
        request = self.store.request(run)
        self.assertEqual(request['evaluation']['scope'], 'train-only')
        for fold in request['evaluation']['folds']:
            self.assertEqual(fold['training'][0][1], fold['validation'][0])
            self.assertLessEqual(fold['validation'][1], 1_000_000)
        self.assertFalse((self.store.base / 'final').exists())
        self.assertTrue((self.store.run_dir(run) / 'source/experiment_tools/evaluation.py').is_file())

    def test_optional_methods_execute_and_stay_separate(self):
        from dashboard.sources import Sources
        from dashboard.app import Api
        self.ready()
        runs=[]
        for protocol in ('rolling-walk-forward-v1','purged-kfold-v1'):
            run=self.evaluate(spec=EvaluationSpec(protocol=protocol,folds=2,embargo_us=1000))
            self.assertEqual(self.outcome(run)['status'],'completed',self.outcome(run))
            plan=self.store.request(run)['evaluation']
            self.assertEqual(plan['protocol'],protocol)
            self.assertEqual(plan['scope'],'train-only')
            for f in plan['folds']:
                self.assertLessEqual(f['validation'][1],self.dataset.segments[0].end_us)
                for lo,hi in f['training']:
                    self.assertTrue(hi<=f['validation'][0]-1000 or lo>=f['validation'][1]+1000)
            runs.append(run)
        with self.assertRaisesRegex(ValueError,'protocol'):
            compare(self.store,[runs[1]],runs[0])
        self.assertIn('Paired fold deltas',comparison_table(compare(self.store,[],runs[1])))
        source=Sources(self.root)
        viewed={r.id:r for r in source.runs()}
        self.assertEqual(viewed[runs[0]].split,'rolling-walk-forward')
        self.assertEqual(viewed[runs[1]].split,'purged-kfold')
        self.assertEqual(viewed[runs[1]].status,'completed',viewed[runs[1]].error)
        labels={s['name'] for s in Api(source).state()['datasets'][0]['segments']}
        self.assertTrue({'rolling-walk-forward','purged-kfold'}<=labels)

    def test_plan_only_cli_creates_no_runs_or_fits(self):
        self.ready()
        before=list((self.store.base/'runs').glob('*'))
        proc=subprocess.run([sys.executable,str(fixtures.PROJECT/'experiment.py'),'--root',str(self.root),
               'run','--config',str(self.config),'--training-method','rolling','--plan-only',
               '--member','tester','--model','none','--effort','none'],capture_output=True,text=True)
        self.assertEqual(proc.returncode,0,proc.stderr)
        plan=json.loads(proc.stdout)
        self.assertEqual(plan['protocol'],'rolling-walk-forward-v1')
        self.assertEqual(len(plan['folds']),5)
        self.assertEqual(before,list((self.store.base/'runs').glob('*')))
        self.assertFalse((self.root/'logs').exists())

    def test_trades_really_execute_and_paired_comparison_works(self):
        self.ready('from simulator.strategy import BaseStrategy\n'
                   'from simulator.models import OrderRequest, Side, OrderType\n'
                   'class Strategy(BaseStrategy):\n'
                   ' def on_order_book_change(self, s, trades):\n'
                   '  self.send_order(OrderRequest(side=Side.BUY, price=101, quantity=1, order_type=OrderType.IOC))\n')
        one = self.evaluate()
        self.assertEqual(self.outcome(one)['status'], 'completed', self.outcome(one))
        self.assertGreater(self.outcome(one)['metrics']['fills'], 0)
        two = self.evaluate()
        comparison = compare(self.store, [two], one)
        self.assertEqual(comparison['rows'][1]['delta_pnl'], 0)
        self.assertEqual([f['delta_pnl'] for f in comparison['rows'][1]['folds']], [0]*5)
        self.assertIn('Paired fold deltas', comparison_table(comparison))
        for fold in self.outcome(one)['folds']:
            m = fold['metrics']
            self.assertAlmostEqual(m['pnl'], m['cash'] + m['inventory']*m['mark_price'] - m['breach_penalty'])

    def test_legacy_and_changed_fold_schedule_cannot_be_compared(self):
        self.ready()
        wf = self.evaluate()
        legacy = self.run_train()
        original = (self.store.run_dir(legacy) / 'request.json').read_bytes()
        for base, other in ((wf, legacy), (legacy, wf)):
            with self.assertRaisesRegex(ValueError, 'incompatible'):
                compare(self.store, [other], base)
        different = self.evaluate(spec=EvaluationSpec(folds=2))
        with self.assertRaisesRegex(ValueError, 'plan_sha256'):
            compare(self.store, [different], wf)
        self.assertEqual((self.store.run_dir(legacy) / 'request.json').read_bytes(), original)

    def test_display_changes_preserve_comparison_but_execution_changes_do_not(self):
        import copy
        from experiment_tools.store import publish,json_bytes
        self.ready()
        run=self.evaluate()
        for field,identifier in (('experiment_tools/workflow.py','display-only'),
                                 ('experiment.py','cli-only'),
                                 ('experiment_tools/evaluation.py','execution-changed'),
                                 ('experiment_tools/execution_observer.py','observer-changed'),
                                 ('experiment_tools/forecast_observer.py','forecast-changed')):
            request=copy.deepcopy(self.store.request(run))
            request['id']=identifier
            request['candidate']['source_sha256'][field]='a'*64
            publish(self.store.run_dir(identifier)/'request.json',json_bytes(request))
            publish(self.store.run_dir(identifier)/'outcome.json',json_bytes(self.outcome(run)))
        self.assertEqual(compare(self.store,['display-only'],run)['rows'][1]['delta_pnl'],0)
        # experiment.py only dispatches to evaluation.worker; CLI changes keep earlier runs comparable.
        self.assertEqual(compare(self.store,['cli-only'],run)['rows'][1]['delta_pnl'],0)
        for identifier in ('execution-changed', 'observer-changed', 'forecast-changed'):
            with self.assertRaisesRegex(ValueError,'execution_source'):
                compare(self.store,[identifier],run)

    def test_parallel_folds_publish_the_same_records_as_sequential_folds(self):
        self.ready('from simulator.strategy import BaseStrategy\n'
                   'from simulator.models import OrderRequest, Side, OrderType\n'
                   'class Strategy(BaseStrategy):\n'
                   ' def on_order_book_change(self, s, trades):\n'
                   '  self.send_order(OrderRequest(side=Side.BUY, price=101, quantity=1, order_type=OrderType.IOC))\n')
        records = {}
        for jobs in ('1', '5'):
            with patch.dict('os.environ', {'QMINERS_FOLD_JOBS': jobs}):
                run = self.evaluate()
            directory = self.store.run_dir(run)
            self.assertEqual(self.outcome(run)['status'], 'completed', self.outcome(run))
            records[jobs] = {str(p.relative_to(directory)): p.read_bytes()
                             for p in sorted((directory / 'folds').rglob('*'))
                             if p.is_file() and p.name not in ('request.json', 'performance.json')}
            profile = read_json(directory / 'performance.json')
            self.assertEqual(profile['fold_workers'], int(jobs))
            self.assertGreater(profile['seconds']['folds_wall'], 0)
            for name in list(records[jobs]):
                if name.endswith('/metadata.json'):
                    metadata = json.loads(records[jobs][name])
                    self.assertGreaterEqual(metadata.pop('runtime_seconds'), 0)
                    self.assertGreater(metadata.pop('process_max_rss_kib'), 0)
                    records[jobs][name] = metadata
            records[jobs]['evaluation_result.json'] = (directory / 'evaluation_result.json').read_bytes()
        self.assertEqual(records['1'], records['5'])

    def test_failed_later_fold_is_not_ranked_as_partial_success(self):
        self.ready('from simulator.strategy import BaseStrategy\nclass Strategy(BaseStrategy):\n'
                   ' def on_order_book_change(self,s,trades):\n'
                   '  if s.timestamp_us > 500000: raise RuntimeError("failed fold fixture")\n')
        run = self.evaluate()
        outcome = self.outcome(run)
        self.assertEqual(outcome['status'], 'failed')
        self.assertLess(outcome['completed_folds'], 5)
        self.assertIn('failed fold fixture', outcome['stderr_tail'])
        with self.assertRaisesRegex(ValueError, 'not completed'):
            compare(self.store, [], run)

    def test_model_availability_and_invalid_schedules_fail_before_measurement(self):
        self.ready()
        with self.assertRaisesRegex(ValueError, 'not available'):
            make_plan(self.dataset, EvaluationSpec(model_available_us=500000))
        with self.assertRaisesRegex(ValueError, 'Source changed'):
            self.strategy.write_text(fixtures.NO_TRADE+'# changed\n')
            self.evaluate()

    def test_dashboard_separates_new_protocol_and_exposes_it_without_fake_curve(self):
        from dashboard.sources import Sources
        from dashboard.app import Api
        from dashboard.compare import compare as dashboard_compare
        self.ready()
        wf = self.evaluate()
        legacy = self.run_train()
        sources = Sources(self.root)
        runs = {r.id:r for r in sources.runs()}
        self.assertEqual(runs[wf].status, 'completed', runs[wf].error)
        self.assertEqual(runs[wf].split, 'walk-forward')
        self.assertEqual(dashboard_compare(runs[wf],runs[legacy]).level, 'incompatible')
        self.assertEqual(sources.logs(runs[wf])['pnl'], [])
        segments = Api(sources).state()['datasets'][0]['segments']
        self.assertIn('walk-forward', [s['name'] for s in segments])

    def test_saved_fold_curves_reach_http_without_logs_and_reject_corruption(self):
        import shutil
        from dashboard.app import create_app
        from dashboard.sources import Sources
        self.ready()
        run = self.evaluate()
        self.assertEqual(self.outcome(run)['status'], 'completed')
        shutil.rmtree(self.root / 'logs')
        client = create_app(self.root).test_client()
        response = client.get('/api/series', query_string={
            'dataset': self.dataset.id, 'split': 'walk-forward', 'runs': run})
        self.assertEqual(response.status_code, 200)
        curves = response.json['runs'][run]['folds']
        self.assertEqual(len(curves), 5)
        for curve, recorded in zip(curves, self.outcome(run)['folds']):
            self.assertEqual(curve['status'], 'ověřeno', curve)
            self.assertEqual(curve['integrity'], 'SHA-256')
            self.assertEqual(curve['pnl'][-1], recorded['metrics']['pnl'])
            start, end = curve['validation']
            self.assertTrue(all(start <= t * 1e6 < end for t in curve['t']))
        target = self.store.run_dir(run) / 'folds/1/pnl.csv'
        original = target.read_bytes()
        target.write_bytes(original.replace(b',0.0', b',1.0'))
        sources = Sources(self.root)
        record = sources.runs()[0]
        self.assertEqual(sources.fold_curves(record)[0]['status'], 'nesedí hash')
        target.write_bytes(original)
        target.unlink()
        self.assertNotEqual(sources.fold_curves(record)[0]['status'], 'ověřeno')
        self.assertEqual(sources.fold_curves(record)[1]['status'], 'ověřeno')

    def test_historical_fold_curves_expose_missing_hash_and_check_terminal_pnl(self):
        from dashboard.sources import Sources
        from experiment_tools.store import json_bytes
        self.ready()
        run = self.evaluate()
        outcome = self.outcome(run)
        for row in outcome['folds']:
            row.pop('output_sha256')
        (self.store.run_dir(run) / 'outcome.json').write_bytes(json_bytes(outcome))
        sources = Sources(self.root)
        record = sources.runs()[0]
        curve = sources.fold_curves(record)[0]
        self.assertEqual(curve['status'], 'ověřeno')
        self.assertEqual(curve['integrity'], 'bez dobového hashe')
        target = self.store.run_dir(run) / 'folds/1/pnl.csv'
        target.write_bytes(target.read_bytes().replace(b',0.0', b',1.0'))
        self.assertNotEqual(sources.fold_curves(record)[0]['status'], 'ověřeno')

    def test_complete_hb8_recipe_archives_all_experts_for_each_reset_fold(self):
        source = (fixtures.PROJECT/'strategies/hybrid_mm_hb8.py').read_text()
        self._verify_complete_hb8_fit(source, 'hb8-ols-v1', {})

    def test_ifj_marker_runs_real_prefix_fits_from_captured_source(self):
        from experiment_tools.ifj import RECIPE
        from experiment_tools.store import digest
        frozen = fixtures.PROJECT / 'experiments/r2-20261107-205200z-insert-fair-jump-mm/submission/ifj_submit_r2.py'
        source = frozen.read_text().replace('class InsertFairMM(BaseStrategy):',
                    "class InsertFairMM(BaseStrategy):\n    FIT_RECIPE = 'ifj-ols-v1'", 1)
        self.strategy.write_text(source)
        rows = ['Time,Operation,OrderId,Side,Volume,Price,Lifespan',
                '0,Insert,1,B,200,99,G', '0.000067,Insert,2,A,150,100,G']
        for number in range(1, 441):
            if number > 1:
                rows.append(f'{number / 2},Cancel,{number + 1},,,,')
            rows.append(f'{number / 2 + .001},Insert,{number + 2},B,10,98,G')
        self.tape.write_text('\n'.join(rows) + '\n')
        self.segments = [dict(name=name, start_us=lo, end_us=hi, initial_exposure='explored')
                         for name, lo, hi in [('train', 0, 200000000),
                                              ('validation', 200000000, 210000000),
                                              ('check', 210000000, 220001001)]]
        self.register()
        with patch.dict('os.environ', {'QMINERS_CACHE_DIR': str(self.root / 'cache'),
                                       'QMINERS_FOLD_JOBS': '1'}):
            run = self.evaluate()  # Same auto selection used by HTTP uploads.
            self.assertEqual(self.outcome(run)['status'], 'completed', self.outcome(run))
            request = self.store.request(run)
            self.assertEqual(request['evaluation']['fit'], RECIPE)
            self.assertIn('experiment_tools/ifj.py', request['candidate']['source_sha256'])
            saved = self.store.run_dir(run) / 'source/strategies/probe.py'
            self.assertEqual(saved.read_text(), source)  # No fitted vectors baked into the source.
            counts = []
            for number in range(1, 6):
                fitted = read_json(self.store.run_dir(run) / f'folds/{number}/fit.json')
                self.assertEqual(fitted['mode'], RECIPE)
                self.assertEqual(len(fitted['coef']), 15)
                self.assertEqual(fitted['extraction']['source_sha256'], digest(saved))
                self.assertLess(fitted['information_end_us'], fitted['fold']['training'][0][1])
                self.assertEqual(fitted['information_start_us'], 0)
                self.assertEqual(fitted['label']['start_us'], 0)
                self.assertGreaterEqual(fitted['first_training_us'], 60000000)
                counts.append(fitted['training_rows'])
            self.assertTrue(all(a < b for a, b in zip(counts, counts[1:])))
            performance = read_json(self.store.run_dir(run) / 'performance.json')
            first_key = performance['cache']['training']['key']
            self.strategy.write_text(source + '\n# distinct captured source\n')
            self.store.add_candidate({'candidate': 'C002', 'hypothesis_revision': 'H001-r1',
                'dataset': self.dataset.id, 'strategy': 'strategies/probe.py', 'params': {}})
            self.config = self.store.base / 'configs/C002.json'
            second = self.evaluate()
            self.assertEqual(self.outcome(second)['status'], 'completed', self.outcome(second))
            changed = read_json(self.store.run_dir(second) / 'performance.json')
            self.assertNotEqual(first_key, changed['cache']['training']['key'])

    def test_ifj_rejects_incompatible_forecast_observer_before_allocating_a_run(self):
        frozen = fixtures.PROJECT / 'experiments/r2-20261107-205200z-insert-fair-jump-mm/submission/ifj_submit_r2.py'
        self.strategy.write_text(frozen.read_text().replace('class InsertFairMM(BaseStrategy):',
            "class InsertFairMM(BaseStrategy):\n    FIT_RECIPE = 'ifj-ols-v1'", 1))
        self.register()
        with self.assertRaisesRegex(ValueError, 'HB8-only forecast observer'):
            self.evaluate(spec=EvaluationSpec(observe_forecast=True))
        self.assertEqual(self.store.list_runs(), [])
    def test_winsorized_hb8_recipe_archives_unclipped_error_and_clip_count(self):
        source = (fixtures.PROJECT/'strategies/hybrid_mm_hb8.py').read_text()
        self._verify_complete_hb8_fit(source, 'hb8-winsor-v1', {})

    def test_normalized_hb8_recipe_runs_all_folds_with_transformed_artifact(self):
        source = (fixtures.PROJECT/'experiments/r2-20261107-211854z-zx7-flow-ewma/strategy.py').read_text()
        self._verify_complete_hb8_fit(source, 'hb8-flow-ewma-v1', {'flow_normalize': True})

    def _verify_complete_hb8_fit(self, source, recipe, params):
        self.strategy.write_text(source)
        rows = ['Time,Operation,OrderId,Side,Volume,Price,Lifespan',
                '0,Insert,b,B,200,99,G', '0.000067,Insert,a,A,150,100,G']
        rows.extend(f'{i/10},Insert,b{i},B,10,98,G' for i in range(1,441))
        self.tape.write_text('\n'.join(rows)+'\n')
        self.segments = [dict(name=name,start_us=a,end_us=b,initial_exposure='explored')
                         for name,a,b in [('train',0,40000000),('validation',40000000,42000000),
                                          ('check',42000000,44000001)]]
        self.register()
        self.store.add_candidate({'candidate':'C002','hypothesis_revision':'H001-r1',
            'dataset':self.dataset.id,'strategy':'strategies/probe.py','params':params})
        self.config = self.store.base/'configs/C002.json'
        run = self.evaluate(spec=EvaluationSpec(fit=recipe))
        self.assertEqual(self.outcome(run)['status'], 'completed', self.outcome(run))
        for number in range(1,6):
            fitted = read_json(self.store.run_dir(run)/f'folds/{number}/fit.json')
            self.assertEqual(fitted['mode'],recipe)
            self.assertEqual(len(fitted['weights']['U_ECOEF']),105)
            self.assertLess(fitted['information_end_us'],fitted['fold']['validation'][0])
            self.assertEqual(fitted['information_start_us'],0)
        request = self.store.request(run)
        self.assertIn('experiment_tools/hb8.py',request['candidate']['source_sha256'])

    def test_known_feature_recipe_and_changed_computation(self):
        source = (fixtures.PROJECT/'strategies/hybrid_mm_hb5.py').read_text()
        self.assertEqual(resolve_fit(source,EvaluationSpec()),'hb25-ols-v1')
        changed=source.replace('def _features(self', 'def _changed_features(self',1)
        with self.assertRaisesRegex(ValueError,'feature computation changed'):
            resolve_fit(changed,EvaluationSpec())
        with self.assertRaisesRegex(ValueError,'provenance'):
            resolve_fit(source,EvaluationSpec(fit='fixed'))
        self.assertEqual(resolve_fit(source,EvaluationSpec(fit='fixed',model_available_us=1)),'fixed')

    def test_walk_forward_batch_cannot_silently_become_a_final_model(self):
        from experiment_tools.runner import run_candidate
        self.ready()
        run=self.evaluate()
        with self.assertRaisesRegex(ValueError,'not a single frozen fitted candidate'):
            run_candidate(self.store,attribution=fixtures.ATTRIBUTION,parent=run,split='validation')


class FitCausality(unittest.TestCase):
    def test_actual_information_containment_and_future_mutation(self):
        rng = np.random.default_rng(74)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            x = np.column_stack((np.ones(400), rng.normal(size=(400,25))))
            ts = np.arange(400)*1_000_000
            y = x @ rng.normal(size=26)
            np.save(root/'features.npy', x)
            def labels(values):
                np.savez(root/'labels.npz', ts=ts, y=values, information_start=ts-60_000_000,
                         information_end=ts+1_005_000, label_available=np.ones(400,dtype=bool))
            fold = Fold('expanding',1,((0,200_000_000),),(200_000_000,300_000_000))
            labels(y)
            (root/'one').mkdir()
            one = fit(fold,root,root/'one')
            changed = y.copy(); changed[ts+1_005_000>=200_000_000] += 10000
            labels(changed)
            (root/'two').mkdir()
            two = fit(fold,root,root/'two')
            self.assertEqual(one,two)
            mask=(ts>=60_000_000)&(ts+1_005_000<200_000_000)
            beta=np.linalg.lstsq(x[mask],y[mask]-y[mask].mean(),rcond=None)[0]
            np.testing.assert_allclose([one['intercept'],*one['coef']],beta,atol=1e-10)
            self.assertEqual(one['training_rows'],int(mask.sum()))


if __name__ == '__main__':
    unittest.main()
