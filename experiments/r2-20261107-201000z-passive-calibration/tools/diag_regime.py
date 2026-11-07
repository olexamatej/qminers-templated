"""Is the online calibration regression a usable regime signal?

Replays a fold, and every 45 s bucket prints the realised 1 s mid-move SD, the online forecast/prediction
correlation rho and the residual (unexplained) 1 s SD read out of the strategy's CAL2 moments, next to the
PnL earned in that bucket. Retrospective observation only; nothing in the strategy changes.

usage: diag_regime.py <runner request.json> <strategy.py> <data.csv> [bucket_s] [param=value ...]
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig

request = json.loads(Path(sys.argv[1]).read_text())
windows = [tuple(f['validation']) for f in request['evaluation']['folds']]
strategy_path = sys.argv[2]
data = sys.argv[3]
rest = [a for a in sys.argv[4:] if '=' in a]
BUCKET = int([a for a in sys.argv[4:] if '=' not in a][0]) * 1_000_000 if any('=' not in a for a in sys.argv[4:]) else 45_000_000
params = {}
for a in rest:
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
            vx = strategy.c2_mxx - strategy.c2_mx ** 2
            vy = strategy.c2_myy - strategy.c2_my ** 2
            c = strategy.c2_mxy - strategy.c2_mx * strategy.c2_my
            rho = c / math.sqrt(vx * vy) if vx > 1e-12 and vy > 1e-12 else 0.0
            rv = max(vy - c * c / vx, 0.0) if vx > 1e-12 else vy
            rec.append((now, rho, math.sqrt(max(vy, 0.0)), math.sqrt(rv), strategy.c2_slope))
    strategy.on_order_book_change = wrapped
    config = SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100,
                              max_potential_position=1000, position_breach_penalty_per_second=10000.)
    engine = ExchangeSimulator(strategy, config)
    result = engine.run(Path(data), start_us=w[0], end_us=w[1])
    curve = engine.pnl_curve(result.pnl)
    ts = np.array([p[0] for p in curve], dtype=float)
    pv = np.array([p[1] for p in curve], dtype=float)
    r = np.array(rec)
    print(f"=== fold {wi+1} pnl={result.pnl:.0f} pen={result.breach_penalty:.0f} "
          f"rho_med={np.median(r[:,1]):.3f} sd1s_med={np.median(r[:,2]):.2f} resid_med={np.median(r[:,3]):.2f}")
    t0 = w[0]
    for b0 in range(w[0], w[1], BUCKET):
        m = (r[:, 0] >= b0) & (r[:, 0] < b0 + BUCKET)
        if not m.any():
            continue
        pm = (ts >= b0) & (ts < b0 + BUCKET)
        d = (pv[pm][-1] - pv[pm][0]) if pm.sum() > 1 else 0.0
        print(f"  t={b0/1e6:7.0f} pnl={d:>9.0f} rho={np.median(r[m,1]):+.3f} "
              f"sd1s={np.median(r[m,2]):5.2f} resid={np.median(r[m,3]):5.2f} slope={np.median(r[m,4]):.2f}")
