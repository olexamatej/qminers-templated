"""Step-1 analysis: track individual market orders (MBO) on the exploration window [0, 1350) s.

Runs the simulator with a recording-only strategy (no orders placed) that keeps an oid-keyed dict of
market orders visible in the public snapshot and computes candidate features per callback:
  (a) large-order (>= LARGE lots) appearances / cancels within 2 ticks of the touch per side (1 s, 5 s)
  (b) mean age of orders at the best level per side
  (c) cancel volume rate near touch per side (total and large)
  (d) best-level queue change over 1 s (depletion)
Also records the HB5 forecast (pred) from the frozen hb5_r2ref feature code to measure incremental
value: correlation with the 1 s future mid change and with the residual after projecting on pred.

usage: uv run python experiments/r2-20261107-201000z-mbo-order-signals/tools/mbo_analyze.py <data.csv> [end_s=1350]
"""
import sys
from pathlib import Path

from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy

LARGE = 100  # lots; checked against the printed size distribution

NAMES = ['ts', 'mid', 'pred',
         'aB1', 'aS1', 'aBmS1', 'aB5', 'aS5', 'aBmS5',      # large appearances near touch
         'cB1', 'cS1', 'cBmS1', 'cB5', 'cS5', 'cBmS5',      # large cancels near touch
         'tB1', 'tS1', 'tBmS1',                             # total cancels near touch
         'ageB', 'ageS', 'ageBmS',                          # mean age at best level (s)
         'dqB', 'dqS', 'dqBmS',                             # best-queue change over 1 s
         'dqB25', 'dqS25', 'dqBmS25',                       # best-queue change over 0.25 s
         'nb', 'na', 'aBmS1z', 'lgShB', 'lgShS']            # counts, scale-free large-appearance,
                                                            # large-share of touch queue


class Stream:
    """Two-window rolling sum; trim the wide window, track s1 with its own pointer."""

    __slots__ = ('ts', 'qty', 'i1', 'i2', 's1', 's2', 'w1', 'w2', 'n')

    def __init__(self, w1, w2):
        self.ts = []
        self.qty = []
        self.i1 = 0
        self.i2 = 0
        self.s1 = 0.0
        self.s2 = 0.0
        self.w1 = w1
        self.w2 = w2
        self.n = 0

    def add(self, t, qty):
        self.ts.append(t)
        self.qty.append(qty)
        self.s1 += qty
        self.s2 += qty
        self.n += 1

    def trim(self, now):
        ts = self.ts
        qty = self.qty
        i1 = self.i1
        i2 = self.i2
        n = self.n
        while i2 < n and ts[i2] <= now - self.w2:
            self.s2 -= qty[i2]
            i2 += 1
        while i1 < n and ts[i1] <= now - self.w1:
            self.s1 -= qty[i1]
            i1 += 1
        self.i1 = i1
        self.i2 = i2
        if i2 > 4096:  # periodic compaction
            del ts[:i2]
            del qty[:i2]
            self.i1 -= i2
            self.i2 = 0
            self.n = len(ts)


class Recorder(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.live = {}                      # oid -> [sign, price, qty, first_seen_ts]
        self.ap = {}                        # (sign, large) -> Stream2 appearances near touch
        self.cx = {}                        # (sign, large) -> Stream2 disappears-not-filled near touch
        for s in (1, -1):
            for lg in (0, 1):
                self.ap[(s, lg)] = Stream(1_000_000, 5_000_000)
                self.cx[(s, lg)] = Stream(1_000_000, 5_000_000)
        self.pred_inst = None
        self.s_t = []
        self.s_bq = []
        self.s_aq = []
        self.sp = 0
        self.sp25 = 0
        self.lgB = 0
        self.lgS = 0
        self.rows = []
        self.size_hist = {}
        self.n_cb = 0

    def on_order_book_change(self, snapshot, trades):
        now = snapshot.timestamp_us
        self.n_cb += 1
        filled = set()
        for t in trades:
            if t.maker_owner == 'market':
                filled.add(t.maker_order_id)

        live = self.live
        cur = set()
        b1 = a1 = 0
        bq = aq = bq2 = aq2 = nb = na = 0
        age_sum_b = age_sum_s = 0
        age_nb = age_ns = 0
        lgB = lgS = 0
        new_aps = []

        for side, book in ((1, snapshot.bids), (-1, snapshot.asks)):
            touch = 0
            for o in book:
                if o.owner != 'market':
                    continue
                cur.add(o.order_id)
                if touch == 0:
                    touch = o.price
                near = o.price >= touch - 1 if side == 1 else o.price <= touch + 1
                ent = live.get(o.order_id)
                if ent is None:
                    live[o.order_id] = [side, o.price, o.quantity, now]
                    self.size_hist[o.quantity] = self.size_hist.get(o.quantity, 0) + 1
                    if near:
                        new_aps.append((side, o.quantity))
                else:
                    ent[2] = o.quantity
                if side == 1:
                    if b1 == 0:
                        b1 = o.price
                    if o.price == b1:
                        bq += o.quantity
                        nb += 1
                        age_sum_b += now - ent[3] if ent else 0
                        age_nb += 1
                        if o.quantity >= LARGE:
                            lgB += o.quantity
                    elif o.price == b1 - 1:
                        bq2 += o.quantity
                else:
                    if a1 == 0:
                        a1 = o.price
                    if o.price == a1:
                        aq += o.quantity
                        na += 1
                        age_sum_s += now - ent[3] if ent else 0
                        age_ns += 1
                        if o.quantity >= LARGE:
                            lgS += o.quantity
                    elif o.price == a1 + 1:
                        aq2 += o.quantity

        for side, qty in new_aps:
            lg = 1 if qty >= LARGE else 0
            self.ap[(side, lg)].add(now, qty)

        gone_ids = []
        gone_cx = []
        for oid, ent in live.items():
            if oid in cur:
                continue
            s, price, qty, _fts = ent
            if oid not in filled:
                near = price >= b1 - 1 if s == 1 else price <= a1 + 1
                if near:
                    gone_cx.append((s, qty))
            gone_ids.append(oid)
        for oid in gone_ids:
            del live[oid]
        for s, qty in gone_cx:
            lg = 1 if qty >= LARGE else 0
            self.cx[(s, lg)].add(now, qty)

        for st in list(self.ap.values()) + list(self.cx.values()):
            st.trim(now)

        if b1 == 0 or a1 == 0:
            return
        mid = (a1 + b1) * 0.5
        pred = 0.0
        if self.pred_inst is not None:
            pred, _qi = self.pred_inst._features(now, b1, a1, bq, aq, bq2, aq2, nb, na, trades)

        self.s_t.append(now)
        self.s_bq.append(bq)
        self.s_aq.append(aq)
        sp = self.sp
        sp25 = self.sp25
        n = len(self.s_t)
        while sp + 1 < n and self.s_t[sp + 1] <= now - 1_000_000:
            sp += 1
        while sp25 + 1 < n and self.s_t[sp25 + 1] <= now - 250_000:
            sp25 += 1
        self.sp = sp
        self.sp25 = sp25
        dq_b = bq - self.s_bq[sp]
        dq_s = aq - self.s_aq[sp]
        dq_b25 = bq - self.s_bq[sp25]
        dq_s25 = aq - self.s_aq[sp25]
        if sp > 20000:
            cut = sp
            del self.s_t[:cut]
            del self.s_bq[:cut]
            del self.s_aq[:cut]
            self.sp = 0
            self.sp25 = sp25 - cut

        age_b = age_sum_b / age_nb / 1e6 if age_nb else 0.0
        age_s = age_sum_s / age_ns / 1e6 if age_ns else 0.0

        aB1 = self.ap[(1, 1)].s1
        aB5 = self.ap[(1, 1)].s2
        aS1 = self.ap[(-1, 1)].s1
        aS5 = self.ap[(-1, 1)].s2
        cB1 = self.cx[(1, 1)].s1
        cB5 = self.cx[(1, 1)].s2
        cS1 = self.cx[(-1, 1)].s1
        cS5 = self.cx[(-1, 1)].s2
        tB1 = self.cx[(1, 0)].s1
        tS1 = self.cx[(-1, 0)].s1

        self.rows.append((now, mid, pred,
                          aB1, aS1, aB1 - aS1, aB5, aS5, aB5 - aS5,
                          cB1, cS1, cB1 - cS1, cB5, cS5, cB5 - cS5,
                          tB1, tS1, tB1 - tS1,
                          age_b, age_s, age_b - age_s,
                          dq_b, dq_s, dq_b - dq_s,
                          dq_b25, dq_s25, dq_b25 - dq_s25,
                          nb, na,
                          (aB1 - aS1) / (bq + aq + 100.0),
                          lgB / (bq + 50.0), lgS / (aq + 50.0)))


def main():
    data = sys.argv[1]
    end_s = float(sys.argv[2]) if len(sys.argv) > 2 else 1350.0
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    rec = Recorder()
    rec.pred_inst = load_strategy_from_file('experiments/r2-20261107-191000z-hb8-params/hb5_r2ref.py')
    cfg = SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100,
                           max_potential_position=1000, position_breach_penalty_per_second=10000.)
    eng = ExchangeSimulator(rec, cfg)
    eng.run(Path(data), end_us=int(end_s * 1_000_000))
    import numpy as np
    np.savez_compressed('experiments/r2-20261107-201000z-mbo-order-signals/sweep/mbo_features.npz',
                        rows=np.array(rec.rows, dtype=np.float64))
    analyze(rec)


def analyze(rec):
    import numpy as np
    a = np.array(rec.rows, dtype=float)
    print(f'callbacks={rec.n_cb} rows={len(a)} span={a[0, 0] / 1e6:.1f}-{a[-1, 0] / 1e6:.1f}s')
    ts, mid = a[:, 0], a[:, 1]
    n = len(a)
    j = 0
    fwd = np.full(n, np.nan)
    for i in range(n):
        if j < i:
            j = i
        while j < n and ts[j] < ts[i] + 1_000_000:
            j += 1
        if j < n:
            fwd[i] = mid[j] - mid[i]
    ok = ~np.isnan(fwd)
    p = a[ok, 2]
    f = fwd[ok]
    slope = float(np.polyfit(p, f, 1)[0])
    resid = f - slope * p
    print(f'fwd1s std={f.std():.3f}; slope(pred)={slope:.3f} corr(pred,fwd)={np.corrcoef(p, f)[0, 1]:.4f}')
    print(f'{"feature":10s} {"corr_fwd":>9s} {"corr_resid":>10s} {"std":>9s} {"mean":>10s}')
    for k in range(3, a.shape[1]):
        x = a[ok, k]
        if x.std() == 0:
            continue
        cf = np.corrcoef(x, f)[0, 1]
        cr = np.corrcoef(x, resid)[0, 1]
        print(f'{NAMES[k]:10s} {cf:9.4f} {cr:10.4f} {x.std():9.2f} {x.mean():10.2f}')
    hist = rec.size_hist
    tot = sum(hist.values())
    marks = [50, 75, 90, 95, 99]
    cum = 0
    mi = 0
    for q in sorted(hist):
        cum += hist[q]
        while mi < len(marks) and cum >= tot * marks[mi] / 100:
            print(f'appear-visible order size p{marks[mi]} = {q} lots (n={tot})')
            mi += 1
            if mi >= len(marks):
                break


if __name__ == '__main__':
    main()
