"""Instrumented C003 replay on R3 train -> C003 signal + literature-derived candidate features.

uv run python research/lit_features_20261108/scripts/record.py <train.csv> <out.npz>

Every callback stores (t, mid, spread); every >=20 ms it also stores C003's `pred`, `fv_signal`, `regime`, `inv`
and the candidate features below. All features use only the public snapshot (market-owned orders) and `trades`.

Candidates (source in ../README.md):
  aged imbalance   touch imbalance from orders resting >= 100 ms / >= 1 s (book filtration, arXiv 2507.22712)
  fresh imbalance  touch imbalance from orders younger than 100 ms
  depletion        log time-to-depletion asymmetry of the touch queues (queue-reactive, arXiv 2403.02572)
  ofi              Cont-style touch order-flow imbalance, exponential decay 50 ms / 300 ms, per touch depth
  hawkes           signed market-order arrival counts with exponential kernels 50 ms / 500 ms;
                   unsigned intensity ratio fast/slow (burst onset)
"""
import sys
from array import array
from math import exp, log
from pathlib import Path

import numpy as np
from simulator.simulator import ExchangeSimulator, SimulationConfig
from strategies.hybrid_mm_r3_regime_fv import HybridTakeReplace

NAMES = ['qi_age100', 'qi_age1s', 'qi_fresh', 'qi_aged3', 'depl200', 'depl1s',
         'ofi50', 'ofi300', 'hk_s50', 'hk_s500', 'hk_ratio', 'qi_raw',
         'hk_s20', 'hk_s100', 'hk_s200', 'hkv_50', 'hkv_200', 'hk_fill50']


class Rec(HybridTakeReplace):
    def __init__(self):
        super().__init__()
        self.tt = array('q')
        self.mm = array('d')
        self.ss = array('d')
        self.rows = []
        self.last_rec = -10**18
        self.first = {}
        self.ncb = 0
        self.prev = None          # (t, b1, bq, a1, aq)
        self.out = [0.0, 0.0, 0.0, 0.0]   # bid/ask outflow EWMA at tau 200 ms, 1 s
        self.ofi = [0.0, 0.0]
        self.depth = 50.0
        self.hk = [0.0, 0.0, 0.0, 0.0]    # signed 50, signed 500, unsigned 50, unsigned 500
        self.hx = [0.0] * 6               # signed counts 20/100/200 ms, signed volume 50/200 ms, signed fills 50 ms

    def on_order_book_change(self, snapshot, trades):
        super().on_order_book_change(snapshot, trades)
        now = snapshot.timestamp_us
        bids = [o for o in snapshot.bids if o.owner == 'market']
        asks = [o for o in snapshot.asks if o.owner == 'market']
        if not bids or not asks:
            return
        first = self.first
        self.ncb += 1
        if self.ncb % 20000 == 0:
            live = {o.order_id for o in bids} | {o.order_id for o in asks}
            self.first = first = {k: v for k, v in first.items() if k in live}
        b1, a1 = bids[0].price, asks[0].price
        side_stats = []
        for book, best, sgn in ((bids, b1, 1), (asks, a1, -1)):
            q = q100 = q1s = qf = q3 = 0
            for o in book:
                ft = first.get(o.order_id)
                if ft is None:
                    first[o.order_id] = ft = now
                age = now - ft
                lvl = (best - o.price) * sgn
                if lvl < 3 and age >= 100_000:
                    q3 += o.quantity
                if lvl == 0:
                    q += o.quantity
                    if age >= 100_000:
                        q100 += o.quantity
                    else:
                        qf += o.quantity
                    if age >= 1_000_000:
                        q1s += o.quantity
            side_stats.append((q, q100, q1s, qf, q3))
        (bq, b100, b1s, bf, b3), (aq, a100, a1s, af, a3) = side_stats
        mid = (a1 + b1) * 0.5
        self.tt.append(now)
        self.mm.append(mid)
        self.ss.append(a1 - b1)

        # queue outflow / OFI from the change of the touch since the previous callback
        p = self.prev
        if p is not None:
            dt = max(0, now - p[0])
            pb1, pbq, pa1, paq = p[1], p[2], p[3], p[4]
            ob = (pbq if b1 < pb1 else max(0, pbq - bq) if b1 == pb1 else 0)
            oa = (paq if a1 > pa1 else max(0, paq - aq) if a1 == pa1 else 0)
            for k, tau in ((0, 200_000), (2, 1_000_000)):
                d = exp(-dt / tau)
                self.out[k] = self.out[k] * d + ob
                self.out[k + 1] = self.out[k + 1] * d + oa
            e = ((bq if b1 >= pb1 else 0) - (pbq if b1 <= pb1 else 0)
                 - (aq if a1 <= pa1 else 0) + (paq if a1 >= pa1 else 0))
            for k, tau in ((0, 50_000), (1, 300_000)):
                self.ofi[k] = self.ofi[k] * exp(-dt / tau) + e
            self.depth += 0.001 * (0.5 * (bq + aq) - self.depth)
            ns = nu = sv = sf = 0
            seen = set()
            for tr in trades:
                if tr.taker_owner == 'market':
                    sg = 1 if tr.book_side == 'ask' else -1
                    sv += sg * tr.quantity
                    sf += sg
                    if tr.taker_order_id not in seen:
                        seen.add(tr.taker_order_id)
                        ns += sg
                        nu += 1
            hx = self.hx
            for k, tau, v in ((0, 20_000, ns), (1, 100_000, ns), (2, 200_000, ns),
                              (3, 50_000, sv), (4, 200_000, sv), (5, 50_000, sf)):
                hx[k] = hx[k] * exp(-dt / tau) + v
            for k, tau in ((0, 50_000), (1, 500_000)):
                d = exp(-dt / tau)
                self.hk[k] = self.hk[k] * d + ns
                self.hk[k + 2] = self.hk[k + 2] * d + nu
        self.prev = (now, b1, bq, a1, aq)

        if now - self.last_rec < 20_000:
            return
        self.last_rec = now
        qi = lambda x, y: (x - y) / (x + y) if x + y > 0 else 0.0
        depl = lambda q1, o1, q2, o2: log((q2 + 1.0) / (o2 + 1.0)) - log((q1 + 1.0) / (o1 + 1.0))
        hk = self.hk
        self.rows.append([
            now, mid, a1 - b1, self.regime, self.inv, self.pred, self.fv_signal,
            qi(b100, a100), qi(b1s, a1s), qi(bf, af), qi(b3, a3),
            # positive = ask queue depletes sooner relative to bid -> up
            -depl(bq, self.out[0], aq, self.out[1]), -depl(bq, self.out[2], aq, self.out[3]),
            self.ofi[0] / self.depth, self.ofi[1] / self.depth,
            hk[0], hk[1], (hk[2] + 0.05) / (hk[3] * 0.1 + 0.05), qi(bq, aq)] + self.hx)


def main(src, out):
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    rec = Rec()
    res = ExchangeSimulator(rec, SimulationConfig(
        order_accept_delay_ms=5, public_depth=20, max_position=100,
        max_potential_position=1000, position_breach_penalty_per_second=10000)).run(Path(src))
    print('pnl', res.pnl)
    np.savez_compressed(out, t=np.frombuffer(rec.tt, dtype=np.int64), mid=np.frombuffer(rec.mm),
                        spread=np.frombuffer(rec.ss), rows=np.array(rec.rows), names=np.array(NAMES))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
