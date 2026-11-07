"""Record per-callback L1 state and trade flow on Round 1 train (no orders sent).

    .venv/bin/python experiments/r1-20261107-135000z-hybrid-mm/research/observe.py logs/hmm/tape_train.npz

Columns: ts_us, bid, ask, bid_qty, ask_qty, bid2_qty, ask2_qty, n_bid_orders,
n_ask_orders, buy_vol (aggressive buys, book_side='ask'), sell_vol, buy_px_max,
sell_px_min, n_trades. Train window only.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from harness import DATA, TRAIN_END_US, FULL_END_US  # noqa: E402

from simulator import main as cli  # noqa: E402
from simulator.simulator import ExchangeSimulator, SimulationConfig  # noqa: E402
from simulator.strategy import BaseStrategy  # noqa: E402


class Observer(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.rows = []

    def on_order_book_change(self, snapshot, trades):
        bids = snapshot.bids
        asks = snapshot.asks
        b1 = bids[0].price if bids else 0
        a1 = asks[0].price if asks else 0
        bq = bq2 = nb = 0
        for o in bids:
            if o.price == b1:
                bq += o.quantity
                nb += 1
            elif o.price == b1 - 1:
                bq2 += o.quantity
            else:
                break
        aq = aq2 = na = 0
        for o in asks:
            if o.price == a1:
                aq += o.quantity
                na += 1
            elif o.price == a1 + 1:
                aq2 += o.quantity
            else:
                break
        bv = sv = 0
        bpx = 0
        spx = 0
        for t in trades:
            if t.book_side == 'ask':
                bv += t.quantity
                if t.price > bpx:
                    bpx = t.price
            else:
                sv += t.quantity
                if spx == 0 or t.price < spx:
                    spx = t.price
        self.rows.append((snapshot.timestamp_us, b1, a1, bq, aq, bq2, aq2, nb, na, bv, sv, bpx, spx, len(trades)))

    def on_private_order_update(self, event):
        pass


def main():
    out = Path(sys.argv[1])
    strat = Observer()
    config = SimulationConfig(public_depth=20, max_position=cli.MAX_POSITION,
                              max_potential_position=cli.MAX_POTENTIAL_POSITION,
                              position_breach_penalty_per_second=cli.POSITION_BREACH_PENALTY_PER_SECOND,
                              order_accept_delay_ms=cli.ORDER_ACCEPT_DELAY_MS)
    sim = ExchangeSimulator(strategy=strat, config=config)
    sim.run(DATA, end_us=FULL_END_US if len(sys.argv) > 2 and sys.argv[2] == 'full' else TRAIN_END_US)
    arr = np.array(strat.rows, dtype=np.int64)
    np.savez_compressed(out, data=arr, columns=np.array(
        'ts bid ask bq aq bq2 aq2 nb na bv sv bpx spx ntr'.split()))
    print(arr.shape)


if __name__ == '__main__':
    main()
