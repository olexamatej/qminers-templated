"""Counterfactual quote values per side and offset from cf_label.py delays.

value(side, off) = markout of the marginal fill (mid(fill + h) - P for a buy, P - mid(fill + h) for
a sell) if it fills within T and before the quote would be re-targeted (the touch moves away from
it: bid rises above the decision bid for a buy, ask falls below the decision ask for a sell), else 0.
Run directly to print value curves against HB3's decision variable.
"""
import sys

import numpy as np

sys.path.insert(0, __file__.rsplit('/', 1)[0])
from cf_label import first_above  # noqa: E402
from dec_data import load  # noqa: E402


def cancel_index(d):
    """Index of the first callback at/after landing where the touch moved away (len if never)."""
    ts = d['ts']
    j0 = np.searchsorted(ts, ts + 5000, side='left')
    cb = first_above(d['bid'], j0, d['bid'])
    ca = first_above(-d['ask'], j0, -d['ask'])
    return cb, ca


def values(d, T=1_000_000, h=1_000_000, cancel=True, cidx=None):
    ts, mid = d['ts'], d['mid']
    n = len(ts)
    if cancel and cidx is None:
        cidx = cancel_index(d)
    out = {}
    for name, sgn, touch, ci in (('b', 1, d['bid'], cidx[0] if cancel else None),
                                 ('a', -1, d['ask'], cidx[1] if cancel else None)):
        tcan = np.where(ci < n, ts[np.minimum(ci, n - 1)], np.iinfo(np.int64).max) if cancel else None
        for off in (0, 1, 2):
            dl = d[f'delay_{name}{off}']
            tf = ts + 5000 + dl
            ok = (dl >= 0) & (dl <= T)
            if cancel:
                ok &= tf < tcan
            P = touch - sgn * off
            e = np.searchsorted(ts, tf + h, side='right') - 1
            mk = sgn * (mid[np.minimum(e, n - 1)] - P)
            ok &= tf + h <= ts[-1]
            out[f'{name}{off}'] = np.where(ok, mk, 0.0)
            out[f'f{name}{off}'] = ok
    return out


def main():
    d = load()
    sp1 = d['sp'] == 1
    p = d['pred']
    for T, h in ((1_000_000, 1_000_000), (2_000_000, 1_000_000), (5_000_000, 1_000_000), (2_000_000, 5_000_000)):
        v = values(d, T, h)
        print(f'--- T={T/1e6}s h={h/1e6}s; spread-1 rows; buy side by pred bins (sell side mirrored)')
        print('pred_bin    n      P(f0)  V0     P(f1)  V1     V2     D01')
        bins = [-9, -1.5, -1.0, -0.8, -0.6, -0.4, -0.2, 0, 0.2, 0.4, 0.8, 9]
        for lo, hi in zip(bins[:-1], bins[1:]):
            mb = sp1 & (p >= lo) & (p < hi)
            ma = sp1 & (-p >= lo) & (-p < hi)
            n = mb.sum() + ma.sum()
            def m(key):
                return (v[f'b{key}'][mb].sum() + v[f'a{key}'][ma].sum()) / n
            f0 = (v['fb0'][mb].sum() + v['fa0'][ma].sum()) / n
            f1 = (v['fb1'][mb].sum() + v['fa1'][ma].sum()) / n
            print(f'[{lo:5.1f},{hi:4.1f}) {n:8d} {f0:.3f} {m(0):+.3f} {f1:.3f} {m(1):+.3f} {m(2):+.3f} {m(0)-m(1):+.3f}')


if __name__ == '__main__':
    main()
