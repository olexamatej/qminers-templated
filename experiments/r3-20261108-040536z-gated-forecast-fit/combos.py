"""Offline study 2: keep C003's t_pred for timing, gate its flips with a second prefix-fitted signal.

    uv run python experiments/r3-20261108-040536z-gated-forecast-fit/combos.py

Second signals (all fitted on gated samples t < 1350 s only):
  g_H     ridge forecast of y_H (H = 1, 3, 5 s) on HB25 + FV components + depth/flow extras;
  g_fpt   first-passage label: +1 if mid(t+5ms+.) reaches +K ticks before -K within T, -1 if the
          reverse, 0 on timeout; ridge on the same features (a linear probability-difference score).
Rules evaluated with the always-in flip proxy from fit.py:
  veto    flip toward s only if s * g > v  (v in a small grid; v chosen on the prefix proxy)
  blend   f = t_pred + w * g
"""

import numpy as np

from fit import BLOCKS, FIT_END, LAT, load, mid_at, proxy, ridge


def first_passage(cb_t, cb_mid, t, K, T):
    """+1 / -1 / 0 for the first +-K-tick passage of the market mid within T after t + LAT."""
    out = np.zeros(len(t))
    start = np.searchsorted(cb_t, t + LAT, side='right') - 1
    end = np.searchsorted(cb_t, t + LAT + T, side='right')
    for k in range(len(t)):
        m0 = cb_mid[start[k]]
        seg = cb_mid[start[k]:end[k]] - m0
        up = np.flatnonzero(seg >= K)
        dn = np.flatnonzero(seg <= -K)
        u = up[0] if len(up) else None
        d = dn[0] if len(dn) else None
        if u is not None and (d is None or u < d):
            out[k] = 1
        elif d is not None:
            out[k] = -1
    return out


def main():
    rows, cols, cb_t, cb_mid = load('logs/gated_forecast/r3_train_gated.npz')
    c = {n: i for i, n in enumerate(cols)}
    t = rows[:, c['t']].astype(np.int64)
    ts = t / 1e6
    spread, inv, mid = rows[:, c['spread']], rows[:, c['inv']], rows[:, c['mid']]
    base = rows[:, c['t_pred']]
    hb = [n for n in cols if n.startswith('hb_') and n != 'hb_pred']
    fvx = [n for n in cols if n.startswith('fv_x')]
    d3b, d3a = rows[:, c['d3_bid']], rows[:, c['d3_ask']]
    X = np.column_stack([rows[:, c[n]] for n in hb + fvx]
                        + [(d3b - d3a) / (d3b + d3a + 1), rows[:, c['laf3']], base])
    m0 = mid_at(cb_t, cb_mid, t + LAT)
    pre = ts < FIT_END
    sigs = {}
    for H in (1.0, 3.0, 5.0):
        y = mid_at(cb_t, cb_mid, t + LAT + int(H * 1e6)) - m0
        fit = ts < FIT_END - H
        coef, icpt = ridge(X[fit], y[fit], 0.1)
        sigs[f'g{H:g}'] = X @ coef + icpt
    for K, T in ((2, 2_000_000), (3, 3_000_000), (5, 5_000_000)):
        lab = first_passage(cb_t, cb_mid, t, K, T)
        fit = ts < FIT_END - T / 1e6
        coef, icpt = ridge(X[fit], lab[fit], 0.1)
        sigs[f'fpt{K}'] = X @ coef + icpt
        print(f'fpt{K}: up {np.mean(lab == 1):.3f} down {np.mean(lab == -1):.3f} timeout {np.mean(lab == 0):.3f}')

    def run(f, th=0.5, mask=None):
        res = []
        for a, b in BLOCKS:
            m = (ts >= a) & (ts < b)
            ff = f[m] if mask is None else np.where(mask[m], f[m], 0.0)
            res.append(proxy(t[m], spread[m], inv[m], ff, mid[m], th))
        return [round(p) for p, _ in res], sum(l for _, l in res)

    def prefix(f, mask=None):
        ff = f[pre] if mask is None else np.where(mask[pre], f[pre], 0.0)
        return proxy(t[pre], spread[pre], inv[pre], ff, mid[pre], 0.5)[0]

    b, lots = run(base)
    print(f'{"C003 t_pred":24s} oos {sum(b):8d} {b} lots {lots}  prefix {prefix(base):.0f}')
    for name, g in sigs.items():
        sd = g[pre].std()
        oc = np.mean([np.corrcoef(g[(ts >= a) & (ts < b2)], base[(ts >= a) & (ts < b2)])[0, 1] for a, b2 in BLOCKS])
        # veto: zero out t_pred where g opposes it by more than v (in prefix-std units)
        best = None
        for v in (-0.5, 0.0, 0.5):
            mask = np.sign(base) * g > v * sd
            p = prefix(base, mask)
            if best is None or p > best[0]:
                best = (p, v)
        for v in sorted({0.0, best[1]}):
            mask = np.sign(base) * g > v * sd
            r, lots = run(base, mask=mask)
            print(f'{"veto " + name + f" v{v:+}":24s} oos {sum(r):8d} {r} lots {lots}  prefix {prefix(base, mask):.0f}  corr(g,t_pred) {oc:.2f}')
        for w in (0.5, 1.0):
            f = base + w * g / sd * base[pre].std()
            r, lots = run(f)
            print(f'{"blend " + name + f" w{w}":24s} oos {sum(r):8d} {r} lots {lots}  prefix {prefix(f):.0f}')


if __name__ == '__main__':
    main()


def export(path='experiments/r3-20261108-040536z-gated-forecast-fit/coef.json'):
    """Prefix-only coefficients for the two walk-forward checks (g1 replace, fpt2 veto)."""
    import json
    rows, cols, cb_t, cb_mid = load('logs/gated_forecast/r3_train_gated.npz')
    c = {n: i for i, n in enumerate(cols)}
    t = rows[:, c['t']].astype(np.int64)
    ts = t / 1e6
    base = rows[:, c['t_pred']]
    hb = [n for n in cols if n.startswith('hb_') and n != 'hb_pred']
    fvx = [n for n in cols if n.startswith('fv_x')]
    d3b, d3a = rows[:, c['d3_bid']], rows[:, c['d3_ask']]
    X = np.column_stack([rows[:, c[n]] for n in hb + fvx]
                        + [(d3b - d3a) / (d3b + d3a + 1), rows[:, c['laf3']], base])
    m0 = mid_at(cb_t, cb_mid, t + LAT)
    y1 = mid_at(cb_t, cb_mid, t + LAT + 1_000_000) - m0
    fit = ts < FIT_END - 1.0
    c1, i1 = ridge(X[fit], y1[fit], 0.1)
    lab = first_passage(cb_t, cb_mid, t, 2, 2_000_000)
    fit = ts < FIT_END - 2.0
    c2, i2 = ridge(X[fit], lab[fit], 0.1)
    sd2 = float((X[ts < FIT_END] @ c2 + i2).std())
    out = {'features': hb + fvx + ['dimb3', 'laf3', 't_pred'], 'fit': 'gated samples t < 1350 s, ridge lam .1 (standardized)',
           'g1': {'coef': c1.tolist(), 'intercept': float(i1)},
           'fpt2': {'coef': c2.tolist(), 'intercept': float(i2), 'prefix_sd': sd2, 'veto_v': 0.5}}
    with open(path, 'w') as fh:
        json.dump(out, fh, indent=1)
    print('wrote', path, 'n_fit', int(fit.sum()), 'sd', sd2)
