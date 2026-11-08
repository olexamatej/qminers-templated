"""Instrumented C006 replay -> features sampled every >=20 ms (base 25, r3 17, fv 4, spread, regime, inv, pred, fv_signal).

uv run python research/r3_explore_20261108/scripts/c006_feats.py <train.csv> <out.npz>
Research-only: patches the strategy source to expose the local feature tuple.
"""
import sys
from pathlib import Path
import numpy as np
from simulator.simulator import ExchangeSimulator, SimulationConfig

src = Path('strategies/hybrid_mm_r3_regime_fv_dmr.py').read_text()
src = src.replace("        p = self.INTERCEPT\n", "        self._x = x\n        p = self.INTERCEPT\n", 1)
ns = {}
exec(compile(src, 'c006_patched', 'exec'), ns)
Base = ns['HybridTakeReplace']


class Rec(Base):
    def __init__(self):
        super().__init__()
        self.rows = []
        self.last = -10**18
        self._x = None

    def on_order_book_change(self, snapshot, trades):
        super().on_order_book_change(snapshot, trades)
        now = snapshot.timestamp_us
        if now - self.last >= 20000 and self._x is not None and self.b1 and self.a1:
            self.last = now
            self.rows.append([now, self.a1 - self.b1, self.regime, self.inv, self.pred, self.fv_signal]
                             + list(self._x) + list(self.r3_x) + list(self.fv_x))


def main(train, out):
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    r = Rec()
    print(ExchangeSimulator(r, SimulationConfig(
        order_accept_delay_ms=5, public_depth=20, max_position=100,
        max_potential_position=1000, position_breach_penalty_per_second=10000)).run(Path(train)).pnl)
    np.savez_compressed(out, a=np.array(r.rows))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
