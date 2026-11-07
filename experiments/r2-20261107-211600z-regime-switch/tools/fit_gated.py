"""HB25 features over the full tape; compare all-rows vs gated-rows OLS fits for take edge in the gated state.

usage: fit_gated.py <data.csv> <cache_dir> [--gate-win-us 10000000] [--gate-th 1.5]
Gate mask = causal trailing realised RMS of market-mid changes over gate-win > gate-th (the strategy's VG gate).
Reports early->late and late->early (split at 3000 s) out-of-sample take edge: mean sign(pred)*y - half spread
over rows with |pred| > threshold and spread 1 (where takes are allowed), plus the gated fit on the whole tape.
"""
import argparse
import json
from pathlib import Path

import numpy as np

from experiment_tools import hb25

ap = argparse.ArgumentParser()
ap.add_argument('data')
ap.add_argument('cache')
ap.add_argument('--gate-win-us', type=int, default=10_000_000)
ap.add_argument('--gate-th', type=float, default=1.5)
ap.add_argument('--out', default=None)
a = ap.parse_args()
cache = Path(a.cache)
if not (cache / 'features.npy').exists():
    hb25.prepare(Path(a.data), cache, 6_000_000_000)
x = np.load(cache / 'features.npy', mmap_mode='r')
z = np.load(cache / 'labels.npz')
d = np.load(cache / 'market.npy', mmap_mode='r')
ts = z['ts']
mid = (d[:, 1] + d[:, 2]) * .5
spread = d[:, 2] - d[:, 1]
dm = np.r_[0., np.diff(mid)]
cs = np.cumsum(dm * dm)
lo = np.maximum(np.searchsorted(ts, ts - a.gate_win_us, side='right') - 1, 0)
rv = np.sqrt((cs - cs[lo]) * 1e6 / a.gate_win_us)
gate = rv > a.gate_th
y = z['y']
ok = z['label_available'] & np.isfinite(x[:, 1]) & (spread > 0)
early = ts < 3_000_000_000


def fit(mask):
    yy = y[mask]
    beta, *_ = np.linalg.lstsq(x[mask], yy - yy.mean(), rcond=None)
    return beta


def edge(beta, mask, ths=(0.6, 0.85, 1.2)):
    p = x[mask] @ beta
    yy = y[mask]
    s1 = spread[mask] == 1
    out = {'corr': float(np.corrcoef(p, yy)[0, 1])}
    for th in ths:
        m = s1 & (np.abs(p) > th)
        out[f'edge@{th}'] = float(np.mean(np.sign(p[m]) * yy[m]) - 0.5) if m.any() else None
        out[f'n@{th}'] = int(m.sum())
    return out


res = {}
for tr_lbl, tr, te in (('E->L', early, ~early), ('L->E', ~early, early)):
    b_all = fit(ok & tr)
    b_g = fit(ok & tr & gate)
    res[tr_lbl] = {'all_rows_fit': edge(b_all, ok & te & gate), 'gated_fit': edge(b_g, ok & te & gate),
                   'all_rows_fit_on_calm': edge(b_all, ok & te & ~gate), 'gated_fit_on_calm': edge(b_g, ok & te & ~gate)}
b_full_g = fit(ok & gate)
b_full = fit(ok)
res['full_gated_fit'] = {'intercept': float(b_full_g[0]), 'coef': b_full_g[1:].tolist(), 'rows': int((ok & gate).sum())}
res['full_all_fit'] = {'intercept': float(b_full[0]), 'coef': b_full[1:].tolist(), 'rows': int(ok.sum())}
for k in ('E->L', 'L->E'):
    for m, v in res[k].items():
        print(k, f'{m:22s}', ' '.join(f'{kk}={vv:+.3f}' if isinstance(vv, float) else f'{kk}={vv}' for kk, vv in v.items()))
print('gated rows', int((ok & gate).sum()), 'of', int(ok.sum()))
if a.out:
    Path(a.out).write_text(json.dumps(res, indent=1))
