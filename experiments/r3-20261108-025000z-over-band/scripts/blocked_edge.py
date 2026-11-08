"""Diagnostic: forward edge of forecast takes that the 100-lot band blocked in C003 (train [0,3600))."""
import json, sys
from pathlib import Path
import numpy as np
from simulator.main import (MAX_POSITION, MAX_POTENTIAL_POSITION, ORDER_ACCEPT_DELAY_MS,
                            POSITION_BREACH_PENALTY_PER_SECOND, load_strategy_from_file)
from simulator.simulator import ExchangeSimulator, SimulationConfig
base = load_strategy_from_file('experiments/r3-20261108-025000z-over-band/base.py')
Base = type(base)
T, B, A = [], [], []
EV = []  # (t, sign, pred, room, inv, b1, a1, regime)
class Diag(Base):
    def on_order_book_change(self, snapshot, trades):
        bids = [o for o in snapshot.bids if o.owner == 'market']
        asks = [o for o in snapshot.asks if o.owner == 'market']
        if bids and asks:
            T.append(snapshot.timestamp_us); B.append(bids[0].price); A.append(asks[0].price)
        super().on_order_book_change(snapshot, trades)
    def _take(self, sign, price, now):
        room = self.MAX_POS - sign * self.inv
        EV.append((now, sign, self.t_fc, room, self.inv, self.b1, self.a1, self.regime))
        super()._take(sign, price, now)
s = Diag()
cfg = SimulationConfig(max_position=MAX_POSITION, max_potential_position=MAX_POTENTIAL_POSITION,
                       position_breach_penalty_per_second=POSITION_BREACH_PENALTY_PER_SECOND,
                       order_accept_delay_ms=ORDER_ACCEPT_DELAY_MS)
r = ExchangeSimulator(strategy=s, config=cfg).run(Path('data/round3.csv'), end_us=3_600_000_000)
print('pnl', r.pnl)
np.savez(sys.argv[1], T=np.array(T), B=np.array(B), A=np.array(A), EV=np.array(EV, dtype=float))
