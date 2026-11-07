"""Development harness: parallel native-engine backtests on Round 1 train windows.

Run from the repository root:

    .venv/bin/python experiments/r1-20261107-135000z-hybrid-mm/research/harness.py \
        --strategy strategies/inventory_market_maker.py --window train

Uses the CLI's competition settings (5 ms, depth 20, +-100 band, 1000 hard
limit, 10 000/s penalty). A window replays the tape prefix without callbacks to
rebuild the book, then cold-starts the strategy (engine ``start_us``); the tape
is cut at ``end_us`` so nothing after the window is read. Train only: the
harness refuses windows past 7200 s.

Parameter overrides are set as instance attributes, so the strategy file keeps
its class constants as submission defaults. Results are development evidence
only; formal runs go through ``experiment.py``.
"""
from __future__ import annotations

import argparse
import itertools
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

DATA = ROOT / 'data' / 'snapshots' / '362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.csv'
TRAIN_END_US = 7_200_000_000
WINDOWS = {
    'train': (0, TRAIN_END_US),
    'a': (0, 2_400_000_000),            # first 40 min
    'b': (2_400_000_000, 4_800_000_000),
    'c': (4_800_000_000, TRAIN_END_US),  # last 40 min of train (dev holdout)
    'ab': (0, 4_800_000_000),
    'smoke': (0, 300_000_000),
}
# Full public tape (opened 2026-11-07 14:28 UTC on user request; test no longer unseen).
# 5 chronological folds of 40 min for cross-validation; only used with FULL_OK.
FULL_END_US = 12_000_000_000
for _k in range(5):
    WINDOWS[f'f{_k}'] = (_k * 2_400_000_000, (_k + 1) * 2_400_000_000)
WINDOWS['full'] = (0, FULL_END_US)
FULL_OK = True
BLOCK_US = 1_200_000_000  # 20 min


def run_job(job: dict) -> dict:
    from simulator import main as cli
    from simulator.simulator import ExchangeSimulator, SimulationConfig

    started = time.time()
    start_us, end_us = WINDOWS[job['window']] if isinstance(job['window'], str) else job['window']
    assert end_us <= TRAIN_END_US or FULL_OK, 'train only'
    out = {'strategy': job['strategy'], 'params': job.get('params', {}), 'window': job['window'],
           'tag': job.get('tag', '')}
    try:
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
        t0 = curve[0][0]
        prev = 0.0
        edge = t0 + BLOCK_US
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
        if log_dir:
            with open(log_dir / 'pnl.csv', 'w') as fh:
                fh.write('ts_us,pnl\n')
                for ts, pnl in curve:
                    fh.write(f'{ts},{pnl}\n')
    except Exception as exc:  # report, never raise from a worker
        import traceback
        out['error'] = f'{type(exc).__name__}: {exc}\n{traceback.format_exc()[-2000:]}'
    out['runtime_s'] = round(time.time() - started, 1)
    return out


def run_many(jobs: list[dict], workers: int = 16) -> list[dict]:
    with ProcessPoolExecutor(max_workers=min(workers, len(jobs))) as pool:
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
    ap.add_argument('--window', default='train')
    ap.add_argument('--grid', default='{}', help='JSON dict param -> list of values (cartesian)')
    ap.add_argument('--params', default='{}', help='JSON dict of fixed params')
    ap.add_argument('--workers', type=int, default=16)
    ap.add_argument('--out', default=None, help='append JSON lines here')
    ap.add_argument('--tag', default='')
    ap.add_argument('--log-dir', default=None)
    args = ap.parse_args()
    grid = json.loads(args.grid)
    fixed = json.loads(args.params)
    keys = list(grid)
    jobs = []
    windows = args.window.split(',')
    for combo in itertools.product(*(grid[k] for k in keys)) if keys else [()]:
        params = dict(fixed)
        params.update(dict(zip(keys, combo)))
        for w in windows:
            jobs.append({'strategy': args.strategy, 'params': params, 'window': w,
                         'tag': f'{args.tag}{w}', 'log_dir': args.log_dir})
    results = run_many(jobs, args.workers)
    for r in results:
        print(fmt(r), flush=True)
    if args.out:
        with open(args.out, 'a') as fh:
            for r in results:
                fh.write(json.dumps(r) + '\n')


if __name__ == '__main__':
    main()
