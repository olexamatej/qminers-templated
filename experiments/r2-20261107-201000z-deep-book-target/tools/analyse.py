"""Analyse the sampled book: does deep-book (levels 2..20) imbalance add over L1?

Exploration window only (train [0,1350) s). All features are causal at time t; targets are future midpoint changes.

usage: analyse.py <book.npz>
"""
import argparse
import sys

import numpy as np


def imb(B, A, lo, hi, decay):
    """Weighted depth imbalance over tick distances [lo, hi) with weights decay**(d-lo)."""
    d = np.arange(lo, hi)
    w = decay ** (d - lo)
    num = (B[:, lo:hi] - A[:, lo:hi]) @ w
    den = (B[:, lo:hi] + A[:, lo:hi]) @ w + 1.0
    return num / den


def wall(B, A, lo=1, hi=21):
    """Largest resting level beyond the touch and its distance, per side (0 size -> dist 99)."""
    sub_b = B[:, lo:hi]
    sub_a = A[:, lo:hi]
    ib = sub_b.argmax(axis=1)
    ia = sub_a.argmax(axis=1)
    sb = sub_b[np.arange(len(ib)), ib]
    sa = sub_a[np.arange(len(ia)), ia]
    return sb, ib + lo + 1, sa, ia + lo + 1


def corr(x, y, name, out):
    m = np.isfinite(x) & np.isfinite(y)
    x, y = x[m], y[m]
    if x.std() == 0 or y.std() == 0:
        return
    p = np.corrcoef(x, y)[0, 1]
    rx = np.argsort(np.argsort(x)).astype(float)
    ry = np.argsort(np.argsort(y)).astype(float)
    s = np.corrcoef(rx, ry)[0, 1]
    out.append(f'{name:34s} pearson {p:+.4f}  spearman {s:+.4f}')
    return p


def r2_incremental(X_base, extra, y, out, label):
    """OLS R^2 of base features vs base + each extra column (no intercept normalisation tricks)."""
    def r2(X):
        X = np.column_stack([np.ones(len(X)), X])
        beta, *_ = np.linalg.lstsq(X, y, rcond=None)
        res = y - X @ beta
        return 1 - res.var() / y.var()
    b = r2(X_base)
    for j in range(extra.shape[1]):
        r = r2(np.column_stack([X_base, extra[:, j]]))
        out.append(f'{label} + extra{j}: R2 {b:.5f} -> {r:.5f}  d={1e3*(r-b):+.3f}e-3')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('npz')
    a = ap.parse_args()
    z = np.load(a.npz)
    ts, mids, B, A = z['ts'], z['mids'].astype(float), z['B'].astype(float), z['A'].astype(float)
    step = float(z['step_s'])
    n = len(ts)
    sp_s = int(round(5 / step))
    out = []
    out.append(f'samples {n} step {step}s span {(ts[-1]-ts[0])/1e6:.0f}s')

    feats = {}
    feats['l1'] = imb(B, A, 0, 1, 1.0)
    for (lo, hi, dec) in ((1, 5, 1.0), (1, 10, 1.0), (1, 20, 1.0), (1, 5, 0.7), (1, 10, 0.7),
                          (1, 20, 0.7), (1, 10, 0.9), (1, 20, 0.93), (2, 6, 0.8), (2, 11, 0.8), (2, 21, 0.8)):
        feats[f'd{lo}-{hi}w{dec}'] = imb(B, A, lo, hi, dec)
    feats['all1-20'] = imb(B, A, 1, 21, 1.0)
    feats['tot'] = imb(B, A, 0, 21, 1.0)
    sb, db, sa, da = wall(B, A)
    feats['walldiff'] = (db - da).astype(float)          # >0: bid wall further away
    feats['wallimb'] = (sb - sa) / (sb + sa + 1.0)
    feats['wallmin'] = -np.minimum(db, da).astype(float)
    db_tot = B.sum(1) - B[:, 0]
    da_tot = A.sum(1) - A[:, 0]
    feats['sizeimb'] = (db_tot - da_tot) / (db_tot + da_tot + 1.0)
    feats['depthlog'] = np.log1p(B.sum(1)) - np.log1p(A.sum(1))

    # rolling changes of each feature (causal: value now minus value k seconds ago)
    chans = {}
    for name, v in feats.items():
        for lag_s in (5, 30):
            k = int(round(lag_s / step))
            c = np.full(n, np.nan)
            c[k:] = v[k:] - v[:-k]
            chans[f'{name}D{lag_s}'] = c

    horizons = (5, 30)
    for h in horizons:
        k = int(round(h / step))
        y = np.full(n, np.nan)
        y[:-k] = mids[k:] - mids[:-k]
        # normalise by realised 60 s mid range (causal) so calm and volatile stretches weigh alike
        out.append(f'\n=== target: mid change over next {h}s (ticks), sd {np.nanstd(y):.3f} ===')
        for name, v in list(feats.items()) + list(chans.items()):
            corr(v, y, name, out)

    # incremental over L1: base = l1, l1D5, l1D30
    out.append('\n=== incremental R2 over L1 block (l1, l1D5, l1D30) ===')
    for h in horizons:
        k = int(round(h / step))
        y = np.full(n, np.nan)
        y[:-k] = mids[k:] - mids[:-k]
        m = np.isfinite(y)
        extra_list = [feats['l1'], chans['l1D5'], chans['l1D30'], feats['all1-20'], feats['d1-20w0.7'],
                      feats['d2-21w0.8'], feats['wallimb'], feats['walldiff'], chans['d1-20w0.7D30'],
                      chans['d1-20w0.7D5'], chans['walldiffD30'], chans['sizeimbD30'], feats['depthlog']]
        for e in extra_list:
            m &= np.isfinite(e)
        E = np.column_stack(extra_list)[m]
        yy = y[m]
        base = E[:, :3]
        rows = []
        r2_incremental(base, E[:, 3:], yy, rows, f'h{h}')
        out += rows

    # decile means of the most promising deep features (decision-relevant scale)
    out.append('\n=== decile means: next-30s mid change by feature decile ===')
    k = int(round(30 / step))
    y = np.full(n, np.nan)
    y[:-k] = mids[k:] - mids[:-k]
    for name in ('l1', 'all1-20', 'd1-20w0.7', 'd2-21w0.8', 'wallimb', 'walldiff', 'd1-20w0.7D30', 'l1D30'):
        v = feats.get(name, chans.get(name))
        m = np.isfinite(v) & np.isfinite(y)
        q = np.quantile(v[m], np.linspace(0, 1, 11))
        parts = []
        for i in range(10):
            sel = m & (v >= q[i]) & (v <= q[i + 1])
            parts.append(f'{np.nanmean(y[sel]):+.2f}')
        out.append(f'{name:16s} ' + ' '.join(parts))

    text = '\n'.join(out)
    print(text)


if __name__ == '__main__':
    main()
