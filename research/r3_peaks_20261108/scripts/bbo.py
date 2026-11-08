"""Market-only native replay of R3 train [0,3600) s -> per-callback BBO array.

uv run python research/r3_peaks_20261108/scripts/bbo.py <out.npz>
Reads data/round3.csv, stops at the train boundary before parsing later rows.
"""
import csv, sys, tempfile
from pathlib import Path
import numpy as np
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy

END_US = 3_600_000_000
SRC = Path('data/round3.csv')


class Recorder(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.rows = []

    def on_order_book_change(self, snapshot, trades):
        b, a = snapshot.bids, snapshot.asks
        bid = b[0].price if b else -1
        ask = a[0].price if a else -1
        bq = sum(o.quantity for o in b if o.price == bid) if b else 0
        aq = sum(o.quantity for o in a if o.price == ask) if a else 0
        vol = sv = 0
        for t in trades:
            vol += t.quantity
            sv += t.quantity if t.book_side == 'ask' else -t.quantity
        self.rows.append((snapshot.timestamp_us, bid, ask, bq, aq, vol, sv))

    def on_private_order_update(self, event):
        pass


def main(out):
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    with tempfile.TemporaryDirectory() as d:
        prefix = Path(d) / 'train.csv'
        with SRC.open() as inp, prefix.open('w') as o:
            o.write(inp.readline())
            for line in inp:
                t = line.split(',', 1)[0]
                if round(float(t) * 1e6) >= END_US:
                    break  # boundary row: only its timestamp is read
                o.write(line)
        rec = Recorder()
        sim = ExchangeSimulator(rec, SimulationConfig(
            order_accept_delay_ms=5, public_depth=20, max_position=100,
            max_potential_position=1000, position_breach_penalty_per_second=10000))
        sim.run(prefix)
    arr = np.array(rec.rows, dtype=np.int64)
    np.savez_compressed(out, t=arr[:, 0], bid=arr[:, 1], ask=arr[:, 2], bq=arr[:, 3],
                        aq=arr[:, 4], vol=arr[:, 5], sv=arr[:, 6])
    print(len(arr), 'callbacks')


if __name__ == '__main__':
    main(sys.argv[1])
