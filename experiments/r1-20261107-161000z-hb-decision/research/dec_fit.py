"""Fit LOFO per-side models of the counterfactual touch-vs-back advantage and score them as decisions.

    uv run python <this> [--lam 0.4] [--T 2] [--h 1] [--write NAME] [--extra dep,lnb]

D_side = (V(touch) - V(one back)) - lam * (occupancy(touch) - occupancy(one back)) per callback,
from cf_values.py (marginal-order counterfactual; occupancy = seconds until fill, re-target or T).
lam is the opportunity cost of a quote slot per lot-second (HB3 earns ~0.25-0.5 per lot-second).

Offline decision score (spread-1 rows, both sides): sum of D over rows where a rule quotes the
touch, per row, versus HB3's rule (touch iff adj(qi) + K p + K3 p^3 >= EDGE_RED - 0.5 for a buy,
mirrored for a sell) and versus the best single pred threshold. --write stores per-fold
coefficients as strategy params (COEF_DB/INT_DB, COEF_DA/INT_DA) in cv/NAME_cv_f{k}.json.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cf_values import cancel_index, values  # noqa: E402
from dec_data import lofo_masks, load  # noqa: E402

HERE = Path(__file__).resolve().parent


def adj_qmm(qi, sp):
    return np.where(sp == 1, 0.096 * qi + 0.296 * qi ** 3, 0.521 * qi - 0.222 * qi ** 3)


def advantage(d, lam, T, h):
    ts = d['ts']
    n = len(ts)
    ci = cancel_index(d)
    v = values(d, T, h, cidx=ci)
    out = {}
    for name, c in (('b', ci[0]), ('a', ci[1])):
        tcan = np.where(c < n, ts[np.minimum(c, n - 1)] - ts - 5000, 10 ** 12)
        occ = []
        for off in (0, 1):
            dl = d[f'delay_{name}{off}']
            dl = np.where(dl < 0, 10 ** 12, dl)
            occ.append(np.minimum(np.minimum(dl, tcan), T) / 1e6)
        out[name] = v[f'{name}0'] - v[f'{name}1'] - lam * (occ[0] - occ[1])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--lam', type=float, default=0.4)
    ap.add_argument('--T', type=float, default=2.0)
    ap.add_argument('--h', type=float, default=1.0)
    ap.add_argument('--extra', default='')
    ap.add_argument('--write', default='')
    ap.add_argument('--orth', action='store_true')
    ap.add_argument('--K', type=float, default=0.4)
    ap.add_argument('--K3', type=float, default=0.4)
    a = ap.parse_args()
    d = load()
    T, h = int(a.T * 1e6), int(a.h * 1e6)
    D = advantage(d, a.lam, T, h)
    ts, sp, p = d['ts'], d['sp'], d['pred']
    qi = d['X'][:, 0]
    s = adj_qmm(qi, sp) + a.K * p + a.K3 * p ** 3
    sp1 = sp == 1
    extra = [e for e in a.extra.split(',') if e]
    X = np.column_stack([np.ones(len(ts)), d['X'], p, p ** 3] + [d['F'][e] for e in extra])
    valid = sp1 & (ts + 5000 + T + h <= ts[-1])
    hb3 = {'b': s >= 0.1 - 0.5, 'a': s <= 0.5 - 0.1}
    res = {'hb3': 0.0, 'model': 0.0, 'oracle': 0.0, 'all_touch': 0.0}
    folds = []
    for k, tr, te in lofo_masks(ts, T + h):
        fk = {}
        tr &= valid
        te &= valid
        for side in ('b', 'a'):
            y = D[side]
            beta = np.linalg.lstsq(X[tr], y[tr], rcond=None)[0]
            dh = X[te] @ beta
            if a.orth:
                # keep only the part not explained by (1, pred, pred^3): additive term carries new info only
                cols = [0, 29, 30]
                g = np.linalg.lstsq(X[tr][:, cols], y[tr], rcond=None)[0]
                beta = beta.copy()
                beta[cols] -= g
            yt = y[te]
            fk[side] = beta
            res['hb3'] += yt[hb3[side][te]].sum()
            res['model'] += yt[dh > 0].sum()
            res['oracle'] += yt[yt > 0].sum()
            res['all_touch'] += yt.sum()
            r2 = 1 - ((yt - dh) ** 2).mean() / yt.var()
            print(f'fold {k} {side}: r2={r2:.4f} hb3={yt[hb3[side][te]].mean() * hb3[side][te].mean():+.4f} '
                  f'model={yt[dh > 0].sum() / len(yt):+.4f} touch_rate hb3={hb3[side][te].mean():.3f} '
                  f'model={(dh > 0).mean():.3f}', flush=True)
        folds.append(fk)
    nrow = valid.sum()
    print({k: round(v / nrow, 5) for k, v in res.items()})
    # best single threshold on the HB3 decision variable (in-sample, upper bound for re-tuning edges)
    for th in (-0.6, -0.5, -0.4, -0.3, -0.2, -0.1):
        tot = D['b'][valid & (s >= th)].sum() + D['a'][valid & (s <= -th)].sum()
        print(f'  s-threshold {th:+.1f}: {tot / nrow:+.5f}')
    if a.write:
        names = ['qi', 'x'] if False else None
        for k, fk in enumerate(folds):
            json.dump({'label': vars(a), 'params': {
                'COEF_DB': [float(b) for b in fk['b'][1:]], 'INT_DB': float(fk['b'][0]),
                'COEF_DA': [float(b) for b in fk['a'][1:]], 'INT_DA': float(fk['a'][0]),
                'DEC_EXTRA': extra}}, open(HERE / 'cv' / f'{a.write}_cv_f{k}.json', 'w'))


if __name__ == '__main__':
    main()
