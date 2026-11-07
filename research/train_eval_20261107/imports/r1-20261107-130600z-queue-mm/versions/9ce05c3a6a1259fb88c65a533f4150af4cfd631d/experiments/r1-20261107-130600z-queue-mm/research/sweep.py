"""Run a parameter grid on one window and append every trial to a ledger.

    QMINERS_PYTHON=1 PYTHONPATH=experiments/r1-20261107-130600z-queue-mm/research:. .venv/bin/python -m sweep --name s01 \
        --strategy experiments/r1-20261107-130600z-queue-mm/research/qmm.py \
        --grid '{"EDGE": [0.25, 0.5], "QI_SCALE": [0, 1]}' --window r1train

Ledger: logs/r1-20261107-130600z-queue-mm/sweeps/<name>.jsonl (one JSON line per trial, including
failures) plus strategy sha256 and grid spec. Ranking uses the train window only.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from harness import ROOT, grid, run_many, sha256

LEDGER = ROOT / 'logs' / 'r1-20261107-130600z-queue-mm' / 'sweeps'


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    parser.add_argument('--strategy', required=True)
    parser.add_argument('--grid', required=True, help='JSON {param: [values]}')
    parser.add_argument('--base', default='{}', help='JSON fixed overrides')
    parser.add_argument('--window', default='train')
    parser.add_argument('--latency-ms', type=int, default=5)
    parser.add_argument('--workers', type=int, default=12)
    parser.add_argument('--top', type=int, default=15)
    args = parser.parse_args()

    axes = json.loads(args.grid)
    base = json.loads(args.base)
    params = grid(base, **axes)
    strategy = str(Path(args.strategy).resolve())
    digest = sha256(Path(strategy))
    jobs = [{'strategy': strategy, 'window': args.window, 'params': p, 'latency_ms': args.latency_ms}
            for p in params]
    LEDGER.mkdir(parents=True, exist_ok=True)
    out = LEDGER / f'{args.name}.jsonl'
    if out.exists():
        raise SystemExit(f'{out} exists; choose a fresh sweep name')
    t0 = time.time()
    results = run_many(jobs, workers=args.workers)
    with out.open('w') as fh:
        fh.write(json.dumps({'meta': {'strategy': strategy, 'strategy_sha256': digest, 'grid': axes,
                                      'base': base, 'window': args.window,
                                      'latency_ms': args.latency_ms, 'trials': len(jobs),
                                      'created': time.strftime('%Y-%m-%dT%H:%M:%S')}}) + '\n')
        for r in results:
            fh.write(json.dumps(r, default=str) + '\n')
    ok = [r for r in results if 'error' not in r]
    bad = [r for r in results if 'error' in r]
    ok.sort(key=lambda r: r['pnl'], reverse=True)
    keys = list(axes)
    print(f'{len(results)} trials in {time.time() - t0:.0f}s, {len(bad)} failed -> {out}')
    for r in bad[:5]:
        print('FAILED', r['params'], r['error'])
    print(' '.join(f'{k:>10}' for k in keys), '       pnl  min_block  penalty    volume  q95')
    for r in ok[:args.top]:
        print(' '.join(f'{str(r["params"][k]):>10}' for k in keys),
              f'{r["pnl"]:10.0f} {r["min_block"]:10.0f} {r["penalty"]:8.0f} {r["volume"]:9d} {r["abs_inv_q95"]:4d}')


if __name__ == '__main__':
    main()
