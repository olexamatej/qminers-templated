"""Fit exactly the eleven contracted models; never run an economic backtest."""
import os

for variable in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[variable] = '1'

import argparse
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import subprocess
import time

import numpy as np
from training import (BASELINE_SHA, CACHE_SHA, FIT_SPECS, baseline_constants,
                      feature_ast, finish_models, fit_variant, prepare_data, sha256)

HERE = Path(__file__).resolve().parent
DEFAULT_RECORDER = Path('/home/dev/projects/personal/qminers-templated/experiments/r2-20261107-222100z-insert-information/strategy.py')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--baseline', type=Path, default=HERE / 'baseline.py')
    parser.add_argument('--recorder-source', type=Path, default=DEFAULT_RECORDER)
    parser.add_argument('--workers', type=int, default=5)
    args = parser.parse_args()
    if not 1 <= args.workers <= 5:
        parser.error('--workers must be between 1 and 5')
    if (args.out / 'models.json').exists() or (args.out / 'fit-evidence.json').exists():
        parser.error('Use a new output directory; prior fit evidence is immutable')
    cache_hash = sha256(args.cache.read_bytes())
    baseline_bytes = args.baseline.read_bytes()
    if cache_hash != CACHE_SHA or sha256(baseline_bytes) != BASELINE_SHA:
        raise ValueError('Frozen cache/baseline SHA mismatch')
    recorder_bytes = args.recorder_source.read_bytes()
    if feature_ast(baseline_bytes) != feature_ast(recorder_bytes):
        raise ValueError('Recorder _features differs from frozen baseline')
    args.out.mkdir(parents=True, exist_ok=True)
    snapshots = args.out / 'source'
    snapshots.mkdir()
    source_hashes = {}
    for name, contents in [('training.py', (HERE / 'training.py').read_bytes()),
                           ('fit_models.py', Path(__file__).read_bytes()),
                           ('CONTRACT.md', (HERE / 'CONTRACT.md').read_bytes()),
                           ('baseline.py', baseline_bytes), ('recorder.py', recorder_bytes)]:
        (snapshots / name).write_bytes(contents)
        source_hashes[name] = sha256(contents)
    request = dict(started_at=datetime.now(timezone.utc).isoformat(),
                   source_sha256=source_hashes, cache_sha256=cache_hash,
                   dataset_sha256='88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4',
                   git_head=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=HERE, text=True).strip(),
                   member=subprocess.check_output(['git', 'config', 'user.name'], cwd=HERE, text=True).strip(),
                   model='gpt-6-astra', reasoning_effort='high', workers=args.workers,
                   command=['fit_models.py', '--cache', str(args.cache), '--out', str(args.out), '--workers', str(args.workers)])
    (args.out / 'fit-request.json').write_text(json.dumps(request, indent=2) + '\n')
    started = time.monotonic()
    with np.load(args.cache, allow_pickle=False) as cache:
        data = prepare_data(cache['rec'], cache['mids'], baseline_constants(baseline_bytes))
    tasks = [(name, k, dims, data) for name, k, dims in FIT_SPECS]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        fits = list(pool.map(fit_variant, tasks))
    models, diagnostics = finish_models(fits, data)
    model_bytes = (json.dumps(models, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
    (args.out / 'models.json').write_bytes(model_bytes)
    array_keys = ('center', 'scale', 'means', 'vars', 'transition', 'prior', 'occupancy', 'calibration_a', 'calibration_b')
    for name, model in models.items():
        diagnostics[name]['model_array_sha256'] = sha256(json.dumps({k: model[k] for k in array_keys}, sort_keys=True, separators=(',', ':')).encode())
    evidence = dict(**request, elapsed_seconds=time.monotonic() - started,
                    models_sha256=sha256(model_bytes), prefix_rows=len(data['z']),
                    emission_fit_rows=int(data['fit_mask'].sum()), calibration_rows=len(data['labels']),
                    first_fit_us=float(data['times'][data['fit_mask']][0]),
                    last_fit_us=float(data['times'][data['fit_mask']][-1]),
                    last_label_end_us=float(data['label_ends'].max()),
                    last_mid_change_us=data['last_mid_change_us'], feature_ast_equal=True,
                    variants=diagnostics, economic_evaluation='not run',
                    choices=['Normalization fit on the 60s..1350s emission training rows.',
                             'Seed611 kmeans++ initialization then 20 deterministic Lloyd iterations; no restarts.',
                             'Training occupancy is final smoothed EM occupancy; calibration weights are forward only.',
                             'IID cold start uses uniform prior, occupancy prior on subsequent updates.',
                             'Calibration starts at 60s, filtered from first cached cold-book observation.',
                             'Regularization applies to weighted mean loss; optimize then clip coefficients.'])
    (args.out / 'fit-evidence.json').write_text(json.dumps(evidence, indent=2, allow_nan=False) + '\n')
    print(json.dumps({k: evidence[k] for k in ('models_sha256', 'prefix_rows', 'emission_fit_rows', 'calibration_rows', 'elapsed_seconds')}), flush=True)


if __name__ == '__main__':
    main()
