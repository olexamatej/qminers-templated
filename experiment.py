"""Append-only local research: register data, hypotheses, candidates, and replay attempts."""

import argparse
import json
from pathlib import Path
import sys

from experiment_tools.attribution import resolve_attribution
from experiment_tools.runner import run_candidate, worker
from experiment_tools.store import Store, read_json
from experiment_tools.workflow import compare, comparison_table, doctor, scaffold
from experiment_tools.catalog import catalog
from experiment_tools.evaluation import EvaluationSpec, run_evaluation, make_plan, PROTOCOL_METHODS
from experiment_tools.batch import run_batch


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parent)
    # Required on every command that records work; see experiment_tools/attribution.py for detection.
    attributed = argparse.ArgumentParser(add_help=False)
    who = attributed.add_argument_group('attribution (default: QMINERS_* or the calling Claude Code/Codex session)')
    who.add_argument('--member', help='Team member responsible; default: Git user.name')
    who.add_argument('--model', help='Exact AI model ID that did the work, e.g. claude-opus-5-5')
    who.add_argument('--effort', dest='reasoning_effort', metavar='EFFORT', help='Reasoning effort the session ran with, e.g. high')
    sub = parser.add_subparsers(dest='command', required=True)
    overview = sub.add_parser('catalog', help='Generate or check experiment views from existing records')
    mode = overview.add_mutually_exclusive_group(required=True)
    mode.add_argument('--write', action='store_true', help='Refresh generated index and report sections')
    mode.add_argument('--check', action='store_true', help='Fail if generated views are stale')
    health = sub.add_parser('doctor', help='Check Python, imports, dependency versions and cached locked data')
    health.add_argument('--dataset', help='Check only this registered dataset; default checks all')
    new = sub.add_parser('new', parents=[attributed], help='Create editable report/strategy/JSON drafts without registering or running')
    new.add_argument('id')
    new.add_argument('--dataset', required=True)
    new.add_argument('--baseline', help='Existing development run to reference in the draft report')
    comparison = sub.add_parser('compare', help='Compare completed development runs under identical conditions')
    comparison.add_argument('runs', nargs='+')
    comparison.add_argument('--baseline', required=True)
    comparison.add_argument('--json', action='store_true', help='Machine-readable context, parameters and metrics')
    screening = argparse.ArgumentParser(add_help=False)
    screening.add_argument('--min-gain-pct', type=float, default=2.0, help='Development screen: gain / abs(baseline PnL), default 2%%')
    screening.add_argument('--min-gain', type=float, default=0.0, help='Additional absolute PnL improvement floor')
    screening.add_argument('--min-wins', type=int, help='Minimum positive paired folds; default ceil(60%% of folds)')
    screening.add_argument('--max-penalty', type=float, help='Default: baseline penalty')
    screening.add_argument('--max-drawdown', type=float, help='Default: baseline sampled drawdown')
    screening.add_argument('--min-t', type=float, default=2.0,
                           help='Minimum paired block t-statistic (experiment_tools/paired.py), default 2')
    focus = sub.add_parser('focus', parents=[screening], help='Read saved train results: advance, inspect or stop against one exact baseline')
    focus.add_argument('--baseline', help='Completed canonical walk-forward run ID; omitted lists separate compatible cohorts')
    focus.add_argument('--dataset', help='Filter the baseline menu by exact dataset hash')
    focus.add_argument('--runs', nargs='+', help='Specific run IDs; default scans canonical train records on the same dataset')
    focus.add_argument('--limit', type=int, default=12, help='Maximum displayed rows; JSON retains every result')
    focus.add_argument('--json', action='store_true')
    idea = sub.add_parser('idea', parents=[attributed, screening], help='Draft one mechanism from the frozen measured parent, with controls and a fixed screen')
    idea.add_argument('id')
    idea.add_argument('--baseline', required=True)
    idea.add_argument('--claim', required=True)
    idea.add_argument('--mechanism', required=True)
    idea.add_argument('--control', required=True, help='Disabled or other falsifying control')
    trial = sub.add_parser('try', parents=[attributed, screening],
                           help='One step: publish hypothesis, register variants, run walk-forward, compare, record')
    trial.add_argument('id', help='Experiment directory created by idea/new (experiments/<id>)')
    trial.add_argument('--variant', action='append', default=[], metavar='NAME[:KEY=VALUE,...]',
                       help='Constructor overrides on experiments/<id>/strategy.py; repeat. '
                            'Names off/control/disabled must reproduce the baseline exactly')
    trial.add_argument('--baseline', help='Measured walk-forward run; default: hypothesis based_on_runs[0]')
    trial.add_argument('--control', action='append', default=[], metavar='NAME', help='Extra control variant name')
    trial.add_argument('--workers', type=int, help='Concurrent evaluations; default cpu_count // folds')
    trial.add_argument('--rerun', action='store_true', help='Measure again even when an identical run exists')
    trial.add_argument('--no-catalog', action='store_true', help='Skip catalog --write afterwards')
    trial.add_argument('--timeout', type=float, default=900)
    trial.add_argument('--json', action='store_true')
    pairs = sub.add_parser('paired', help='Paired block statistics of one run against a baseline run')
    pairs.add_argument('run')
    pairs.add_argument('--baseline', required=True)
    pairs.add_argument('--json', action='store_true')
    explain = sub.add_parser('explain', help='Replay a run with an observer: PnL by send site, markouts, inventory')
    explain.add_argument('run')
    explain.add_argument('--baseline', help='Also replay this run and show the differences')
    explain.add_argument('--folds', type=int, nargs='+', help='Only these fold numbers; default all')
    explain.add_argument('--horizons', type=float, nargs='+', default=[0.1, 1.0, 5.0, 30.0],
                         help='Markout horizons in seconds')
    explain.add_argument('--out', type=Path, help='Also write the markdown report here')
    explain.add_argument('--json', action='store_true')
    dataset = sub.add_parser('dataset', help='Register an immutable dataset and lock its one partition')
    dataset.add_argument('--file', type=Path, required=True)
    dataset.add_argument('--splits', type=Path, required=True, help='JSON object with a segments array')
    dataset.add_argument('--name', required=True)
    dataset.add_argument('--provenance', required=True)
    cache = sub.add_parser('cache', help='Restore ignored local data for an existing registration')
    cache.add_argument('--dataset', required=True)
    cache.add_argument('--file', type=Path, required=True)
    for command in ('hypothesis', 'candidate'):
        entry = sub.add_parser(command, help=f'Publish a new immutable {command} record')
        entry.add_argument('--file', type=Path, required=True)
    run = sub.add_parser('run', parents=[attributed], help='Default: five expanding walk-forward folds inside train')
    source = run.add_mutually_exclusive_group(required=True)
    source.add_argument('--config', type=Path)
    source.add_argument('--from', dest='parent')
    run.add_argument('--split', choices=('train', 'validation', 'check'),
                     help='Explicit legacy single-window replay; omitted means walk-forward')
    run.add_argument('--legacy-replay', action='store_true',
                     help='Acknowledge historical single-window train/check reproduction; new research uses walk-forward')
    run.add_argument('--training-method', choices=('expanding', 'rolling', 'purged-kfold'), help='Default: expanding')
    run.add_argument('--training-window-us', type=int, help='Fixed rolling training duration; default: first training window')
    run.add_argument('--embargo-us', type=int, default=0, help='Extra gap beyond actual information-interval purging')
    run.add_argument('--observe-forecast', action='store_true', help='Store causal HB8 forecast-scale diagnostics')
    run.add_argument('--observe-execution', action='store_true', help='Store compact per-fold execution counts and digests')
    run.add_argument('--plan-only', action='store_true', help='Print fold timestamps without fitting, replay or run records')
    run.add_argument('--fit', choices=('auto', 'maker-value-v1', 'fixed', 'hb25-ols-v1', 'hb25-all-trades-ols-v1', 'hb25-r2r3-ols-v1', 'hb8-ols-v1', 'hb8-flow-ewma-v1', 'hb8-winsor-v1', 'yx-policy-v1', 'yx-model-v1', 'hb25-ols-v1+tox-v1', 'hb25-ols-v1+tox-v2', 'ifj-ols-v1', 'trade-history-v1'), default='auto')
    run.add_argument('--folds', type=int, default=5)
    run.add_argument('--initial-train-fraction', type=float, default=0.375)
    run.add_argument('--model-available-us', type=int, default=0,
                     help='Availability provenance for an explicitly frozen learned model')
    run.add_argument('--timeout', type=float, default=900)
    batch = sub.add_parser('batch', parents=[attributed],
                           help='Evaluate candidates concurrently with the default five-fold train-only plan')
    batch.add_argument('--config', type=Path, nargs='+', required=True)
    batch.add_argument('--workers', type=int, default=2)
    batch.add_argument('--timeout', type=float, default=900, help='Timeout for each complete evaluation')
    final = sub.add_parser('final', parents=[attributed], help='Explicitly open a reserved test for a frozen validation candidate')
    final.add_argument('--from', dest='parent', required=True)
    final.add_argument('--retry', help='Failed final attempt to retry, once, with the identical bundle')
    final.add_argument('--timeout', type=float, default=900)
    note = sub.add_parser('note', parents=[attributed], help='Append an interpretation without editing earlier claims or results')
    note.add_argument('--run', required=True)
    note.add_argument('--text', required=True)
    note.add_argument('--conclusion', choices=('supported', 'refuted', 'inconclusive', 'comment'), default='comment')
    sub.add_parser('list', help='Read every attempt, including failures and unfinished/corrupt records')
    history = sub.add_parser('history', help='Read hypothesis revisions, candidates, runs and interpretations')
    history.add_argument('hypothesis')
    args = parser.parse_args()
    if args.command == 'run':
        if args.split in ('train', 'check') and not args.legacy_replay:
            parser.error('New research requires expanding walk-forward: omit --split. '
                         'Historical train/check reproduction requires --legacy-replay.')
        if args.legacy_replay and args.split not in ('train', 'check'):
            parser.error('--legacy-replay requires --split train or --split check')
    store = Store(args.root)
    try:
        if args.command in ('new', 'idea', 'run', 'batch', 'final', 'note', 'try'):
            attribution = resolve_attribution(store.root, member=args.member, model=args.model,
                                              reasoning_effort=args.reasoning_effort)
            print(f'attribution: {attribution.member} / {attribution.model} / {attribution.reasoning_effort}',
                  file=sys.stderr)
        if args.command == 'try':
            from experiment_tools.iteration import Screen
            from tools.fastloop import parse_variant, print_result, run_try
            screen = Screen(args.min_gain_pct, args.min_gain, args.min_wins, args.max_penalty, args.max_drawdown, args.min_t)
            result = run_try(store, args.id, variants=[parse_variant(v) for v in args.variant],
                             attribution=attribution, baseline=args.baseline, controls=args.control,
                             workers=args.workers, rerun=args.rerun, screen=screen, timeout=args.timeout,
                             write_catalog=not args.no_catalog)
            print_result(result, args.json)
            return 0 if all('error' not in row for row in result['rows']) else 1
        if args.command == 'paired':
            from experiment_tools.paired import paired, table
            result = paired(store, args.run, args.baseline)
            print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else table(result))
            return 0
        if args.command == 'explain':
            from tools.explain_run import explain_command
            return explain_command(store, args)
        if args.command in ('focus', 'idea'):
            from experiment_tools.iteration import Screen, cohorts, cohort_table, focus as focus_results, focus_table, idea as draft_idea
            screen = Screen(args.min_gain_pct, args.min_gain, args.min_wins, args.max_penalty, args.max_drawdown, args.min_t)
            if args.command == 'focus':
                if args.limit < 1:
                    raise ValueError('--limit must be positive')
                if args.baseline:
                    if args.dataset:
                        raise ValueError('--dataset filters the baseline menu; --baseline already fixes the dataset')
                    result = focus_results(store, args.baseline, args.runs, screen)
                    rendered = focus_table(result, args.limit)
                else:
                    if args.runs:
                        raise ValueError('--runs requires --baseline')
                    result = cohorts(store, args.dataset)
                    rendered = cohort_table(result, args.limit)
                print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else rendered)
            else:
                result = draft_idea(store, args.id, args.baseline, args.claim, args.mechanism, args.control, attribution, screen)
                print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0
        elif args.command == 'catalog':
            stale = catalog(store.root, write=args.write)
            if stale and args.check:
                print('Stale experiment views: ' + ', '.join(stale) +
                      '\nRun: python experiment.py catalog --write', file=sys.stderr)
                return 1
            print(json.dumps({'updated' if args.write else 'stale': stale}, ensure_ascii=False))
            return 0
        elif args.command == 'doctor':
            result = doctor(store, args.dataset)
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0 if result['ready'] else 1
        elif args.command == 'new':
            result = scaffold(store, args.id, args.dataset, attribution, args.baseline)
        elif args.command == 'compare':
            result = compare(store, args.runs, args.baseline)
            print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else comparison_table(result))
            return 0
        elif args.command == 'dataset':
            result = store.register_dataset(args.file, name=args.name, provenance=args.provenance,
                                            segments=read_json(args.splits)['segments']).model_dump()
        elif args.command == 'cache':
            result = store.restore_dataset(args.dataset, args.file).model_dump()
        elif args.command == 'hypothesis':
            result = store.add_hypothesis(read_json(args.file)).model_dump()
        elif args.command == 'candidate':
            result = store.add_candidate(read_json(args.file)).model_dump()
        elif args.command == 'batch':
            result = run_batch(store, configs=args.config, attribution=attribution,
                               workers=args.workers, timeout=args.timeout)
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0 if result['failed'] == 0 else 1
        elif args.command in ('run', 'final'):
            if args.command == 'run' and args.split is None:
                if args.parent:
                    raise ValueError('Walk-forward needs --config; --from requires an explicit legacy --split')
                protocol = {method.replace('_', '-'): name for name, method in PROTOCOL_METHODS.items()}[args.training_method or 'expanding']
                spec = EvaluationSpec(protocol=protocol, fit=args.fit, folds=args.folds,
                            initial_train_fraction=args.initial_train_fraction,
                            training_window_us=args.training_window_us, embargo_us=args.embargo_us,
                            model_available_us=args.model_available_us, observe_execution=args.observe_execution, observe_forecast=args.observe_forecast)
                if args.plan_only:
                    candidate = read_json(args.config)
                    dataset = store.dataset(candidate['dataset'])
                    print(json.dumps({'protocol': spec.protocol, 'scope': 'train-only',
                          'dataset': dataset.id, 'spec': spec.model_dump(),
                          'folds': [f.to_dict() for f in make_plan(dataset, spec)]}, indent=2))
                    return 0
                run_id = run_evaluation(store, config=args.config, attribution=attribution,
                                       spec=spec, timeout=args.timeout)
                result = {'run': run_id, 'outcome': read_json(store.run_dir(run_id) / 'outcome.json')}
                print(json.dumps(result, ensure_ascii=False, indent=2))
                return 0 if result['outcome']['status'] == 'completed' else 1
            if args.command == 'run':
                if (args.training_method is not None or args.training_window_us is not None
                        or args.embargo_us or args.plan_only or args.observe_execution or args.observe_forecast):
                    raise ValueError('Training-method options cannot be combined with legacy --split')
                print('protocol: legacy-single-window-v1 (explicit --split); not comparable to walk-forward',
                      file=sys.stderr)
            run_id = run_candidate(store, attribution=attribution, config=getattr(args, 'config', None), parent=args.parent,
                                   split='test' if args.command == 'final' else args.split,
                                   final=args.command == 'final', retry=getattr(args, 'retry', None),
                                   timeout=args.timeout)
            result = {'run': run_id, 'outcome': read_json(store.run_dir(run_id) / 'outcome.json')}
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0 if result['outcome']['status'] == 'completed' else 1
        elif args.command == 'note':
            result = store.add_note(args.run, text=args.text, conclusion=args.conclusion, attribution=attribution)
        elif args.command == 'list':
            result = store.list_runs()
        else:
            result = store.history(args.hypothesis)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (ValueError, OSError, KeyError) as error:
        print(f'{type(error).__name__}: {error}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    if len(sys.argv) == 5 and sys.argv[1] == '_evaluation_worker':
        from experiment_tools.evaluation import worker as evaluation_worker
        evaluation_worker(*sys.argv[2:])
    elif len(sys.argv) == 5 and sys.argv[1] == '_worker':
        worker(*sys.argv[2:])
    else:
        raise SystemExit(main())
