"""Market-only touch mid after each public callback over R2 train [0,3600000000) us -> npz (t, mid, b1, a1)."""
import sys
from pathlib import Path
import numpy as np
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy
L = Path(sys.argv[1]); out = sys.argv[2]
class Obs(BaseStrategy):
    def __init__(self):
        super().__init__(); self.r = []
    def on_order_book_change(self, s, trades):
        b = next((o.price for o in s.bids if o.owner == 'market'), 0)
        a = next((o.price for o in s.asks if o.owner == 'market'), 0)
        if b and a and a > b:
            self.r.append((s.timestamp_us, b, a))
    def on_private_order_update(self, e):
        pass
o = Obs()
cfg = SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100, max_potential_position=1000,
                       position_breach_penalty_per_second=10000.)
ExchangeSimulator(o, cfg).run(L / 'data/round2.csv', start_us=0, end_us=3600000000)
r = np.array(o.r, dtype=np.int64); assert r[:, 0].max() < 3600000000
np.savez_compressed(out, t=r[:, 0], b1=r[:, 1], a1=r[:, 2])
print(len(r))
