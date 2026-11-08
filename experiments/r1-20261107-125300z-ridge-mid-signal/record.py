"""Replay Round 1 train through the engine and sample causal features + mid on a 100 ms grid.

Usage: python record.py <round1.csv> <out.npz>
Train only: the engine rebuilds the book from the prefix and stops at the train end.
Each grid point g gets the state after the last event with timestamp <= g.
"""

import sys
from pathlib import Path

import numpy as np

from features import FeatureState
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy

TRAIN_START_US = 8661
TRAIN_END_US = 7_200_000_000
GRID_US = 100_000


class Recorder(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.state = FeatureState()
        self.next_grid = (TRAIN_START_US // GRID_US + 1) * GRID_US
        self.times, self.rows, self.mids = [], [], []

    def on_order_book_change(self, snapshot, trades):
        ts = snapshot.timestamp_us
        while self.next_grid < ts:
            if self.state.ready():
                self.times.append(self.next_grid)
                self.rows.append(self.state.vector(self.next_grid))
                self.mids.append(self.state.mid)
            self.next_grid += GRID_US
        self.state.update(ts, snapshot, trades)

    def on_private_order_update(self, event):
        pass


def main():
    data, out = Path(sys.argv[1]), Path(sys.argv[2])
    recorder = Recorder()
    config = SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100,
                              max_potential_position=1000, position_breach_penalty_per_second=10000)
    ExchangeSimulator(recorder, config).run(data, start_us=TRAIN_START_US, end_us=TRAIN_END_US)
    np.savez_compressed(out, t=np.array(recorder.times, dtype=np.int64),
                        x=np.array(recorder.rows, dtype=np.float64), mid=np.array(recorder.mids))
    print(f'{len(recorder.times)} grid samples -> {out}')


if __name__ == '__main__':
    main()
