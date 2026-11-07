"""Evaluate the existing 25 frozen train candidates on validation, never reserved test."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import argparse
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
HERE = Path('research/train_eval_20261107')
DATASET = '362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940'
TRAIN = (8661, 7200000000)
EVAL = (7200000000, 9600000000)


def parent_record(store, run, candidate):
    from experiment_tools.store import digest
    request = store.request(run)
    if request['final'] or request['segment']['name'] != 'train':
        raise ValueError('Evaluation parent must be train, never final/test')
    if request['dataset']['id'] != DATASET:
        raise ValueError('Unexpected dataset')
    if (request['segment']['start_us'], request['segment']['end_us']) != TRAIN:
        raise ValueError('Unexpected train interval')
    if request['candidate']['candidate'] != candidate:
        raise ValueError('Candidate does not match train parent')
    store.completed(run)
    source = store.run_dir(run) / 'source'
    missing = []
    for name, expected in request['candidate']['source_sha256'].items():
        path = source / name
        if not path.is_file() or digest(path) != expected:
            missing.append(name)
    if missing:
        raise ValueError(f'Missing or changed frozen parent inputs {run}: {missing}')
    return {'candidate': candidate, 'train_run': run,
            'train_request_sha256': digest(store.run_dir(run) / 'request.json'),
            'train_outcome_sha256': digest(store.run_dir(run) / 'outcome.json'),
            'source_sha256': request['candidate']['source_sha256'],
            'params': request['candidate']['params'], 'seed': request['candidate']['seed'],
            'environment': request['environment'], 'account_mode': request['account_mode']}


def evaluate(root, workers=8):
    from experiment_tools.runner import environment, run_candidate
    from experiment_tools.store import Store, digest, json_bytes, new_id, publish, read_json, utc_now
    from experiment_tools.workflow import compare
    store = Store(root)
    directory = root / HERE
    result_path = directory / 'existing-cohort-eval.json'
    if result_path.exists():
        raise FileExistsError('Existing evaluation result will not be overwritten')
    original = read_json(root / 'research/experiment_alignment_20261107/plan.json')
    train_results = read_json(root / 'research/experiment_alignment_20261107/results.json')
    if len(original['candidates']) != 25 or len(train_results['results']) != 25:
        raise ValueError('This cohort must contain all 25 frozen candidates')
    by_candidate = {r['candidate']: r for r in train_results['results']}
    current_environment = environment()
    mappings = []
    for candidate in original['candidates']:
        result = by_candidate[candidate['candidate']]
        if result['status'] != 'completed':
            raise ValueError(f'Incomplete train parent: {candidate["candidate"]}')
        mapping = parent_record(store, result['run'], candidate['candidate'])
        if mapping['environment'] != current_environment:
            raise ValueError('Current environment differs from frozen train parent')
        mapping.update(aliases=candidate['aliases'], effective_params=candidate['effective_params'],
                       resolved_strategy_settings=candidate['resolved_strategy_settings'])
        mappings.append(mapping)
    dataset = store.dataset(DATASET)
    segment = next(s for s in dataset.segments if s.name == 'validation')
    if (segment.start_us, segment.end_us) != EVAL:
        raise ValueError('Unexpected evaluation interval')
    identifier = new_id()
    progress = directory / 'progress' / identifier
    progress.mkdir(parents=True, exist_ok=False)
    plan = {'id': identifier, 'created_utc': utc_now(), 'dataset': DATASET,
            'split': 'validation', 'interval_us': list(EVAL), 'workers': workers,
            'scope': 'First cohort: all 25 existing frozen train configurations; not all methods in repository.',
            'user_authorization': 'Coordinator relayed explicit user request: ALL experiments train then eval. Eval uses existing validation [7200,9600)s. This authorizes all25 and supersedes prior12configuration validation budget. Reserved test remains closed.',
            'environment': current_environment, 'baseline_candidate': original['baseline'],
            'source_sha256': {str(HERE / 'evaluate.py'): digest(root / HERE / 'evaluate.py')},
            'parents': mappings,
            'accounting': 'Flat cold strategy/account start; replay market prefix; EOF pending-action drain; terminal sweep. Same frozen worker as train.',
            'interpretation': 'Already tuned/observed train followed by requested validation. All risk/size interventions disclosed. No unseen test, causal significance, or promotion implied.'}
    plan_path = directory / f'existing-cohort-plan-{identifier}.json'
    publish(plan_path, json_bytes(plan))
    print(json.dumps({'plan': str(plan_path), 'candidates': len(mappings), 'split': 'validation'}), flush=True)

    def execute(mapping):
        run = run_candidate(store, parent=mapping['train_run'], split='validation')
        request = store.request(run)
        if request['final'] or request['segment'].get('name') != 'validation':
            raise ValueError('Unexpected split produced by runner')
        outcome = read_json(store.run_dir(run) / 'outcome.json')
        row = {'candidate': mapping['candidate'], 'train_run': mapping['train_run'], 'run': run,
               'status': outcome['status'], 'params': mapping['params'],
               'effective_params': mapping['effective_params'],
               'resolved_strategy_settings': mapping['resolved_strategy_settings'],
               'aliases': mapping['aliases'], 'outcome': outcome,
               'request_sha256': digest(store.run_dir(run) / 'request.json'),
               'outcome_sha256': digest(store.run_dir(run) / 'outcome.json')}
        if outcome['status'] == 'completed':
            volume = outcome['metrics']['traded_volume']
            row['pnl_per_traded_lot'] = outcome['metrics']['pnl'] / volume if volume else None
        publish(progress / f'{mapping["candidate"]}.json', json_bytes(row))
        return row

    rows = []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(execute, mapping): mapping for mapping in mappings}
        for future in as_completed(futures):
            mapping = futures[future]
            try:
                row = future.result()
            except Exception as error:
                row = {'candidate': mapping['candidate'], 'train_run': mapping['train_run'],
                       'status': 'orchestration-failed',
                       'error': {'type': type(error).__name__, 'message': str(error)}}
                receipt = progress / f'{mapping["candidate"]}.json'
                if not receipt.exists():
                    publish(receipt, json_bytes(row))
            rows.append(row)
            print(json.dumps({k: row.get(k) for k in ('candidate', 'run', 'status')}), flush=True)
    rows.sort(key=lambda r: r['candidate'])
    comparison = None
    comparison_error = None
    baseline = next(r for r in rows if r['candidate'] == original['baseline'])
    if baseline['status'] == 'completed':
        try:
            comparison = compare(store, [r['run'] for r in rows if r['status'] == 'completed'], baseline['run'])
        except ValueError as error:
            comparison_error = str(error)
    else:
        comparison_error = 'No-trade evaluation baseline failed'
    final = {'finished_utc': utc_now(), 'plan': str(plan_path.relative_to(root)),
             'plan_sha256': digest(plan_path), 'dataset': DATASET, 'split': 'validation',
             'interval_us': list(EVAL), 'results': rows, 'comparison': comparison,
             'comparison_error': comparison_error,
             'all_completed': len(rows) == 25 and all(r['status'] == 'completed' for r in rows) and comparison_error is None,
             'runtime_note': 'Concurrent runtimes are not isolated speed measurements.',
             'scope': plan['scope'], 'interpretation': plan['interpretation']}
    publish(result_path, json_bytes(final))
    print(json.dumps({'result': str(result_path), 'completed': sum(r['status']=='completed' for r in rows),
                      'all_completed': final['all_completed'], 'comparison_error': comparison_error}), flush=True)
    return final


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--workers', type=int, default=8)
    args = parser.parse_args()
    if not 1 <= args.workers <= 8:
        parser.error('Use1to8workers')
    root = args.root.resolve()
    sys.path.insert(0, str(root))
    if not evaluate(root, args.workers)['all_completed']:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
