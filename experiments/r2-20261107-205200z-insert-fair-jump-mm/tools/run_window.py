"""Local continuous cold-start run on a window with class-constant overrides. usage: run_window.py strat data start_s end_s [K=V ...]"""
import sys, json, time
from pathlib import Path
from simulator.main import (MAX_POSITION, MAX_POTENTIAL_POSITION, ORDER_ACCEPT_DELAY_MS,
                            POSITION_BREACH_PENALTY_PER_SECOND, load_strategy_from_file)
from simulator.simulator import ExchangeSimulator, SimulationConfig
strat, data, s0, s1 = sys.argv[1:5]
s = load_strategy_from_file(strat)
ov = {}
for kv in sys.argv[5:]:
    k, v = kv.split('=', 1); assert hasattr(type(s), k), k; ov[k] = json.loads(v); setattr(s, k, ov[k])
cfg = SimulationConfig(public_depth=20, max_position=MAX_POSITION, max_potential_position=MAX_POTENTIAL_POSITION,
                       position_breach_penalty_per_second=POSITION_BREACH_PENALTY_PER_SECOND, order_accept_delay_ms=ORDER_ACCEPT_DELAY_MS)
t0 = time.time()
sim = ExchangeSimulator(strategy=s, config=cfg)
st = int(float(s0) * 1e6) or None; en = int(float(s1) * 1e6) or None
res = sim.run(Path(data), start_us=st, end_us=en)
pts = sim.pnl_curve(res.pnl)
blocks = []
import bisect
ts = [p[0] for p in pts]
lo = (st or 0); hi = en or (pts[-1][0] + 1)
b = lo
prev = 0.0
while b < hi:
    e = min(b + 600_000_000, hi)
    j = bisect.bisect_right(ts, e) - 1
    v = pts[j][1] if j >= 0 else 0.0
    blocks.append(round(v - prev)); prev = v; b = e
r = res.model_dump(mode='json')
print(json.dumps({'pnl': round(r['pnl'], 1), 'penalty': round(r['breach_penalty'], 1), 'fills': r['fills'], 'vol': r['traded_volume'],
                  'blocks10m': blocks, 'stats': s.stats(), 'runtime': round(time.time() - t0, 1), 'ov': ov}))
