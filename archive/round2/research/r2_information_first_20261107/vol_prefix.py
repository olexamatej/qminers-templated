"""Causal threshold for the VOL_EDGE flag: time-weighted quantiles of the trailing 10 s realized |dmid| path
(market-only touch mid after each public callback) over the R2 train prefix [67, 1350000041) us, which precedes
every expanding-WF scored window. No orders are sent."""
import json
from pathlib import Path
import numpy as np
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy

class Obs(BaseStrategy):
    def __init__(self):
        super().__init__(); self.t = []; self.m = []
    def on_order_book_change(self, s, trades):
        b = next((o.price for o in s.bids if o.owner == 'market'), 0)
        a = next((o.price for o in s.asks if o.owner == 'market'), 0)
        if b and a and a > b:
            self.t.append(s.timestamp_us); self.m.append((a + b) / 2)
    def on_private_order_update(self, e):
        pass

o = Obs()
cfg = SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100, max_potential_position=1000,
                       position_breach_penalty_per_second=10000.)
ExchangeSimulator(o, cfg).run(Path('data/round2.csv'), start_us=0, end_us=1350000041)
t = np.array(o.t); m = np.array(o.m); cum = np.r_[0, np.cumsum(np.abs(np.diff(m)))]
i1 = np.searchsorted(t, t - 10_000_000, side='right') - 1
vol = cum - cum[np.maximum(i1, 0)]
dt = np.diff(np.r_[t, 1350000041]); w = dt / dt.sum(); order = np.argsort(vol); cw = np.cumsum(w[order])
q = {str(p): float(vol[order][np.searchsorted(cw, p)]) for p in (0.5, 0.67, 0.8, 0.9)}
print(json.dumps({'window_us': [67, 1350000041], 'callbacks': len(t), 'time_weighted_quantiles_all_prefix_callbacks': q}, indent=1))
