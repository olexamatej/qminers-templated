"""Diagnose the online CAL2 slope path inside the walk-forward folds.

Loads the experiment strategy, wraps on_order_book_change to sample (time, pred, slope_hat, effective sample
count, spread, inventory) every second, and replays the fold windows of a runner request. Retrospective only:
it changes nothing in the strategy, it just observes the state after each callback.

usage: diag_slope.py <runner request.json> <strategy.py> <data.csv> [param=value ...]
"""
import json
import sys
from pathlib import Path

import numpy as np

from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig

request = json.loads(Path(sys.argv[1]).read_text())
windows = [tuple(f['validation']) for f in request['evaluation']['folds']]
strategy_path = sys.argv[2]
data = sys.argv[3]
params = {}
for a in sys.argv[4:]:
    k, v = a.split('=', 1)
    params[k] = json.loads(v)

assert ExchangeSimulator.__module__ == 'simulator._engine_native', ExchangeSimulator.__module__

for wi, w in enumerate(windows):
    strategy = load_strategy_from_file(strategy_path)
    for k, v in params.items():
        assert hasattr(type(strategy), k), k
        setattr(strategy, k, v)
    rec = []
    inner = strategy.on_order_book_change
    last = [-10**18]

    def wrapped(snapshot, trades, inner=inner, rec=rec, last=last):
        inner(snapshot, trades)
        now = snapshot.timestamp_us
        if now - last[0] >= 1_000_000:
            last[0] = now
            rec.append((now, strategy.pred, strategy.c2_slope, strategy.c2_w, strategy.inv, strategy.pred * strategy.c2_slope))
    strategy.on_order_book_change = wrapped
    config = SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100,
                              max_potential_position=1000, position_breach_penalty_per_second=10000.)
    engine = ExchangeSimulator(strategy, config)
    result = engine.run(Path(data), start_us=w[0], end_us=w[1])
    r = np.array(rec)
    q = np.percentile(r[:, 2], [5, 25, 50, 75, 95])
    # how often would the pull rule fire with raw pred vs calibrated pred
    pull = getattr(type(strategy), 'PULL_TH', 0.6)
    fire_raw = (np.abs(r[:, 1]) > pull).mean()
    fire_cal = (np.abs(r[:, 5]) > pull).mean()
    print(f"fold {wi+1} pnl={result.pnl:.0f} pen={result.breach_penalty:.0f} "
          f"slope p5/25/50/75/95 = {' '.join(f'{x:.2f}' for x in q)} "
          f"w_med={np.median(r[:,3]):.0f} pull_fire raw={fire_raw:.2f} cal={fire_cal:.2f} "
          f"|pred|_med={np.median(np.abs(r[:,1])):.2f}")
