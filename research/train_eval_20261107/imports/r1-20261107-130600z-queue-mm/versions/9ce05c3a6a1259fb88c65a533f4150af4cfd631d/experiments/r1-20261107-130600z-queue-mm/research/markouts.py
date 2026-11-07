"""Quantity-weighted fill markouts by fill kind for a strategy on a window.

    QMINERS_PYTHON=1 PYTHONPATH=experiments/r1-20261107-130600z-queue-mm/research:. .venv/bin/python -m markouts --strategy experiments/r1-20261107-130600z-queue-mm/research/qmm.py --params '{...}'

kind = sign * (order price - market touch at placement): +1 improve, 0 join, -1 behind.
markout(h) = sign * (mid(t+h) - fill price) in ticks per unit; mid is the in-replay
market-only midpoint. Positive = the fill was worth that much at horizon h.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

import harness
from diag import FEATURES, HORIZONS_US, make_diag


def run(strategy_path: str, params: dict, window: str = 'train'):
    from simulator import main as cli
    from simulator.simulator import ExchangeSimulator, SimulationConfig

    base = cli.load_strategy_from_file(strategy_path)
    strategy = make_diag(type(base))()
    for k, v in params.items():
        setattr(strategy, k, v)
    csv_path, start_s, _ = harness.WINDOWS[window]
    strategy.TRADE_START_US = int(start_s * 1e6)
    config = SimulationConfig(public_depth=20, max_position=cli.MAX_POSITION,
                              max_potential_position=cli.MAX_POTENTIAL_POSITION,
                              position_breach_penalty_per_second=cli.POSITION_BREACH_PENALTY_PER_SECOND,
                              order_accept_delay_ms=cli.ORDER_ACCEPT_DELAY_MS)
    result = ExchangeSimulator(strategy=strategy, config=config).run(Path(csv_path))
    return result, strategy.fill_log


def summarize(fill_log):
    nf = len(FEATURES)
    rows = [r for r in fill_log if all(x is not None for x in r[6 + nf:]) and r[6] is not None]
    arr = np.array([[r[0], r[1], r[2], r[3], r[4], r[5], *r[6 + nf:], *r[6:6 + nf]] for r in rows],
                   dtype=float)
    out = {'n_fills': len(fill_log), 'n_with_features': len(rows)}
    for kind in sorted(set(arr[:, 4])):
        m = arr[:, 4] == kind
        q = arr[m, 3]
        sign = arr[m, 1]
        res = {'qty': int(q.sum()),
               'at_fill': float(np.sum(sign * (arr[m, 5] - arr[m, 2]) * q) / q.sum())}
        for j, h in enumerate(HORIZONS_US):
            res[f'{h / 1e6:g}s'] = float(np.sum(sign * (arr[m, 6 + j] - arr[m, 2]) * q) / q.sum())
        out[int(kind)] = {k: round(v, 4) if isinstance(v, float) else v for k, v in res.items()}
    return out, arr


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--strategy', required=True)
    p.add_argument('--params', default='{}')
    p.add_argument('--window', default='train')
    p.add_argument('--save')
    a = p.parse_args()
    result, log = run(a.strategy, json.loads(a.params), a.window)
    summary, arr = summarize(log)
    print('pnl', result.pnl, 'volume', result.traded_volume)
    for k, v in summary.items():
        print(k, v)
    print('columns: t,sign,price,qty,kind,mid,' + ','.join(f'm{h}' for h in HORIZONS_US) + ',' + ','.join(FEATURES))
    if a.save:
        np.savez_compressed(a.save, arr=arr, features=np.array(FEATURES),
                            horizons=np.array(HORIZONS_US))


if __name__ == '__main__':
    main()
