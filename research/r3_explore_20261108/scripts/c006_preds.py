"""Instrumented C006 replay on R3 train -> per-callback (t, pred, fv_signal, regime, inv).

uv run python research/r3_explore_20261108/scripts/c006_preds.py <train.csv> <out.npz>
pred = C006 forecast incl. R3 residual, before FV; fv = insert-price FV signal (already weighted).
"""
import sys
from pathlib import Path
import numpy as np
from simulator.simulator import ExchangeSimulator, SimulationConfig
from strategies.hybrid_mm_r3_regime_fv_dmr import HybridTakeReplace


class Rec(HybridTakeReplace):
    def __init__(self):
        super().__init__()
        self.rows = []

    def on_order_book_change(self, snapshot, trades):
        super().on_order_book_change(snapshot, trades)
        self.rows.append((snapshot.timestamp_us, self.pred, self.fv_signal, self.regime, self.inv))


def main(src, out):
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    rec = Rec()
    sim = ExchangeSimulator(rec, SimulationConfig(
        order_accept_delay_ms=5, public_depth=20, max_position=100,
        max_potential_position=1000, position_breach_penalty_per_second=10000))
    res = sim.run(Path(src))
    print(res)
    a = np.array(rec.rows)
    np.savez_compressed(out, t=a[:, 0].astype(np.int64), pred=a[:, 1], fv=a[:, 2], regime=a[:, 3], inv=a[:, 4])


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
