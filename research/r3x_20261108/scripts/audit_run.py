"""Decision audit: replay a strategy with its research `diag` fill log enabled plus a mid series; save npz. Run from checkout root.
usage: audit_run.py <strategy.py> <start_s> <end_s> <out.npz>"""
import sys, array
from pathlib import Path
import numpy as np
from simulator.main import load_strategy_from_file, MAX_POSITION, MAX_POTENTIAL_POSITION, POSITION_BREACH_PENALTY_PER_SECOND, ORDER_ACCEPT_DELAY_MS
from simulator.simulator import ExchangeSimulator, SimulationConfig
assert ExchangeSimulator.__module__ == 'simulator._engine_native'
path, a, b, out = sys.argv[1], int(float(sys.argv[2]) * 1e6), int(float(sys.argv[3]) * 1e6), sys.argv[4]
base = type(load_strategy_from_file(path))
T, B, A = array.array('q'), array.array('q'), array.array('q')
class W(base):
    def on_order_book_change(self, snapshot, trades):
        super().on_order_book_change(snapshot, trades)
        if snapshot.bids and snapshot.asks:
            T.append(snapshot.timestamp_us); B.append(snapshot.bids[0].price); A.append(snapshot.asks[0].price)
s = W(); s.diag = []
cfg = SimulationConfig(public_depth=20, max_position=MAX_POSITION, max_potential_position=MAX_POTENTIAL_POSITION,
                       position_breach_penalty_per_second=POSITION_BREACH_PENALTY_PER_SECOND,
                       order_accept_d1elay_ms=ORDER_ACCEPT_DELAY_MS, show_progress=False) if False else SimulationConfig(public_depth=20, max_position=MAX_POSITION, max_potential_position=MAX_POTENTIAL_POSITION, position_breach_penalty_per_second=POSITION_BREACH_PENALTY_PER_SECOND, order_accept_delay_ms=ORDER_ACCEPT_DELAY_MS, show_progress=False)
r = ExchangeSimulator(strategy=s, config=cfg).run(Path('data/round3.csv'), start_us=a or None, end_us=b)
d = np.array([(t, sd, px, q, ah, pr, inv, role, b1, a1) for t, sd, px, q, ah, pr, inv, role, b1, a1 in s.diag], dtype=float)
np.savez_compressed(out, diag=d, t=np.frombuffer(T, dtype=np.int64), bid=np.frombuffer(B, dtype=np.int64), ask=np.frombuffer(A, dtype=np.int64), pnl=r.pnl)
print(path, r.pnl, len(d), len(T))
