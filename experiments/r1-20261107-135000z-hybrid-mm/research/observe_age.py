"""Record age-split touch liquidity (age = newest market id seen - order id, in inserts) on the full tape.
Rows align 1:1 with observe.py's full-tape rows. Columns: maxid, then for bid/ask touch:
qty & count of orders younger than 50/300 inserts, qty of orders older than 2000 inserts."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from harness import DATA, FULL_END_US
from simulator import main as cli
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy

class Obs(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.rows = []
        self.maxid = 0
    def on_order_book_change(self, snapshot, trades):
        mx = self.maxid
        out = []
        for book in (snapshot.bids, snapshot.asks):
            for o in book:
                i = int(o.order_id)
                if i > mx:
                    mx = i
        self.maxid = mx
        for book in (snapshot.bids, snapshot.asks):
            p1 = book[0].price if book else 0
            y50q = y50n = y300q = y300n = o2q = 0
            for o in book:
                if o.price != p1:
                    break
                age = mx - int(o.order_id)
                if age < 50:
                    y50q += o.quantity; y50n += 1
                if age < 300:
                    y300q += o.quantity; y300n += 1
                if age > 2000:
                    o2q += o.quantity
            out += [y50q, y50n, y300q, y300n, o2q]
        self.rows.append(out)
    def on_private_order_update(self, event):
        pass

s = Obs()
cfg = SimulationConfig(public_depth=20, max_position=100, max_potential_position=1000,
                       position_breach_penalty_per_second=10_000.0, order_accept_delay_ms=5)
ExchangeSimulator(strategy=s, config=cfg).run(DATA, end_us=FULL_END_US)
np.save(sys.argv[1], np.array(s.rows, dtype=np.int64))
print(len(s.rows))
