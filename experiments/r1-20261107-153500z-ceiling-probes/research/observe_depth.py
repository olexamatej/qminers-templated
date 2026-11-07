"""No-trade observer: per callback, market sizes and order counts at levels 1-4 (relative to each side's touch).

    .venv/bin/python .../observe_depth.py OUT.npy
Rows align 1:1 with hybrid-mm observe.py full (same callbacks). Columns: bq1..bq4, aq1..aq4, nb1..nb4, na1..na4.
"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'r1-20261107-135000z-hybrid-mm' / 'research'))
from harness import DATA, FULL_END_US  # noqa: E402
from simulator.simulator import ExchangeSimulator, SimulationConfig  # noqa: E402
from simulator.strategy import BaseStrategy  # noqa: E402


class Obs(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.rows = []

    def on_order_book_change(self, snapshot, trades):
        r = [0] * 16
        for book, off, sg in ((snapshot.bids, 0, -1), (snapshot.asks, 4, 1)):
            top = None
            for o in book:
                if top is None:
                    top = o.price
                k = sg * (o.price - top)
                if k > 3:
                    break
                r[off + k] += o.quantity
                r[8 + off + k] += 1
        self.rows.append(r)

    def on_private_order_update(self, event):
        pass


obs = Obs()
ExchangeSimulator(strategy=obs, config=SimulationConfig(public_depth=20, max_position=100, max_potential_position=1000,
                  position_breach_penalty_per_second=10_000.0, order_accept_delay_ms=5)).run(DATA, end_us=FULL_END_US)
np.save(sys.argv[1], np.array(obs.rows, dtype=np.int32))
print(len(obs.rows))
