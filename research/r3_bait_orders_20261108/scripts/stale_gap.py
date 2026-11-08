"""For each fill of a given class, how long before the fill did the no-us market last have liquidity at or through our
price on our side (i.e. when did our quote become stale)? < 5 ms = no reactive cancel can arrive in time. R3 TRAIN."""
import sys, numpy as np, pandas as pd
d = dict(np.load(sys.argv[1])); u = pd.read_pickle(sys.argv[2]); cls = sys.argv[3] if len(sys.argv) > 3 else 'LIMIT would rest'
Rt = d['R_t']; bb = d['R_bb']; ba = d['R_ba']
x = u[u.passive & u.cls.str.contains(cls, regex=False)].copy()
gaps = []
for r in x.itertuples():
    j = np.searchsorted(Rt, r.t, side='left') - 1   # rows strictly before the fill row
    # we sold (sgn=-1): our ask at price; not stale while market best ask <= price
    lo = max(0, j - 200000)
    seg = ba[lo:j + 1] if r.sgn < 0 else bb[lo:j + 1]
    okm = (seg > 0) & ((seg <= r.price) if r.sgn < 0 else (seg >= r.price))
    k = np.nonzero(okm)[0]
    gaps.append(r.t - Rt[lo + k[-1]] if len(k) else np.nan)
x['stale_ms'] = np.array(gaps) * 1e3
b = pd.cut(x.stale_ms, [-1, 0.001, 1, 5, 10, 50, 250, 1e9])
g = x.groupby(b, observed=True).agg(fills=('lots', 'size'), lots=('lots', 'sum'), pnl1=('m1.0', 'sum'), pnl30=('m30.0', 'sum'))
g['tk/lot@1s'] = (g.pnl1 / g.lots).round(2)
print(g.to_string()); print('share of lots stale < 5 ms: %.2f' % (x[x.stale_ms < 5].lots.sum() / x.lots.sum()))
