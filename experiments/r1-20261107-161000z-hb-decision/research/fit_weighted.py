"""LOFO refits of the v3 1 s forecast with decision-focused weights / losses.

    uv run python <this> NAME SCHEME [NAME SCHEME ...]

Same 28 features, label, folds and purge as the parent's cv_fit_v3.py (y demeaned on the training
rows, so the intercept carries no training-period drift). SCHEME:
  sp1            fit on spread-1 rows only (the step-back decision is made at spread 1)
  band:C:W       weight exp(-((|p0| - C) / W)^2) + floor 0.05, p0 = parent LOFO v3 forecast
  clip:L         label clipped to [-L, L] (robust to sweeps)
  huber:L        IRLS Huber loss with threshold L
Writes cv/NAME_cv_f{k}.json ({'coef', 'intercept'}), prints OOS R² (all rows / band rows).
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dec_data import lofo_masks, load  # noqa: E402

HERE = Path(__file__).resolve().parent
H = 1_000_000


def wls(X, y, w):
    sw = np.sqrt(w)
    yd = y - np.average(y, weights=w)
    return np.linalg.lstsq(X * sw[:, None], yd * sw, rcond=None)[0]


def main():
    d = load()
    for name, scheme in zip(sys.argv[1::2], sys.argv[2::2]):
        fit(d, name, scheme)


def fit(d, name, scheme):
    ts, y, valid, p0 = d['ts'], d['y1'].copy(), d['valid'], d['pred']
    X = np.column_stack([np.ones(len(ts)), d['X']])
    kind, *args = scheme.split(':')
    w = np.ones(len(ts))
    rows = valid.copy()
    if kind == 'sp1':
        rows &= d['sp'] == 1
    elif kind == 'band':
        c, wd = float(args[0]), float(args[1])
        w = np.exp(-((np.abs(p0) - c) / wd) ** 2) + 0.05
    elif kind == 'clip':
        y = np.clip(y, -float(args[0]), float(args[0]))
    band = (np.abs(p0) > 0.4) & (np.abs(p0) < 1.0)
    out = []
    for k, tr, te in lofo_masks(ts, H):
        tr &= rows
        te &= valid
        beta = wls(X[tr], y[tr], w[tr])
        if kind == 'huber':
            L = float(args[0])
            for _ in range(4):
                r = y[tr] - np.average(y[tr], weights=w[tr]) - X[tr] @ beta
                wh = np.where(np.abs(r) <= L, 1.0, L / np.abs(r))
                beta = wls(X[tr], y[tr], w[tr] * wh)
        p = X[te] @ beta
        yt = d['y1'][te]
        r2 = 1 - ((yt - yt.mean() - p) ** 2).mean() / yt.var()
        bt = band[te]
        r2b = 1 - ((yt[bt] - yt.mean() - p[bt]) ** 2).mean() / ((yt[bt] - yt.mean()) ** 2).mean()
        out.append((r2, r2b, p.std()))
        json.dump({'feats': 'v3', 'scheme': scheme, 'intercept': float(beta[0]),
                   'coef': [float(b) for b in beta[1:]], 'excluded_fold': k, 'oos_r2': float(r2)},
                  open(HERE / 'cv' / f'{name}_cv_f{k}.json', 'w'))
    o = np.array(out)
    print(f'{name} {scheme}: r2={o[:, 0].mean():.4f} r2_band={o[:, 1].mean():.4f} pred_std={o[:, 2].mean():.3f}')


if __name__ == '__main__':
    main()
