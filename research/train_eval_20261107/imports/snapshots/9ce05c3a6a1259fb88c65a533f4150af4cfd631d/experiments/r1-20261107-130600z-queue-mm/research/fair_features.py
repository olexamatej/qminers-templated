"""Causal fair-value regressions on the market-only replay (train window only).

Samples every 0.25 s of event time; features use data at or before the sample.
Target: mid(t+h) - mid(t). Reports OLS coefficients and R^2 on the two halves of
train separately (stability check) - no validation/test rows are read.
"""
import numpy as np

import os
d = np.load(os.environ.get('QMM_TOP', 'data/qmm-windows/v2_top.npz'))  # output of reconstruct.py
t = d['t']; m = t < 3450
bb, ba, bq, aq, trq, trs = [d[k][m].astype(float) for k in ['bb', 'ba', 'bq', 'aq', 'trq', 'trs']]
t = t[m]
ok = (bb > 0) & (ba > 0)
first = np.argmax(ok) + 1000
mid = (bb + ba) / 2
spr = ba - bb
qi = (bq - aq) / (bq + aq + 1e-9)
flow = np.cumsum(trs * trq)          # cumulative signed taker volume
grid = np.arange(t[first], t[-1] - 31, 0.25)
idx = np.searchsorted(t, grid, side='right') - 1


def at(arr, times):
    return arr[np.searchsorted(t, times, side='right') - 1]


X = {
    'qi_s1': qi[idx] * (spr[idx] == 1),
    'qi3_s1': (qi[idx] ** 3) * (spr[idx] == 1),
    'qi_s2': qi[idx] * (spr[idx] >= 2),
    'qi3_s2': (qi[idx] ** 3) * (spr[idx] >= 2),
    'dmid_1s': mid[idx] - at(mid, grid - 1),
    'dmid_5s': mid[idx] - at(mid, grid - 5),
    'dmid_30s': mid[idx] - at(mid, grid - 30),
    'flow_1s': (flow[idx] - at(flow, grid - 1)) / 100,
    'flow_5s': (flow[idx] - at(flow, grid - 5)) / 100,
    'flow_30s': (flow[idx] - at(flow, grid - 30)) / 100,
    'ema_dev_10s': None,
}
# deviation of mid from a causal 10 s EMA (event-time approximated on the grid)
ema = np.empty(len(grid)); a = 0.25 / 10; e = mid[idx[0]]
for i, v in enumerate(mid[idx]):
    e = e + a * (v - e); ema[i] = e
X['ema_dev_10s'] = mid[idx] - ema
names = list(X)
M = np.c_[np.ones(len(grid)), np.column_stack([X[n] for n in names])]
half = len(grid) // 2
for h in [1, 5, 30]:
    y = at(mid, grid + h) - mid[idx]
    print(f'--- h={h}s  std(y)={y.std():.3f}')
    for lab, sl in [('A', slice(0, half)), ('B', slice(half, None))]:
        coef, *_ = np.linalg.lstsq(M[sl], y[sl], rcond=None)
        r2 = 1 - np.var(y[sl] - M[sl] @ coef) / np.var(y[sl])
        other = slice(half, None) if lab == 'A' else slice(0, half)
        r2o = 1 - np.var(y[other] - M[other] @ coef) / np.var(y[other])
        print(f'  fit {lab}: R2 in={r2:.3f} out={r2o:.3f} ' + ' '.join(f'{n}={c:+.3f}' for n, c in zip(['c'] + names, coef)))
    base = M[:, :5]
    for lab, sl in [('A', slice(0, half))]:
        coef, *_ = np.linalg.lstsq(base[sl], y[sl], rcond=None)
        other = slice(half, None)
        print(f'  qi-only fit A: out-R2={1 - np.var(y[other] - base[other] @ coef) / np.var(y[other]):.3f}')
