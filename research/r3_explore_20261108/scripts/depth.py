"""Market-only native replay of R3 train -> per-callback market depth (lots) at 1..20 ticks from each touch.

uv run python research/r3_explore_20261108/scripts/depth.py <train.csv> <out.npz>
"""
import sys
from pathlib import Path
import numpy as np
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy


class Rec(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.t = []
        self.rows = []

    def on_order_book_change(self, snapshot, trades):
        row = [0] * 40
        if snapshot.bids:
            b1 = snapshot.bids[0].price
            for o in snapshot.bids:
                row[min(19, b1 - o.price)] += o.quantity
        if snapshot.asks:
            a1 = snapshot.asks[0].price
            for o in snapshot.asks:
                row[20 + min(19, o.price - a1)] += o.quantity
        self.t.append(snapshot.timestamp_us)
        self.rows.append(row)

    def on_private_order_update(self, event):
        pass


def main(src, out):
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    rec = Rec()
    ExchangeSimulator(rec, SimulationConfig(
        order_accept_delay_ms=5, public_depth=20, max_position=100,
        max_potential_position=1000, position_breach_penalty_per_second=10000)).run(Path(src))
    np.savez_compressed(out, t=np.array(rec.t, dtype=np.int64), d=np.array(rec.rows, dtype=np.int32))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
