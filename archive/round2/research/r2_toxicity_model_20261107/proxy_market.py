"""Market-only callback rows for [0, 3600000000) us (train only), hb25.Observer columns plus trade-price extremes.

Columns: ts,b,a,bq,aq,bq2,aq2,nb,na,bv,sv (identical to hb25 market.npy) + max_buy_px, min_buy_px,
max_sell_px, min_sell_px, n_trades (0 if none). Rows with an empty/crossed side are dropped exactly like hb25.
Usage: python proxy_market.py <out.npy>
"""
import sys
from array import array
from pathlib import Path
import numpy as np
from simulator.simulator import ExchangeSimulator
from simulator.strategy import BaseStrategy

assert ExchangeSimulator.__module__ == 'simulator._engine_native'
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiment_tools.hb25 import config  # noqa: E402

DATA = Path('/home/dev/.t3/worktrees/qminers-templated/research-r2-toxicity-model/data/snapshots/'
            '88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4.csv')
END = 3_600_000_000


class Obs(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.rows = array('q')
        self.dropped = 0

    def on_order_book_change(self, s, trades):
        b = s.bids[0].price if s.bids else 0
        a = s.asks[0].price if s.asks else 0
        bq = aq = bq2 = aq2 = nb = na = 0
        for o in s.bids:
            if o.price == b:
                bq += o.quantity; nb += 1
            elif o.price == b - 1:
                bq2 += o.quantity
            else:
                break
        for o in s.asks:
            if o.price == a:
                aq += o.quantity; na += 1
            elif o.price == a + 1:
                aq2 += o.quantity
            else:
                break
        bv = sv = 0
        xb, nbp, xs, ns = 0, 0, 0, 0
        for t in trades:
            if t.book_side == 'ask':
                bv += t.quantity
                xb = max(xb, t.price); nbp = t.price if nbp == 0 else min(nbp, t.price)
            else:
                sv += t.quantity
                xs = max(xs, t.price); ns = t.price if ns == 0 else min(ns, t.price)
        if b and a and a > b:
            self.rows.extend((s.timestamp_us, b, a, bq, aq, bq2, aq2, nb, na, bv, sv, xb, nbp, xs, ns, len(trades)))
        elif trades:
            self.dropped += 1

    def on_private_order_update(self, event):
        pass


if __name__ == '__main__':
    obs = Obs()
    sim = ExchangeSimulator(obs, config())
    sim.run(DATA, start_us=0, end_us=END)
    d = np.frombuffer(obs.rows, dtype=np.int64).reshape(-1, 16)
    assert d[-1, 0] < END
    np.save(sys.argv[1], d)
    print(len(d), int(d[0, 0]), int(d[-1, 0]), 'dropped_trade_callbacks', obs.dropped)
