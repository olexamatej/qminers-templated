"""Read-only instrumentation of an HB5-family strategy on R2 train WF scored windows (diagnostic, not a benchmark).

The subclass only reads state after/before the parent callbacks; decisions are unchanged. Neutrality is
checked by comparing each window's PnL with the plain (uninstrumented) run of the same file.

Outputs per window: PnL decomposition (fill edge vs mid, inventory mark-to-market, terminal valuation,
penalty), markouts at 0.1/1/5/30 s per lot by fill category, time/episodes at the inventory limit,
turnover, top-of-book presence and order churn.
"""
import json
import sys
from array import array
from pathlib import Path

import numpy as np

from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig

DATA = Path('data/round2.csv')
TRAIN_END = 3_600_000_000
FOLDS = [(1350000041, 1800000032), (1800000032, 2250000024), (2250000024, 2700000016),
         (2700000016, 3150000008), (3150000008, 3600000000)]
HORIZONS = (100_000, 1_000_000, 5_000_000, 30_000_000)


def config():
    return SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100,
                            max_potential_position=1000, position_breach_penalty_per_second=10000.)


def instrumented(path):
    base = type(load_strategy_from_file(path))

    class Instr(base):
        def __init__(self):
            super().__init__()
            self.r_book = array('d')    # t, b1, a1, inv, best bid/ask excl. cancel-sent, best bid/ask incl. cancel-sent
            self.r_fill = array('d')    # t, sign, price, qty, kind, inv_before, pred, b1, a1

        def on_order_book_change(self, snapshot, trades):
            super().on_order_book_change(snapshot, trades)
            ob = oa = pb = pa = 0
            for o in self.orders.values():
                if o[4] == 8 or o[4] == 9:
                    continue
                if o[0] > 0:
                    if o[1] > pb:
                        pb = o[1]
                    if o[3] != 2 and o[1] > ob:
                        ob = o[1]
                else:
                    if pa == 0 or o[1] < pa:
                        pa = o[1]
                    if o[3] != 2 and (oa == 0 or o[1] < oa):
                        oa = o[1]
            self.r_book.extend((snapshot.timestamp_us, self.b1, self.a1, self.inv, ob, oa, pb, pa))

        def on_private_order_update(self, event):
            o = self.orders.get(event.order_id)
            if o is not None and event.filled_quantity and event.fill_price is not None:
                self.r_fill.extend((event.timestamp_us, o[0], event.fill_price, event.filled_quantity,
                                    o[4], self.inv, self.pred, self.b1, self.a1))
            super().on_private_order_update(event)

    return Instr


def run_window(path, lo, hi):
    assert hi <= TRAIN_END
    s = instrumented(path)()
    sim = ExchangeSimulator(s, config())
    r = sim.run(DATA, start_us=lo, end_us=hi)
    plain = ExchangeSimulator(load_strategy_from_file(path), config()).run(DATA, start_us=lo, end_us=hi)
    return s, r, plain


def analyse(s, r, plain, lo, hi):
    book = np.frombuffer(s.r_book, dtype=np.float64).reshape(-1, 8)[:, :6]
    fills = np.frombuffer(s.r_fill, dtype=np.float64).reshape(-1, 9)
    t, b1, a1, inv, ob, oa = book.T
    ok = (b1 > 0) & (a1 > b1)
    t, b1, a1, inv, ob, oa = (x[ok] for x in (t, b1, a1, inv, ob, oa))
    mid = (b1 + a1) / 2
    out = {'window': [lo, hi], 'pnl': r.pnl, 'plain_pnl': plain.pnl, 'neutral': r.model_dump() == plain.model_dump(),
           'fills_orders': r.fills, 'volume': r.traded_volume, 'penalty': r.breach_penalty,
           'match_events': int(len(fills))}
    ft, fs, fp, fq, fk, finv, fpred, fb, fa = fills.T
    fmid = (fb + fa) / 2
    edge = float(np.sum(fs * fq * (fmid - fp)))
    # inventory MTM on callback mids; inventory after each callback holds until the next mid
    mtm = float(np.sum(inv[:-1] * np.diff(mid)))
    # fills between the last callback and the end change inventory without a later mid: residual term
    final_inv = r.inventory
    resid = r.pnl + r.breach_penalty - edge - mtm
    out['decomp'] = {'edge_at_fill_vs_mid': edge, 'inventory_mtm': mtm,
                     'terminal_and_residual': resid, 'penalty': -r.breach_penalty,
                     'final_inventory': final_inv, 'final_mid': float(mid[-1]), 'mark_price': r.mark_price}
    # markouts per lot
    cats = {
        'passive_increase': (fk < 8) & (fs * finv >= 0),
        'passive_reduce': (fk < 8) & (fs * finv < 0),
        'passive_at_touch': (fk == 0),
        'passive_improve': (fk == 1),
        'passive_behind': (fk < 0),
        'take': fk == 8,
        'unwind': fk == 9,
    }
    idx_h = {h: np.minimum(np.searchsorted(t, ft + h, side='right') - 1, len(t) - 1) for h in HORIZONS}
    mk = {}
    for name, m in cats.items():
        q = fq[m]
        row = {'n': int(m.sum()), 'lots': int(q.sum())}
        if q.sum():
            row['edge0'] = float(np.sum(fs[m] * q * (fmid[m] - fp[m])) / q.sum())
            for h, ix in idx_h.items():
                row[f'mo_{h // 1000}ms'] = float(np.sum(fs[m] * q * (mid[ix[m]] - fp[m])) / q.sum())
        mk[name] = row
    out['markouts_per_lot'] = mk
    # inventory limit time / episodes, time-weighted
    dt = np.diff(np.r_[t, hi])
    total = dt.sum()
    a = np.abs(inv)
    out['time_frac'] = {'abs_ge_100': float(dt[a >= 100].sum() / total), 'abs_ge_90': float(dt[a >= 90].sum() / total),
                        'abs_le_20': float(dt[a <= 20].sum() / total), 'long': float(dt[inv > 0].sum() / total),
                        'short': float(dt[inv < 0].sum() / total)}
    at = a >= 100
    edges = np.flatnonzero(np.diff(np.r_[0, at.astype(int), 0]))
    starts, ends = edges[::2], edges[1::2]
    durs = (np.r_[t, hi][ends] - t[starts]) / 1e6
    out['limit_episodes'] = {'count': int(len(durs)), 'median_s': float(np.median(durs)) if len(durs) else 0,
                             'p90_s': float(np.quantile(durs, .9)) if len(durs) else 0,
                             'max_s': float(durs.max()) if len(durs) else 0}
    # sign flips of the side at limit: how often we go from +100 to -100 territory
    sgn = np.sign(inv)
    nz = sgn[sgn != 0]
    out['inventory_sign_flips'] = int(np.sum(nz[1:] != nz[:-1]))
    out['mean_abs_inv'] = float(np.sum(a * dt) / total)
    out['turnover_lots_per_s'] = float(r.traded_volume / (total / 1e6))
    # top-of-book presence (time-weighted), our best quote at or better than the market touch
    out['tob_presence'] = {'bid': float(dt[(ob >= b1) & (ob > 0)].sum() / total),
                           'ask': float(dt[(oa <= a1) & (oa > 0)].sum() / total),
                           'any_bid': float(dt[ob > 0].sum() / total), 'any_ask': float(dt[oa > 0].sum() / total)}
    out['market'] = {'mid_change_ticks': float(mid[-1] - mid[0]), 'mid_range': float(mid.max() - mid.min()),
                     'spread1_frac': float(dt[(a1 - b1) == 1].sum() / total),
                     'abs_1s_move_mean': float(np.mean(np.abs(mid[idx_h[1_000_000][:0]]))) if False else None}
    st = s.stats()
    out['churn'] = {k: st.get(k) for k in ('sent', 'cancels', 'takes', 'take_vol', 'unwinds')}
    return out


if __name__ == '__main__':
    path = sys.argv[1]
    sel = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else range(1, 6)
    res = []
    for k in sel:
        lo, hi = FOLDS[k - 1]
        s, r, plain = run_window(path, lo, hi)
        row = analyse(s, r, plain, lo, hi)
        row['fold'] = k
        res.append(row)
    print(json.dumps({'strategy': path, 'folds': res}, indent=1))
