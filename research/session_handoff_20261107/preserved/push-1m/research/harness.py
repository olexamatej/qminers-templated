"""Shared development harness for the push-1m campaign (parallel native backtests).

Derived from experiments/r1-20261107-135000z-hybrid-mm/research/harness.py.

Usage from any directory (strategy files may live anywhere):

    /home/dev/projects/personal/qm-mmpush/.venv/bin/python \
        /home/dev/projects/personal/qm-mmpush/experiments/r1-20261107-144000z-push-1m/research/harness.py \
        --strategy /path/to/strategy.py --window a,b,c --grid '{"FAIR_K":[0.3,0.45]}' --workers 3

or as a library: ``sys.path.insert(0, <this dir>); from harness import run_many, fmt``.

Windows (cold start, book rebuilt from tape prefix, tape cut at end):
  train windows: train [0,7200s), a [0,2400s), b [2400,4800s), c [4800,7200s), ab, bc, smoke [0,300s)
  20-min blocks: t1..t6
  holdout windows (refused unless env PUSH1M_ALLOW_HOLDOUT=1; only the campaign lead runs them on
  frozen candidates): val [7200,9600s), test [9600,12000s), full [0,12000s)

Settings = CLI competition settings (5 ms, depth 20, +-100 band, 1000 hard limit, 10 000/s penalty).
Parameter overrides are set as instance attributes; class constants stay as defaults.
"""
from __future__ import annotations

import argparse
import itertools
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

R1_DATA = ROOT / 'data' / 'snapshots' / '362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.csv'
# PUSH1M_DATA points the harness at a different (non-Round-1) tape for generalisation checks; window 'all' then allowed.
DATA = Path(os.environ['PUSH1M_DATA']) if os.environ.get('PUSH1M_DATA') else R1_DATA
S = 1_000_000
TRAIN_END_US = 7200 * S
WINDOWS = {
    'train': (0, TRAIN_END_US),
    'a': (0, 2400 * S),
    'b': (2400 * S, 4800 * S),
    'c': (4800 * S, TRAIN_END_US),
    'ab': (0, 4800 * S),
    'bc': (2400 * S, TRAIN_END_US),
    'smoke': (0, 300 * S),
}
for _i in range(6):
    WINDOWS[f't{_i + 1}'] = (_i * 1200 * S, (_i + 1) * 1200 * S)
HOLDOUT = {
    'val': (7200 * S, 9600 * S),
    'test': (9600 * S, 12000 * S),
    'full': (0, 12000 * S),
}
BLOCK_US = 1200 * S  # 20 min


def resolve_window(w):
    if not isinstance(w, str):
        return tuple(w)
    if w in WINDOWS:
        return WINDOWS[w]
    if w == 'all':
        if DATA == R1_DATA:
            raise PermissionError("window 'all' is only for non-Round-1 tapes (PUSH1M_DATA)")
        return (0, 10**14)
    if w in HOLDOUT:
        if os.environ.get('PUSH1M_ALLOW_HOLDOUT') != '1':
            raise PermissionError(f'window {w} is a holdout window; campaign lead only')
        return HOLDOUT[w]
    raise KeyError(w)


def run_job(job: dict) -> dict:
    from simulator import main as cli
    from simulator.simulator import ExchangeSimulator, SimulationConfig

    started = time.time()
    out = {'strategy': job['strategy'], 'params': job.get('params', {}), 'window': job['window'],
           'tag': job.get('tag', '')}
    try:
        start_us, end_us = resolve_window(job['window'])
        if end_us > TRAIN_END_US and DATA == R1_DATA and os.environ.get('PUSH1M_ALLOW_HOLDOUT') != '1':
            raise PermissionError('train only')
        strategy = cli.load_strategy_from_file(Path(job['strategy']))
        for key, value in job.get('params', {}).items():
            if not hasattr(strategy, key):
                raise AttributeError(f'unknown parameter {key}')
            setattr(strategy, key, value)
        if hasattr(strategy, 'reconfigure'):
            strategy.reconfigure()
        log_dir = job.get('log_dir')
        kwargs = {}
        if log_dir:
            log_dir = Path(log_dir)
            log_dir.mkdir(parents=True, exist_ok=True)
            kwargs = dict(event_log_path=log_dir / 'events.csv', trade_log_path=log_dir / 'trades.csv')
        config = SimulationConfig(
            public_depth=20,
            max_position=cli.MAX_POSITION,
            max_potential_position=cli.MAX_POTENTIAL_POSITION,
            position_breach_penalty_per_second=cli.POSITION_BREACH_PENALTY_PER_SECOND,
            order_accept_delay_ms=job.get('latency_ms', cli.ORDER_ACCEPT_DELAY_MS),
            **kwargs,
        )
        sim = ExchangeSimulator(strategy=strategy, config=config)
        out['engine'] = type(sim).__module__
        result = sim.run(DATA, start_us=start_us if start_us > 0 else None, end_us=end_us)
        curve = sim.pnl_curve(result.pnl)
        blocks = []
        prev = 0.0
        edge = curve[0][0] + BLOCK_US
        last = 0.0
        for ts, pnl in curve:
            while ts >= edge:
                blocks.append(round(last - prev))
                prev = last
                edge += BLOCK_US
            last = pnl
        blocks.append(round(curve[-1][1] - prev))
        out.update(result.model_dump(mode='json'))
        out['blocks'] = blocks
        out['min_pnl'] = min(p for _, p in curve)
        if hasattr(strategy, 'stats'):
            out['stats'] = strategy.stats()
        if job.get('curve_out'):
            with open(job['curve_out'], 'w') as fh:
                fh.write('ts_us,pnl\n')
                for ts, pnl in curve:
                    fh.write(f'{ts},{pnl}\n')
    except Exception as exc:  # report, never raise from a worker
        import traceback
        out['error'] = f'{type(exc).__name__}: {exc}\n{traceback.format_exc()[-2000:]}'
    out['runtime_s'] = round(time.time() - started, 1)
    return out


def run_many(jobs: list[dict], workers: int = 3) -> list[dict]:
    with ProcessPoolExecutor(max_workers=max(1, min(workers, len(jobs)))) as pool:
        return list(pool.map(run_job, jobs))


def fmt(r: dict) -> str:
    if 'error' in r:
        return f"{r.get('tag','')} {r['params']} ERROR {r['error'][:300]}"
    return (f"{r.get('tag',''):<14} pnl={r['pnl']:>10.0f} pen={r['breach_penalty']:>7.0f} "
            f"vol={r['traded_volume']:>8} fills={r['fills']:>6} inv={r['inventory']:>5} "
            f"q50={r['abs_inventory_q50']:>3} blocks={r['blocks']} t={r['runtime_s']}s {r['params']}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--strategy', required=True)
    ap.add_argument('--window', default='c')
    ap.add_argument('--grid', default='{}', help='JSON dict param -> list of values (cartesian)')
    ap.add_argument('--params', default='{}', help='JSON dict of fixed params')
    ap.add_argument('--workers', type=int, default=3)
    ap.add_argument('--out', default=None, help='append JSON lines here')
    ap.add_argument('--tag', default='')
    ap.add_argument('--latency-ms', type=float, default=None)
    args = ap.parse_args()
    grid = json.loads(args.grid)
    fixed = json.loads(args.params)
    keys = list(grid)
    jobs = []
    for combo in itertools.product(*(grid[k] for k in keys)) if keys else [()]:
        params = dict(fixed)
        params.update(dict(zip(keys, combo)))
        for w in args.window.split(','):
            job = {'strategy': str(Path(args.strategy).resolve()), 'params': params, 'window': w,
                   'tag': f'{args.tag}{w}'}
            if args.latency_ms is not None:
                job['latency_ms'] = args.latency_ms
            jobs.append(job)
    results = run_many(jobs, args.workers)
    for r in results:
        print(fmt(r), flush=True)
    if args.out:
        with open(args.out, 'a') as fh:
            for r in results:
                fh.write(json.dumps(r) + '\n')


if __name__ == '__main__':
    main()
