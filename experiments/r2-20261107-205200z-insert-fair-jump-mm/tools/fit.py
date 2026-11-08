"""OLS fit of the strategy forecast on recorded features. usage: fit.py <rec.npz> <fit_end_s> [H ...]"""
import sys, json
import numpy as np
z = np.load(sys.argv[1]); rec = z['rec']; mids = z['mid']; names = list(z['names'])
fit_end = float(sys.argv[2]) * 1e6
Hs = [float(h) for h in sys.argv[3:]] or [0.25, 0.5, 1.0]
t = rec[:, 0]; mid = rec[:, 1]
F = names[5:]
X = rec[:, 5:]
mt, mv = mids[:, 0], mids[:, 1]
def mid_at(ts):
    k = np.searchsorted(mt, ts, side='right') - 1
    return mv[np.clip(k, 0, len(mv) - 1)]
out = {}
for H in Hs:
    y = mid_at(t + H * 1e6) - mid
    tr = (t >= 60e6) & (t + H * 1e6 < fit_end)
    segs = {'wf[1350,3600)': (t >= 1350e6) & (t + H * 1e6 < 3600e6), 'late[3600,6000)': (t >= 3600e6) & (t + H * 1e6 < 5999e6)}
    res = {}
    for label, cols in (('all', list(range(len(F)))), ('no_insert', [i for i, n in enumerate(F) if not n.startswith('i')])):
        A = np.column_stack([X[:, cols], np.ones(len(t))])
        beta = np.linalg.lstsq(A[tr], y[tr], rcond=None)[0]
        pred = A @ beta
        r = {'n_fit': int(tr.sum())}
        for nm, m in [('fit', tr)] + list(segs.items()):
            r[nm] = {'corr': round(float(np.corrcoef(pred[m], y[m])[0, 1]), 4),
                     'r2': round(float(1 - np.var(y[m] - pred[m]) / np.var(y[m])), 4),
                     'slope': round(float(np.polyfit(pred[m], y[m], 1)[0]), 3)}
            # economics: mean y when pred beyond thresholds
            for th in (0.75, 1.0, 1.5):
                mm = m & (np.abs(pred) > th)
                r[nm][f'n|p|>{th}'] = int(mm.sum())
                r[nm][f'edge|p|>{th}'] = round(float(np.mean(np.sign(pred[mm]) * y[mm])), 3) if mm.any() else None
        if label == 'all':
            r['coef'] = dict(zip([F[i] for i in cols] + ['intercept'], [float(b) for b in beta]))
        res[label] = r
    out[H] = res
    print(f'=== H={H}')
    for label, r in res.items():
        print('  ', label, {k: v for k, v in r.items() if k != 'coef'})
json.dump(out, open(sys.argv[1].replace('.npz', '_fit.json'), 'w'), indent=1)
