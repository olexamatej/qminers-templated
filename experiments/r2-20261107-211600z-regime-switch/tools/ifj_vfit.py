"""Fit a volatile-state (gated) take forecast on IFJ's own recorded features; early/late out-of-sample check.

usage: ifj_vfit.py <ifj_strategy.py> <ifj_rec.npy> <hb25_cache_dir> <out.json> [--h-us 500000] [--gate-win-us 2000000]
Target: market-mid change from t+5 ms to t+5 ms+H. Gate: trailing realised RMS over gate-win > 1.5 (IFJ VG gate).
Take-edge rule mirrors IFJ while gated: |pred| > spread/2 + 0.1, spread <= 2; edge = sign*y(1 s) - spread/2.
"""
import argparse
import json

import numpy as np

from simulator.main import load_strategy_from_file

ap = argparse.ArgumentParser()
ap.add_argument('strategy')
ap.add_argument('rec')
ap.add_argument('cache')
ap.add_argument('out')
ap.add_argument('--h-us', type=int, default=500_000)
ap.add_argument('--gate-win-us', type=int, default=2_000_000)
a = ap.parse_args()
s = load_strategy_from_file(a.strategy)
R = np.load(a.rec)
z = np.load(a.cache + '/labels.npz')
d = np.load(a.cache + '/market.npy', mmap_mode='r')
ts = z['ts']
mid = (d[:, 1] + d[:, 2]) * .5
t = R[:, 0]
sp = R[:, 2]
X = R[:, 5:]
p0 = np.clip(s.INTERCEPT + X @ np.array(s.COEF), -6, 6)
j = np.searchsorted(ts, t, 'right') - 1
dm = np.r_[0., np.diff(mid)]
cs = np.cumsum(dm * dm)
lo = np.maximum(np.searchsorted(ts, t - a.gate_win_us, 'right') - 1, 0)
gate = np.sqrt((cs[j] - cs[lo]) * 1e6 / a.gate_win_us) > 1.5


def fut(h):
    return mid[np.searchsorted(ts, t + 5000 + h, 'right') - 1] - mid[np.searchsorted(ts, t + 5000, 'right') - 1]


y = fut(a.h_us)
y1 = fut(1_000_000)
ok = t < ts[-1] - 2_000_000
early = t < 3e9


def fit(m):
    A = np.column_stack([np.ones(m.sum()), X[m]])
    b, *_ = np.linalg.lstsq(A, y[m], rcond=None)
    return b


def edge(p, m, margin=0.1):
    k = m & (sp <= 2) & (np.abs(p) > sp / 2 + margin)
    return float(np.mean(np.sign(p[k]) * y1[k] - sp[k] / 2)), int(k.sum()), float(np.sum(np.sign(p[k]) * y1[k] - sp[k] / 2))


res = {}
for lbl, tr, te in (('E->L', early, ~early), ('L->E', ~early, early)):
    bg = fit(ok & tr & gate)
    pv = np.clip(bg[0] + X @ bg[1:], -6, 6)
    mt = ok & te & gate
    res[lbl] = {'parent': edge(p0, mt), 'gated_fit': edge(pv, mt),
                'corr_parent': float(np.corrcoef(p0[mt], y1[mt])[0, 1]), 'corr_gated': float(np.corrcoef(pv[mt], y1[mt])[0, 1])}
    print(lbl, 'parent edge/n/sum', np.round(res[lbl]['parent'], 2), ' gated-fit', np.round(res[lbl]['gated_fit'], 2),
          ' corr', round(res[lbl]['corr_parent'], 3), round(res[lbl]['corr_gated'], 3))
b = fit(ok & gate)
res['full_gated_fit'] = {'intercept': float(b[0]), 'coef': b[1:].tolist(), 'h_us': a.h_us, 'rows': int((ok & gate).sum())}
json.dump(res, open(a.out, 'w'), indent=1)
