"""Record market order counts at the touch and one tick behind on each side (full tape, rows align with observe.py)."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from harness import DATA, FULL_END_US
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy
class Obs(BaseStrategy):
    def __init__(self):
        super().__init__(); self.rows = []
    def on_order_book_change(self, snapshot, trades):
        r = []
        for book, d in ((snapshot.bids, -1), (snapshot.asks, 1)):
            p1 = book[0].price if book else 0
            n2 = n3 = 0
            for o in book:
                if o.price == p1 + d: n2 += 1
                elif o.price == p1 + 2 * d: n3 += 1
                elif o.price != p1: break
            r += [n2, n3]
        self.rows.append(r)
    def on_private_order_update(self, event): pass
s = Obs()
cfg = SimulationConfig(public_depth=20, max_position=100, max_potential_position=1000,
                       position_breach_penalty_per_second=10_000.0, order_accept_delay_ms=5)
ExchangeSimulator(strategy=s, config=cfg).run(DATA, end_us=FULL_END_US)
np.save(sys.argv[1], np.array(s.rows, dtype=np.int32)); print(len(s.rows))
