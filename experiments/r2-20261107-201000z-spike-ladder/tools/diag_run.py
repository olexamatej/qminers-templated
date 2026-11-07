"""Run one window of the ladder strategy with per-fill diagnostics and report ladder round-trip economics.

usage: diag_run.py <strategy.py> <params.json> <start_us> <end_us> [data.csv]
Prints result, stats and, for ladder fills (kind 11 entry / 13 exit), FIFO-paired round trips:
count, total PnL, passive-exit vs timeout/IOC exits, per-trade tick PnL and time-to-exit buckets.
"""
import json
import sys
from collections import deque
from pathlib import Path

import numpy as np
import random

from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig

random.seed(0)
np.random.seed(0)
strategy = load_strategy_from_file(sys.argv[1])
for k, v in json.loads(sys.argv[2]).items():
    setattr(strategy, k, v)
strategy.diag = []
config = SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100,
                          max_potential_position=1000, position_breach_penalty_per_second=10000.)
engine = ExchangeSimulator(strategy, config)
data = sys.argv[5] if len(sys.argv) > 5 else '/Users/Matyas.Krejza/Documents/hackathons/qminers-templated/data/round2.csv'
result = engine.run(Path(data), start_us=int(sys.argv[3]), end_us=int(sys.argv[4]))
print(json.dumps(result.model_dump(mode='json')))
print(json.dumps(strategy.stats()))

# FIFO pairing of ladder entries (kind 11) with exits (kind 13) per entry side
queues = {1: deque(), -1: deque()}
trips = []
for ts, sign, px, q, ahead, pred, inv, kind, b1, a1 in strategy.diag:
    if kind == 11:
        queues[sign].append([ts, px, q])
    elif kind == 13:
        # exit order sign is -entry_sign; map back
        esign = -sign
        remaining = q
        tq = queues[esign]
        while remaining > 0 and tq:
            ets, epx, eq = tq[0]
            m = min(remaining, eq)
            trips.append((ts - ets, (px - epx) * esign * m, m, px - epx, (ts - ets) / 1e6))
            eq -= m
            remaining -= m
            if eq == 0:
                tq.popleft()
            else:
                tq[0][2] = eq
open_pos = sum(q for _, _, q in queues[1]) + sum(q for _, _, q in queues[-1])
trips.sort()
if trips:
    dt_s = [t[4] for t in trips]
    pnl = [t[1] for t in trips]
    fast = [p for d, p, q, t, s in trips if s < 2.0]
    slow = [p for d, p, q, t, s in trips if s >= 2.0]
    print(json.dumps({'trips': len(trips), 'trip_pnl': sum(pnl), 'open_lots_left': open_pos,
                      'exit_lt2s_trips': len(fast), 'exit_lt2s_pnl': sum(fast),
                      'exit_ge2s_trips': len(slow), 'exit_ge2s_pnl': sum(slow),
                      'q_dt_s': [round(np.quantile(dt_s, x), 2) for x in (0.1, 0.5, 0.9)],
                      'ticks_per_lot_q': [round(np.quantile([t[3] for t in trips], x), 2) for x in (0.1, 0.5, 0.9)]}))
