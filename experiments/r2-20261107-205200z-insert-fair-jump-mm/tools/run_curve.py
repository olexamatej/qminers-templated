"""Like run_window.py but saves the pnl curve and a fill ledger (t, sign, price, qty, kind, pred, inv). research only"""
import sys, json, time
from pathlib import Path
import numpy as np
from simulator.main import (MAX_POSITION, MAX_POTENTIAL_POSITION, ORDER_ACCEPT_DELAY_MS,
                            POSITION_BREACH_PENALTY_PER_SECOND, load_strategy_from_file)
from simulator.simulator import ExchangeSimulator, SimulationConfig
strat, data, s0, s1, out = sys.argv[1:6]
s = load_strategy_from_file(strat)
for kv in sys.argv[6:]:
    k, v = kv.split('=', 1); assert hasattr(type(s), k), k; setattr(s, k, json.loads(v))
fills = []
orig = s.on_private_order_update
def wrap(ev):
    o = s.orders.get(ev.order_id)
    if o is not None and ev.filled_quantity and ev.status.name in ('PARTIALLY_FILLED', 'FILLED'):
        fills.append((ev.timestamp_us, o[0], ev.fill_price, ev.filled_quantity, o[4], s.pred, s.inv))
    orig(ev)
s.on_private_order_update = wrap
cfg = SimulationConfig(public_depth=20, max_position=MAX_POSITION, max_potential_position=MAX_POTENTIAL_POSITION,
                       position_breach_penalty_per_second=POSITION_BREACH_PENALTY_PER_SECOND, order_accept_delay_ms=ORDER_ACCEPT_DELAY_MS)
sim = ExchangeSimulator(strategy=s, config=cfg)
st = int(float(s0) * 1e6) or None; en = int(float(s1) * 1e6) or None
res = sim.run(Path(data), start_us=st, end_us=en)
pts = np.array(sim.pnl_curve(res.pnl), dtype=float)
np.savez_compressed(out, pnl=pts, fills=np.array(fills, dtype=float).reshape(-1, 7))
print(json.dumps({'pnl': res.pnl, 'penalty': res.breach_penalty, 'fills': res.fills, 'stats': s.stats()}))
