"""Exploration probe: sample the public 20-tick book on a fixed grid, aggregate individual orders by price.

Run through the simulator so the book matches the engine exactly (IOC handling, depth window).

usage: sample_book.py <data.csv> <out.npz> [--end-us N] [--step-ms 250]
"""
import argparse
from pathlib import Path

import numpy as np

from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy

DEPTH = 21


class Probe(BaseStrategy):
    STEP_US = 250_000

    def __init__(self):
        super().__init__()
        self.next_t = 0
        self.ts = []
        self.mids = []
        self.b = []
        self.a = []

    def _side(self, book, touch, sign):
        arr = [0] * DEPTH
        for o in book:
            if o.owner != 'market':
                continue
            d = sign * (touch - o.price)
            if d < 0:
                continue
            if d >= DEPTH:
                break
            arr[d] += o.quantity
        return arr

    def on_order_book_change(self, snapshot, trades):
        if snapshot.timestamp_us < self.next_t:
            return
        self.next_t = snapshot.timestamp_us + self.STEP_US
        b1 = a1 = 0
        for o in snapshot.bids:
            if o.owner == 'market':
                b1 = o.price
                break
        for o in snapshot.asks:
            if o.owner == 'market':
                a1 = o.price
                break
        if not b1 or not a1 or a1 <= b1:
            return
        self.ts.append(snapshot.timestamp_us)
        self.mids.append((a1 + b1) * 0.5)
        self.b.append(self._side(snapshot.bids, b1, 1))
        self.a.append(self._side(snapshot.asks, a1, -1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('data')
    ap.add_argument('out')
    ap.add_argument('--end-us', type=int, default=1_350_000_000)
    ap.add_argument('--step-ms', type=int, default=250)
    a = ap.parse_args()
    from simulator.simulator import ExchangeSimulator as ES
    assert ES.__module__ == 'simulator._engine_native', ES.__module__
    strategy = Probe()
    strategy.STEP_US = a.step_ms * 1000
    config = SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100,
                              max_potential_position=1000, position_breach_penalty_per_second=10000.)
    engine = ExchangeSimulator(strategy, config)
    engine.run(Path(a.data), start_us=0, end_us=a.end_us)
    ts = np.asarray(strategy.ts)
    mids = np.asarray(strategy.mids)
    B = np.asarray(strategy.b, dtype=np.int64)
    A = np.asarray(strategy.a, dtype=np.int64)
    np.savez_compressed(a.out, ts=ts, mids=mids, B=B, A=A, step_s=a.step_ms / 1000.0)
    print('samples', len(ts), B.shape, 'span_s', float(ts[-1] - ts[0]) / 1e6)


if __name__ == '__main__':
    main()
