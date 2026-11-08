"""Residual information of candidate features after C003's own forecast.

uv run python research/lit_features_20261108/scripts/resid.py <lit.npz> [horizon_ms ...]

Label: mid(t + 5 ms + h) - mid(t + 5 ms). Residual: label minus an OLS fit on (pred, fv_signal, 1) fitted on
the first half of train (< 1800 s) and applied to both halves. Prints the residual correlation of every feature
per half, overall and in the volatile regime. Kill rule (R3 lessons): |corr| < 0.05 in either half.
"""
import sys

import numpy as np

d = np.load(sys.argv[1])
t, mid = d['t'], d['mid']
rows, names = d['rows'], list(d['names'])
hs = [int(x) for x in sys.argv[2:]] or [250, 1000]
rt = rows[:, 0].astype(np.int64)
regime, pred, fv = rows[:, 3], rows[:, 5], rows[:, 6]
F = rows[:, 7:]


def mid_at(q):
    i = np.searchsorted(t, q, side='right') - 1
    return mid[np.clip(i, 0, len(mid) - 1)]


h1 = rt < 1_800_000_000
for h in hs:
    y = mid_at(rt + 5000 + h * 1000) - mid_at(rt + 5000)
    ok = rt + 5000 + h * 1000 < 3_600_000_000
    X = np.c_[pred, fv, np.ones_like(pred)]
    beta = np.linalg.lstsq(X[ok & h1], y[ok & h1], rcond=None)[0]
    res = y - X @ beta
    base_corr = [np.corrcoef(X[m, 0] + X[m, 1] * beta[1] / beta[0], y[m])[0, 1] for m in (ok & h1, ok & ~h1)]
    print(f'h={h} ms  n={ok.sum()}  beta pred {beta[0]:.3f} fv {beta[1]:.3f}  base corr H1 {base_corr[0]:.3f} H2 {base_corr[1]:.3f}')
    print(f'  {"feature":10s} {"H1":>7s} {"H2":>7s} {"vol H1":>7s} {"vol H2":>7s} {"raw":>7s}')
    for j, n in enumerate(names):
        f = F[:, j]
        cs = []
        for m in (ok & h1, ok & ~h1, ok & h1 & (regime == 1), ok & ~h1 & (regime == 1)):
            cs.append(np.corrcoef(f[m], res[m])[0, 1] if f[m].std() > 0 else 0.0)
        raw = np.corrcoef(f[ok], y[ok])[0, 1]
        flag = '  <-' if min(abs(cs[0]), abs(cs[1])) >= 0.05 and np.sign(cs[0]) == np.sign(cs[1]) else ''
        print(f'  {n:10s} ' + ' '.join(f'{c:+7.3f}' for c in cs) + f' {raw:+7.3f}{flag}')
