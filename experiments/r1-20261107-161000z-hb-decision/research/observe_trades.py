"""No-trade observer: per-callback touch prices and every market trade with its maker order id.

    uv run python <this> logs/hdecision/trades.npz

Callback rows align 1:1 with hybrid-ladder's observe_rich.py rows (same callbacks, same order).
`cb` arrays: ts, bid, ask. `tr` arrays: callback index, price, quantity, maker order id, side
(+1 = maker rested on the ask, i.e. aggressive buy; -1 = maker on the bid). Used by cf_label.py.
"""
import os
import sys
from pathlib import Path

import numpy as np

MAIN = Path(os.environ.get('QMINERS_MAIN', '/Users/Matyas.Krejza/Documents/hackathons/qminers-templated'))
sys.path.insert(0, str(MAIN / 'experiments' / 'r1-20261107-135000z-hybrid-mm' / 'research'))
from harness import DATA, FULL_END_US  # noqa: E402

from simulator.simulator import ExchangeSimulator, SimulationConfig  # noqa: E402
from simulator.strategy import BaseStrategy  # noqa: E402


class Observer(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.cb = []
        self.tr = []

    def on_order_book_change(self, snapshot, trades):
        i = len(self.cb)
        b = snapshot.bids[0].price if snapshot.bids else 0
        a = snapshot.asks[0].price if snapshot.asks else 0
        self.cb.append((snapshot.timestamp_us, b, a))
        for t in trades:
            self.tr.append((i, t.timestamp_us, t.price, t.quantity, int(t.maker_order_id),
                            1 if t.book_side == 'ask' else -1))

    def on_private_order_update(self, event):
        pass


def main():
    out = Path(sys.argv[1])
    out.parent.mkdir(parents=True, exist_ok=True)
    strat = Observer()
    config = SimulationConfig(public_depth=20, max_position=100, max_potential_position=1000,
                              position_breach_penalty_per_second=10_000.0, order_accept_delay_ms=5)
    ExchangeSimulator(strategy=strat, config=config).run(DATA, end_us=FULL_END_US)
    cb = np.array(strat.cb, dtype=np.int64)
    tr = np.array(strat.tr, dtype=np.int64)
    np.savez_compressed(out, cb=cb, tr=tr)
    print(cb.shape, tr.shape)


if __name__ == '__main__':
    main()
