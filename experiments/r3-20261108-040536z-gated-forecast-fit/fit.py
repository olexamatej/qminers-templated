"""Offline study: gated-only prefix fits of the gated take forecast vs C003's t_pred.

    uv run python experiments/r3-20261108-040536z-gated-forecast-fit/fit.py [--npz logs/gated_forecast/r3_train_gated.npz]

Fit: ridge on gated samples with t < 1350 s (available before the first scored fold), labels
y_H = mid(t + 5 ms + H) - mid(t + 5 ms), market-only mid; label windows that reach 1350 s are
purged from the fit. Evaluation on [1350, 3600) in the five walk-forward validation blocks:
Pearson correlation with y_1s and y_H, and an always-in flip proxy that mirrors C003's gated engine
(spread 1, |f| > th flips to +-100 at the touch, 50 ms cooldown, carry p * dmid, start inventory =
logged C003 inventory at the start of each gated segment). The proxy ignores impact, partial fills,
the calm policy and pending orders; it ranks forecasts, it is not PnL.
"""

import argparse
import json

import numpy as np

FIT_END = 1350.0
BLOCKS = [(1350 + 450 * k, 1800 + 450 * k) for k in range(5)]
LAT = 5_000


def load(path):
    z = np.load(path)
    cols = [str(c) for c in z['cols']]
    return z['rows'], cols, z['cb_t'], z['cb_mid']


def mid_at(cb_t, cb_mid, t):
    i = np.searchsorted(cb_t, t, side='right') - 1
    return cb_mid[np.clip(i, 0, len(cb_mid) - 1)]


def ridge(X, y, lam):
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1
    Z = (X - mu) / sd
    A = Z.T @ Z + lam * len(y) * np.eye(Z.shape[1])
    w = np.linalg.solve(A, Z.T @ (y - y.mean()))
    coef = w / sd
    return coef, y.mean() - mu @ coef


def proxy(t, spread, inv, f, mid, th, cool=50_000, gap=200_000):
    pnl = 0.0
    lots = 0
    p = 0
    last_take = -10**18
    for k in range(len(t)):
        if k == 0 or t[k] - t[k - 1] > gap:
            if k:
                pass  # segment ends; inventory is handed back to the calm policy (carry stops)
            p = inv[k]
            last_take = -10**18
        else:
            pnl += p * (mid[k] - mid[k - 1])
        if spread[k] == 1 and t[k] - last_take >= cool:
            if f[k] > th and p < 100:
                q = 100 - p
                pnl -= 0.5 * q
                lots += q
                p = 100
                last_take = t[k]
            elif f[k] < -th and p > -100:
                q = p + 100
                pnl -= 0.5 * q
                lots += q
                p = -100
                last_take = t[k]
    return pnl, lots


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--npz', default='logs/gated_forecast/r3_train_gated.npz')
    ap.add_argument('--out', default=None)
    args = ap.parse_args()
    rows, cols, cb_t, cb_mid = load(args.npz)
    c = {n: i for i, n in enumerate(cols)}
    t = rows[:, c['t']].astype(np.int64)
    ts = t / 1e6
    spread = rows[:, c['spread']]
    inv = rows[:, c['inv']]
    mid = rows[:, c['mid']]
    base = rows[:, c['t_pred']]
    hb = [n for n in cols if n.startswith('hb_') and n != 'hb_pred']
    fvx = [n for n in cols if n.startswith('fv_x')]
    d3b, d3a = rows[:, c['d3_bid']], rows[:, c['d3_ask']]
    extras = {
        'dimb3': (d3b - d3a) / (d3b + d3a + 1),
        'laf3': rows[:, c['laf3']],
        'fimb300': (rows[:, c['f300_buy']] - rows[:, c['f300_sell']]) / (rows[:, c['f300_buy']] + rows[:, c['f300_sell']] + 50),
    }
    sets = {
        'hb+fv': np.column_stack([rows[:, c[n]] for n in hb] + [rows[:, c['fv_signal']]]),
        'hb+fvx': np.column_stack([rows[:, c[n]] for n in hb + fvx]),
        'hb+fvx+ext': np.column_stack([rows[:, c[n]] for n in hb + fvx] + list(extras.values())),
    }
    horizons = (0.5, 1.0, 2.0, 3.0, 5.0)
    m0 = mid_at(cb_t, cb_mid, t + LAT)
    y = {h: mid_at(cb_t, cb_mid, t + LAT + int(h * 1e6)) - m0 for h in horizons}
    oos = ts >= FIT_END
    out = {'n_fit': {}, 'models': {}}

    def evaluate(name, f, th_grid=(0.25, 0.5, 0.75, 1.0, 1.5)):
        r = {}
        for h in horizons:
            r[f'corr_y{h}'] = [float(np.corrcoef(f[(ts >= a) & (ts < b)], y[h][(ts >= a) & (ts < b)])[0, 1]) for a, b in BLOCKS]
        pre = ts < FIT_END
        best = max(th_grid, key=lambda th: proxy(t[pre], spread[pre], inv[pre], f[pre], mid[pre], th)[0])
        r['th_prefix_best'] = best
        for th in sorted({0.5, best}):
            blocks = []
            for a, b in BLOCKS:
                m = (ts >= a) & (ts < b)
                blocks.append(proxy(t[m], spread[m], inv[m], f[m], mid[m], th))
            r[f'proxy_th{th}'] = [round(p) for p, _ in blocks]
            r[f'lots_th{th}'] = [int(l) for _, l in blocks]
        out['models'][name] = r
        c1 = np.mean(r['corr_y1.0'])
        c3 = np.mean(r['corr_y3.0'])
        p5 = sum(r['proxy_th0.5'])
        pb = sum(r[f'proxy_th{best}'])
        print(f'{name:28s} corr1s {c1:+.4f} corr3s {c3:+.4f} proxy@.5 {p5:9.0f} th* {best} proxy@th* {pb:9.0f}')

    evaluate('C003 t_pred', base)
    for H in (1.0, 2.0, 3.0):
        fit = (ts < FIT_END - H - 0.01)
        out['n_fit'][H] = int(fit.sum())
        for sname, X in sets.items():
            for lam in (1e-3, 1e-1):
                coef, icpt = ridge(X[fit], y[H][fit], lam)
                f = X @ coef + icpt
                evaluate(f'{sname} H{H} lam{lam}', f)
                out['models'][f'{sname} H{H} lam{lam}']['coef'] = coef.tolist()
                out['models'][f'{sname} H{H} lam{lam}']['intercept'] = float(icpt)
    print('n_fit', out['n_fit'], 'n_oos', int(oos.sum()))
    if args.out:
        with open(args.out, 'w') as fh:
            json.dump(out, fh, indent=1)


if __name__ == '__main__':
    main()
