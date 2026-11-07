"""Forecast feature search: leave-one-fold-out R² of HB3's v3 1 s forecast plus candidate features.

    uv run python <this> logs/hladder/tape_rich.npz [cand ...]

Same label/folds/purge as the parent's cv_fit_v3.py (mid at t+5 ms+1 s minus mid at t+5 ms; 5 x 40 min
folds, 60 s purge). Prints mean OOS R² of the base 28 features and of base + each candidate group.
`build(tape)` is reused by fit_v4.py.
"""
import sys

import numpy as np
import pandas as pd

H = 1_000_000
FOLD = 2_400_000_000
PURGE = 60_000_000
BASE = ['qi', 'qi3', 'qi_sp2', 'qi2', 'f100', 'f1s', 'f10s', 'dm1', 'dm10', 'dm60', 'half',
        'qid', 'ni', 'f300', 'f3s', 'v1s', 'tsl', 'lastdir', 'lastdir_tsl', 'qi_f1s', 'sp2',
        'lbq', 'laq', 'dm100', 'dm300', 'ni2', 'ni3', 'ni12']


def build(path):
    z = np.load(path)
    d = z['data']
    c = {k: d[:, i].astype(float) for i, k in enumerate(z['columns'])}
    ok = (c['bid'] > 0) & (c['ask'] > 0)
    c = {k: v[ok] for k, v in c.items()}
    ts = c['ts']
    mid = (c['bid'] + c['ask']) / 2
    sp = c['ask'] - c['bid']
    bq, aq, nb, na = c['bq'], c['aq'], c['nb'], c['na']

    def back(W):
        return np.maximum(np.searchsorted(ts, ts - W, side='right') - 1, 0)

    def win(cs, W):
        return cs - cs[back(W)]

    def lagmid(W):
        return mid - mid[back(W)]

    cf = np.cumsum(c['bv'] - c['sv'])
    cv = np.cumsum(c['bv'] + c['sv'])
    chg = np.r_[True, np.diff(mid) != 0]
    last = np.maximum.accumulate(np.where(chg, np.arange(len(ts)), 0))
    tsl = np.log1p((ts - ts[last]) / 1000.0)
    lastdir = np.sign(np.r_[0, np.diff(mid)][last])
    qi = (bq - aq) / (bq + aq)
    f1s = np.tanh(win(cf, 1_000_000) / 1000)
    F = dict(qi=qi, qi3=qi ** 3, qi_sp2=qi * (sp > 1), qi2=(c['bq2'] - c['aq2']) / (c['bq2'] + c['aq2'] + 1),
             f100=np.tanh(win(cf, 100_000) / 300), f1s=f1s, f10s=np.tanh(win(cf, 10_000_000) / 3000),
             dm1=lagmid(1_000_000), dm10=lagmid(10_000_000), dm60=lagmid(60_000_000),
             half=(sp % 2 == 1) * np.sign(qi), qid=(bq + c['bq2'] - aq - c['aq2']) / (bq + c['bq2'] + aq + c['aq2']),
             ni=(nb - na) / (nb + na), f300=np.tanh(win(cf, 300_000) / 500), f3s=np.tanh(win(cf, 3_000_000) / 2000),
             v1s=np.log1p(win(cv, 1_000_000)), tsl=tsl, lastdir=lastdir, lastdir_tsl=lastdir / (1 + tsl),
             qi_f1s=qi * f1s, sp2=(sp > 1) * 1.0, lbq=np.log1p(bq), laq=np.log1p(aq),
             dm100=lagmid(100_000), dm300=lagmid(300_000))
    nb2, nb3, na2, na3 = c['nb2'], c['nb3'], c['na2'], c['na3']
    F['ni2'] = (nb2 - na2) / (nb2 + na2 + 1)
    F['ni3'] = (nb3 - na3) / (nb3 + na3 + 1)
    F['ni12'] = (nb + nb2 - na - na2) / (nb + nb2 + na + na2 + 1)

    # ---- candidates
    def imb(a, b, k=1.0):
        return (a - b) / (a + b + k)

    F['frontimb'] = imb(c['bfront'], c['afront'])
    F['maximb'] = imb(c['bmax'], c['amax'])
    F['conc'] = c['bmax'] / (bq + 1) - c['amax'] / (aq + 1)
    F['young'] = c['byoung'] / (bq + 1) - c['ayoung'] / (aq + 1)
    F['old'] = c['bold'] / (bq + 1) - c['aold'] / (aq + 1)
    F['ageimb'] = np.log1p(c['bage']) - np.log1p(c['aage'])
    F['q3imb'] = imb(c['bq3'], c['aq3'])
    F['q5imb'] = imb(c['bq5'], c['aq5'])
    cn = np.cumsum(c['ntb'] - c['nts'])
    F['n100'] = np.tanh(win(cn, 100_000) / 3)
    F['n1s'] = np.tanh(win(cn, 1_000_000) / 8)
    # touch-level depletion: current queue vs its peak since the price became the touch
    for s, px, q in (('b', c['bid'], bq), ('a', c['ask'], aq)):
        seg = np.cumsum(np.r_[True, np.diff(px) != 0])
        peak = pd.Series(q).groupby(seg).cummax().to_numpy()
        F[f'dep_{s}'] = q / peak
        start = np.maximum.accumulate(np.where(np.r_[True, np.diff(px) != 0], np.arange(len(ts)), 0))
        F[f'lage_{s}'] = np.log1p((ts - ts[start]) / 1000.0)
    F['dep'] = F['dep_b'] - F['dep_a']
    F['lage'] = F['lage_b'] - F['lage_a']
    F['ni_tsl'] = F['ni'] / (1 + tsl)
    F['qi_tsl'] = qi / (1 + tsl)
    F['ni3c'] = F['ni'] ** 3
    F['nisp'] = F['ni'] * (sp > 1)
    F['lnb'] = np.log1p(nb) - np.log1p(na)
    F['mtr'] = np.tanh((c['maxtb'] - c['maxts']) / 200)

    b0 = np.searchsorted(ts, ts + 5000, side='right') - 1
    e = np.searchsorted(ts, ts + 5000 + H, side='right') - 1
    y = mid[e] - mid[b0]
    valid = ts + 5000 + H <= ts[-1]
    return ts, y, valid, F


def lofo_r2(ts, y, valid, X):
    X = np.column_stack([np.ones(len(ts)), X])
    r2 = []
    for k in range(5):
        lo, hi = k * FOLD, (k + 1) * FOLD
        tr = valid & ((ts + 5000 + H < lo - PURGE) | (ts >= hi + PURGE))
        te = valid & (ts >= lo) & (ts < hi)
        yd = y - y[tr].mean()
        beta = np.linalg.lstsq(X[tr], yd[tr], rcond=None)[0]
        p = X[te] @ beta
        r2.append(1 - ((y[te] - y[te].mean() - p) ** 2).mean() / y[te].var())
    return np.array(r2)


def main():
    ts, y, valid, F = build(sys.argv[1])
    base = np.column_stack([F[k] for k in BASE])
    r0 = lofo_r2(ts, y, valid, base)
    print(f'base28 mean={r0.mean():.4f} folds={np.round(r0, 4)}', flush=True)
    groups = sys.argv[2:] or [k for k in F if k not in BASE and not k.endswith(('_b', '_a'))]
    for g in groups:
        keys = g.split('+')
        r = lofo_r2(ts, y, valid, np.column_stack([base] + [F[k] for k in keys]))
        print(f'+{g:<30} mean={r.mean():.4f} d={r.mean() - r0.mean():+.4f} folds_d={np.round(r - r0, 4)}', flush=True)


if __name__ == '__main__':
    main()
