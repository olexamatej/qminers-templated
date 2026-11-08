"""Market-only replay recorder (no user orders): one row per public callback.

usage: market_record.py <data.csv> <out.npz>

Columns: t (us), b1, a1, bq, aq (market lots at touch), bq2, aq2 (next level), fs (signed aggressive market
flow in this callback, + = buy aggressor), fv (volume), ntr (trades), pmin/pmax (trade price range in this callback,
0 if none), bvis/avis (visible market lots within 20 ticks). Native engine asserted.
"""
import sys
from pathlib import Path

import numpy as np

from simulator.main import (MAX_POSITION, MAX_POTENTIAL_POSITION, ORDER_ACCEPT_DELAY_MS,
                            POSITION_BREACH_PENALTY_PER_SECOND)
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy


class Recorder(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.rows = []

    def on_order_book_change(self, snapshot, trades):
        b1 = bq = bq2 = bvis = 0
        for o in snapshot.bids:
            bvis += o.quantity
            if b1 == 0:
                b1 = o.price
            if o.price == b1:
                bq += o.quantity
            elif o.price == b1 - 1:
                bq2 += o.quantity
        a1 = aq = aq2 = avis = 0
        for o in snapshot.asks:
            avis += o.quantity
            if a1 == 0:
                a1 = o.price
            if o.price == a1:
                aq += o.quantity
            elif o.price == a1 + 1:
                aq2 += o.quantity
        fs = fv = ntr = 0
        pmin = pmax = 0
        for t in trades:
            ntr += 1
            fv += t.quantity
            fs += t.quantity if t.book_side == 'ask' else -t.quantity
            if pmin == 0 or t.price < pmin:
                pmin = t.price
            if t.price > pmax:
                pmax = t.price
        self.rows.append((snapshot.timestamp_us, b1, a1, bq, aq, bq2, aq2, fs, fv, ntr, pmin, pmax, bvis, avis))

    def on_private_order_update(self, event):
        pass


def main():
    data, out = sys.argv[1], sys.argv[2]
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    s = Recorder()
    sim = ExchangeSimulator(strategy=s, config=SimulationConfig(
        public_depth=20, max_position=MAX_POSITION, max_potential_position=MAX_POTENTIAL_POSITION,
        position_breach_penalty_per_second=POSITION_BREACH_PENALTY_PER_SECOND,
        order_accept_delay_ms=ORDER_ACCEPT_DELAY_MS))
    res = sim.run(Path(data))
    a = np.array(s.rows, dtype=np.int64)
    cols = ['t', 'b1', 'a1', 'bq', 'aq', 'bq2', 'aq2', 'fs', 'fv', 'ntr', 'pmin', 'pmax', 'bvis', 'avis']
    np.savez_compressed(out, **{c: a[:, i] for i, c in enumerate(cols)})
    print(len(a), 'rows; events', res.model_dump().get('events', None))


if __name__ == '__main__':
    main()
