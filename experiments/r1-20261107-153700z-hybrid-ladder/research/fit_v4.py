"""Fit the v4 forecast (HB3's 28 features + EXTRA) per leave-one-fold-out split and on all events.

    uv run python <this> logs/hladder/tape_rich.npz
Writes cv/v4_coef_cv_f{k}.json and cv/v4_coef_all.json next to this file.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from feat_search import BASE, FOLD, H, PURGE, build  # noqa: E402

EXTRA = ['ageimb', 'dep', 'lnb', 'ni3c']   # strategy order; argv[2] (e.g. dep+lnb) fits a subset, others get 0
USE = sys.argv[2].split('+') if len(sys.argv) > 2 else EXTRA
NAME = 'v4' if len(sys.argv) <= 2 else 'v4_' + '_'.join(USE)
OUT = Path(__file__).resolve().parent / 'cv'
ts, y, valid, F = build(sys.argv[1])
feats = BASE + [k for k in EXTRA if k in USE]
X = np.column_stack([np.ones(len(ts))] + [F[k] for k in feats])


def fit(mask):
    b = np.linalg.lstsq(X[mask], (y - y[mask].mean())[mask], rcond=None)[0]
    full = list(b[:29])
    it = iter(b[29:])
    full += [next(it) if k in USE else 0.0 for k in EXTRA]
    return np.array(full)


for k in range(5):
    lo, hi = k * FOLD, (k + 1) * FOLD
    tr = valid & ((ts + 5000 + H < lo - PURGE) | (ts >= hi + PURGE))
    te = valid & (ts >= lo) & (ts < hi)
    b = fit(tr)
    p = X[te] @ b[[0] + [1 + i for i, k in enumerate(BASE + EXTRA) if k in feats]]
    r2 = 1 - ((y[te] - y[te].mean() - p) ** 2).mean() / y[te].var()
    (OUT / f'{NAME}_coef_cv_f{k}.json').write_text(json.dumps(
        {'feats': BASE + EXTRA, 'intercept': float(b[0]), 'coef': [float(v) for v in b[1:]], 'excluded_fold': k,
         'purge_us': PURGE, 'horizon_us': H, 'oos_r2': float(r2)}, indent=1))
    print(k, round(float(r2), 4))
b = fit(valid)
(OUT / f'{NAME}_coef_all.json').write_text(json.dumps(
    {'feats': BASE + EXTRA, 'intercept': float(b[0]), 'coef': [float(v) for v in b[1:]], 'fit': 'all public events',
     'horizon_us': H}, indent=1))
print('all', np.round(b, 6).tolist())
