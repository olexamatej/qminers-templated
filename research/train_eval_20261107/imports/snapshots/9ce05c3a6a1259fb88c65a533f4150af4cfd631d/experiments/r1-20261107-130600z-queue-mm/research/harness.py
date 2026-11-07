"""Windowed, parallel backtests through the official Qminers simulator.

Run from the repository root, e.g.

    QMINERS_PYTHON=1 PYTHONPATH=experiments/r1-20261107-130600z-queue-mm/research:. .venv/bin/python -m harness --strategy experiments/r1-20261107-130600z-queue-mm/strategy.py --window r1val

Every run uses the CLI's competition settings (5 ms latency, +-100 penalty band,
+-1000 rejection limit, 10,000/s breach penalty, 20-tick depth). A window is a
prefix CSV ending at the window end plus a ``TRADE_START_US`` gate set on the
strategy instance: the strategy sees the whole prefix (so the book and its own
features are reconstructed causally) but may only send orders from the window
start. Terminal markout is the engine's own liquidation value at the prefix end.

Parameter overrides are set as instance attributes, so a strategy file stays a
standalone submission whose class constants are its defaults.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault('QMINERS_PYTHON', '1')
ROOT = Path(__file__).resolve().parents[3]          # repository root (simulator package)
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Prefix CSVs (see the experiment README): QMM_DATA or data/qmm-windows/
DATA = Path(os.environ.get('QMM_DATA', ROOT / 'data' / 'qmm-windows'))
# Chronological split of sample_v2.csv (0 .. 5749.9 s), fixed before any tuning.
WINDOWS = {
    'train': (DATA / 'v2_train.csv', 0.0, 3450.0),
    'val': (DATA / 'v2_upto4600.csv', 3450.0, 4600.0),
    'test': (DATA / 'sample_v2.csv', 4600.0, 5749.9),
    # Real Round 1 public tape: independent check of strategies frozen on sample_v2.
    'round1': (DATA / 'round1.csv', 0.0, 12000.0),
    # Chronological split of round1 adopted after the frozen check above.
    'r1train': (DATA / 'r1_train.csv', 0.0, 7200.0),
    'r1val': (DATA / 'r1_upto9600.csv', 7200.0, 9600.0),
    'r1test': (DATA / 'round1.csv', 9600.0, 12000.0),
}
BLOCK_S = 287.5  # 12 blocks in train, 4 in each holdout


def sha256(path: Path) -> str:
    with open(path, 'rb') as fh:
        return hashlib.file_digest(fh, 'sha256').hexdigest()


def run_one(job: dict) -> dict:
    """Run one strategy/params/window job; returns metrics (never raises)."""
    from simulator import main as cli
    from simulator.simulator import ExchangeSimulator, SimulationConfig

    started = time.time()
    window = job['window']
    csv_path, start_s, end_s = WINDOWS[window] if isinstance(window, str) else window
    latency_ms = job.get('latency_ms', cli.ORDER_ACCEPT_DELAY_MS)
    try:
        strategy = cli.load_strategy_from_file(job['strategy'])
        for key, value in job.get('params', {}).items():
            if not hasattr(strategy, key):
                raise AttributeError(f'unknown parameter {key}')
            setattr(strategy, key, value)
        strategy.TRADE_START_US = int(start_s * 1_000_000)
        config = SimulationConfig(
            public_depth=20,
            max_position=cli.MAX_POSITION,
            max_potential_position=cli.MAX_POTENTIAL_POSITION,
            position_breach_penalty_per_second=cli.POSITION_BREACH_PENALTY_PER_SECOND,
            order_accept_delay_ms=latency_ms,
        )
        sim = ExchangeSimulator(strategy=strategy, config=config)
        result = sim.run(Path(csv_path))
        curve = sim.pnl_curve(result.pnl)
    except Exception as exc:  # report, do not hide, failed trials
        return {**job, 'error': repr(exc), 'seconds': time.time() - started}

    # PnL at block boundaries from the engine's 1 s mark-to-market curve.
    times = [ts / 1e6 for ts, _ in curve]
    values = [v for _, v in curve]
    bounds = [start_s]
    while bounds[-1] + BLOCK_S < end_s - 1e-9:
        bounds.append(bounds[-1] + BLOCK_S)
    bounds.append(end_s)

    def pnl_at(x: float) -> float:
        if x >= end_s - 1e-9:
            return result.pnl
        lo, hi = 0, len(times) - 1
        if times[0] > x:
            return 0.0
        while lo < hi:  # last sample <= x
            mid = (lo + hi + 1) // 2
            if times[mid] <= x:
                lo = mid
            else:
                hi = mid - 1
        return values[lo]

    marks = [pnl_at(b) for b in bounds]
    blocks = [b - a for a, b in itertools.pairwise(marks)]
    peak, mdd = float('-inf'), 0.0
    for t_s, v in zip(times, values):
        if t_s < start_s:
            continue
        peak = max(peak, v)
        mdd = max(mdd, peak - v)
    extra = {}
    if hasattr(strategy, 'stats'):
        extra['strategy_stats'] = strategy.stats()
    return {
        **job,
        'pnl': result.pnl,
        'blocks': blocks,
        'min_block': min(blocks),
        'max_drawdown_1s': mdd,
        'penalty': result.breach_penalty,
        'volume': result.traded_volume,
        'fills': result.fills,
        'inventory_end': result.inventory,
        'abs_inv_q50': result.abs_inventory_q50,
        'abs_inv_q95': result.abs_inventory_q95,
        'seconds': time.time() - started,
        **extra,
    }


def run_many(jobs: list[dict], workers: int = 12) -> list[dict]:
    with ProcessPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(run_one, jobs))


def grid(base: dict, **axes) -> list[dict]:
    keys = list(axes)
    return [{**base, **dict(zip(keys, combo))} for combo in itertools.product(*(axes[k] for k in keys))]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--strategy', required=True)
    parser.add_argument('--window', default='train', choices=sorted(WINDOWS))
    parser.add_argument('--params', default='{}', help='JSON object of overrides')
    parser.add_argument('--latency-ms', type=int, default=5)
    args = parser.parse_args()
    out = run_one({'strategy': args.strategy, 'window': args.window,
                   'params': json.loads(args.params), 'latency_ms': args.latency_ms})
    print(json.dumps(out, indent=2, default=str))


if __name__ == '__main__':
    main()
