"""No-trade observer: per-callback book/trade state on the full public tape for forecast feature research.

    uv run python <this> logs/hladder/tape_rich.npz

Rows align 1:1 with the parent's observe.py full-tape rows (same callbacks). Columns are listed in COLS.
Order age is measured in inserts: newest market order id seen so far minus the order's id.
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

COLS = ('ts bid ask bq aq bq2 aq2 bq3 aq3 nb na nb2 na2 nb3 na3 bq5 aq5 '
        'bfront afront bmax amax byoung ayoung bold aold bage aage '
        'bv sv ntb nts maxtb maxts').split()


class Observer(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.rows = []
        self.maxid = 0

    def on_order_book_change(self, snapshot, trades):
        mx = self.maxid
        for book in (snapshot.bids, snapshot.asks):
            for o in book:
                i = int(o.order_id)
                if i > mx:
                    mx = i
        self.maxid = mx
        row = [snapshot.timestamp_us, 0, 0]
        side = []
        for k, (book, d) in enumerate(((snapshot.bids, -1), (snapshot.asks, 1))):
            p1 = book[0].price if book else 0
            row[1 + k] = p1
            q = [0, 0, 0]
            n = [0, 0, 0]
            q5 = 0
            front = mxq = young = old = agesum = 0
            for o in book:
                lvl = (o.price - p1) * d
                if lvl >= 5:
                    break
                q5 += o.quantity
                if lvl < 3:
                    q[lvl] += o.quantity
                    n[lvl] += 1
                if lvl == 0:
                    if front == 0:
                        front = o.quantity
                    if o.quantity > mxq:
                        mxq = o.quantity
                    age = mx - int(o.order_id)
                    agesum += age * o.quantity
                    if age < 100:
                        young += o.quantity
                    elif age > 3000:
                        old += o.quantity
            side.append((q, n, q5, front, mxq, young, old, agesum // max(q[0], 1)))
        (bq, bn, bq5, bf, bm, by, bo, ba), (aq, an, aq5, af, am, ay, ao, aa) = side
        row += [bq[0], aq[0], bq[1], aq[1], bq[2], aq[2], bn[0], an[0], bn[1], an[1], bn[2], an[2], bq5, aq5,
                bf, af, bm, am, by, ay, bo, ao, ba, aa]
        bv = sv = ntb = nts = mb = ms = 0
        for t in trades:
            if t.book_side == 'ask':
                bv += t.quantity
                ntb += 1
                if t.quantity > mb:
                    mb = t.quantity
            else:
                sv += t.quantity
                nts += 1
                if t.quantity > ms:
                    ms = t.quantity
        row += [bv, sv, ntb, nts, mb, ms]
        self.rows.append(row)

    def on_private_order_update(self, event):
        pass


def main():
    out = Path(sys.argv[1])
    out.parent.mkdir(parents=True, exist_ok=True)
    strat = Observer()
    config = SimulationConfig(public_depth=20, max_position=100, max_potential_position=1000,
                              position_breach_penalty_per_second=10_000.0, order_accept_delay_ms=5)
    ExchangeSimulator(strategy=strat, config=config).run(DATA, end_us=FULL_END_US)
    arr = np.array(strat.rows, dtype=np.int64)
    assert arr.shape[1] == len(COLS)
    np.savez_compressed(out, data=arr, columns=np.array(COLS))
    print(arr.shape)


if __name__ == '__main__':
    main()
