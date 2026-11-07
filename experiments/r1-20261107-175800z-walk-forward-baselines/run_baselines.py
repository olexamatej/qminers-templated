"""Recapture the active key policies and measure one comparable WF cohort.

Run from repository root with .venv/bin/python <this file>. Every invocation
creates new immutable candidate/run IDs and one derived cohort receipt.
"""
from concurrent.futures import ThreadPoolExecutor, as_completed
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiment_tools.evaluation import run_evaluation
from experiment_tools.attribution import resolve_attribution
from experiment_tools.store import Store, digest, json_bytes, new_id, publish, read_json
from experiment_tools.workflow import compare

ID = 'r1-20261107-175800z-walk-forward-baselines'
DATA = '362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--member')
    parser.add_argument('--model')
    parser.add_argument('--effort')
    args = parser.parse_args()
    store = Store(ROOT)
    attribution = resolve_attribution(ROOT, member=args.member, model=args.model, reasoning_effort=args.effort)
    hypothesis = {'id': ID, 'revision': 1, 'claim': 'Create comparable train-only walk-forward references.',
                  'rationale': 'Historical full/split/CV results use different protocols.',
                  'success_criterion': 'All five policies complete all five folds with matching evaluation contexts.'}
    if not (store.base / 'hypotheses' / ID / 'r1.json').exists():
        store.add_hypothesis(hypothesis)
    batch = new_id()
    configurations = {}
    for model in read_json(ROOT/'strategies/active.json')['models']:
        if digest(ROOT/model['strategy']) != model['sha256']:
            raise ValueError(f'Active model source changed: {model["id"]}')
        identifier = f'{ID}-{model["id"]}-{batch[-12:]}'
        store.add_candidate({'candidate': identifier, 'hypothesis_revision': f'{ID}-r1',
                             'dataset': DATA, 'strategy': model['strategy'],
                             'artifacts': [str(Path(__file__).relative_to(ROOT)), 'strategies/active.json']})
        configurations[model['id']] = store.base/'configs'/f'{identifier}.json'
    runs = {}
    with ThreadPoolExecutor(max_workers=2) as pool:
        pending = {pool.submit(run_evaluation,store,config=config,attribution=attribution):name
                   for name,config in configurations.items()}
        for future in as_completed(pending):
            name = pending[future]
            runs[name] = future.result()
            outcome = read_json(store.run_dir(runs[name])/'outcome.json')
            print(f'{name}: {runs[name]} {outcome["status"]} {outcome.get("metrics",{})}',flush=True)
    receipt = {'cohort': batch, 'runs': runs}
    if all(read_json(store.run_dir(r)/'outcome.json')['status']=='completed' for r in runs.values()):
        receipt['comparison'] = compare(store,list(runs.values()),runs['hb5'])
    publish(Path(__file__).parent/'cohorts'/f'{batch}.json',json_bytes(receipt))
    print(f'Cohort receipt: {batch}',flush=True)
    return 0 if 'comparison' in receipt else 1


if __name__ == '__main__':
    raise SystemExit(main())
