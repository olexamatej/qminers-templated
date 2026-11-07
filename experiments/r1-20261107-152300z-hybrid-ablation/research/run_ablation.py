"""Run the pre-registered HB1 forecast deletions on chronological train windows.

Example:
    .venv/bin/python experiments/r1-20261107-152300z-hybrid-ablation/research/run_ablation.py \
      --out experiments/r1-20261107-152300z-hybrid-ablation/research/ledger/dev-v1.jsonl

The output path must be new. Source identity, exact masks and attribution are
stored beside it. No score or signal threshold is tuned by this script.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from harness import DATA, ROOT, fmt, run_many
from simulator.main import load_strategy_from_file

EXPERIMENT = 'r1-20261107-152300z-hybrid-ablation'
DATASET = '362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940'
PARENT_SHA256 = '02e34839cabde43c5d5984b17df5c84852a47a79201d1c01a8bf8018313d951e'
STRATEGY = ROOT / 'experiments' / EXPERIMENT / 'strategy.py'
REMOVE = {
    'no_dynamics': {'dm1', 'dm10', 'dm60', 'dm100', 'dm300', 'tsl', 'lastdir', 'lastdir_tsl'},
    'no_micro': {'half', 'qi_f1s', 'sp2', 'lbq', 'laq', 'v1s'},
    'no_queue': {'qi', 'qi3', 'qi_sp2', 'qi2', 'qid', 'ni', 'lbq', 'laq'},
    'no_slow': {'f10s', 'dm10', 'dm60', 'f3s', 'tsl', 'dm300'},
}
RETAIN = {
    'core4': {'f100', 'f1s', 'ni', 'f300'},
    'lean8': {'qi', 'f100', 'f1s', 'dm1', 'qid', 'ni', 'f300', 'qi_f1s'},
}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', required=True)
    parser.add_argument('--workers', type=int, default=8)
    args = parser.parse_args()
    output = Path(args.out)
    if not output.is_absolute():
        output = ROOT / output
    output.parent.mkdir(parents=True, exist_ok=True)

    source = STRATEGY.read_bytes()
    source_sha = hashlib.sha256(source).hexdigest()
    assert source_sha == PARENT_SHA256, f'development source changed: {source_sha}'
    control = load_strategy_from_file(STRATEGY)
    names = tuple(control.FEATS)
    coefficients = tuple(control.COEF)
    assert len(names) == len(coefficients) == 25

    variants = {'HB1': set()}
    for tag, removed in REMOVE.items():
        assert removed < set(names), (tag, removed - set(names))
        variants[tag] = removed
    for tag, retained in RETAIN.items():
        assert retained < set(names), (tag, retained - set(names))
        variants[tag] = set(names) - retained

    jobs = []
    manifest_variants = {}
    for tag, removed in variants.items():
        coefficients_ablated = tuple(0.0 if name in removed else value
                                     for name, value in zip(names, coefficients))
        active = tuple(name for name, value in zip(names, coefficients_ablated) if value)
        manifest_variants[tag] = {
            'removed': sorted(removed),
            'active_nonzero_terms': list(active),
            'coefficients': list(coefficients_ablated),
        }
        for window in ('ab', 'c'):
            params = {} if tag == 'HB1' else {'COEF': list(coefficients_ablated)}
            jobs.append({'strategy': str(STRATEGY), 'params': params, 'window': window,
                         'tag': f'{tag}:{window}'})

    metadata = {
        'experiment': EXPERIMENT,
        'created_utc': datetime.now(timezone.utc).isoformat(),
        'member': 'Padias',
        'model': 'kimi',
        'reasoning_effort': 'max',
        'protocol': 'pre-registered coefficient-group deletion; no fitting or validation access',
        'engine': 'native simulator, competition settings through parent harness',
        'source': str(STRATEGY),
        'source_sha256': source_sha,
        'dataset_sha256': DATASET,
        'input_csv': str(DATA),
        'windows': {'ab': [0, 4_800_000_000], 'c': [4_800_000_000, 7_200_000_000]},
        'variants': manifest_variants,
    }
    metadata_path = output.with_suffix('.meta.json')
    with output.open('x') as results_file, metadata_path.open('x') as metadata_file:
        json.dump(metadata, metadata_file, indent=2, sort_keys=True)
        metadata_file.write('\n')
        for result in run_many(jobs, workers=args.workers):
            result['experiment'] = EXPERIMENT
            result['source_sha256'] = source_sha
            result['dataset_sha256'] = DATASET
            print(fmt(result), flush=True)
            results_file.write(json.dumps(result, sort_keys=True) + '\n')
            results_file.flush()


if __name__ == '__main__':
    main()
