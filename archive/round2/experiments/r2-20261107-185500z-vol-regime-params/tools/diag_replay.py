"""Instrumented replay: sample strategy state every 100 ms and record fills; trading behavior unchanged.

usage: diag_replay.py <strategy.py> <data.csv> <out.npz> [PARAM=VALUE ...]
"""
import json
import sys
import time

import numpy as np

from simulator.main import (MAX_POSITION, MAX_POTENTIAL_POSITION, ORDER_ACCEPT_DELAY_MS,
                            POSITION_BREACH_PENALTY_PER_SECOND, load_strategy_from_file)
from simulator.simulator import ExchangeSimulator, SimulationConfig

strat_path, data_path, out_path = sys.argv[1:4]
overrides = {}
for kv in sys.argv[4:]:
    k, v = kv.split('=', 1)
    overrides[k] = eval(v)  # local research driver only

s = load_strategy_from_file(strat_path)
for k, v in overrides.items():
    assert hasattr(type(s), k), k
    setattr(s, k, v)
s.diag = []
samples = []
last = [-10**18]
orig = s.on_order_book_change


def wrapped(snapshot, trades):
    orig(snapshot, trades)
    now = snapshot.timestamp_us
    if now - last[0] >= 100_000:
        last[0] = now
        b1 = a1 = 0
        bq = aq = 0
        for o in snapshot.bids:
            if o.owner == 'market':
                if b1 == 0:
                    b1 = o.price
                if o.price == b1:
                    bq += o.quantity
        for o in snapshot.asks:
            if o.owner == 'market':
                if a1 == 0:
                    a1 = o.price
                if o.price == a1:
                    aq += o.quantity
        samples.append((now, b1, a1, bq, aq, s.inv, getattr(s, 'pred', 0.0), getattr(s, 'cal_r', 1.0)))


s.on_order_book_change = wrapped
cfg = SimulationConfig(public_depth=20, max_position=MAX_POSITION, max_potential_position=MAX_POTENTIAL_POSITION,
                       position_breach_penalty_per_second=POSITION_BREACH_PENALTY_PER_SECOND,
                       order_accept_delay_ms=ORDER_ACCEPT_DELAY_MS)
sim = ExchangeSimulator(strategy=s, config=cfg)
t0 = time.time()
from pathlib import Path
res = sim.run(Path(data_path))
pts = sim.pnl_curve(res.pnl)
np.savez_compressed(out_path, samples=np.array(samples, dtype=float),
                    fills=np.array(s.diag, dtype=float).reshape(-1, 10),
                    pnl=np.array(pts, dtype=float))
r = res.model_dump(mode='json')
r['runtime_s'] = round(time.time() - t0, 1)
r['overrides'] = {k: repr(v) for k, v in overrides.items()}
r['stats'] = s.stats() if hasattr(s, 'stats') else None
print(json.dumps(r))
