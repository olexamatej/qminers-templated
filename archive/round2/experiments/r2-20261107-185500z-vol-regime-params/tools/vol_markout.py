"""Passive/take fill markout conditioned on causal trailing realized volatility (RMS of 1 s mid changes).

usage: vol_markout.py <run.npz from diag_replay.py>
Volatility uses only 100 ms samples strictly before each fill; markout is retrospective (diagnostic only).
"""
import sys

import numpy as np

d = np.load(sys.argv[1])
S, F = d['samples'], d['fills']
ok = (S[:, 1] > 0) & (S[:, 2] > 0)
mid = np.where(ok, (S[:, 1] + S[:, 2]) / 2, np.nan)
for i in range(1, len(mid)):
    if np.isnan(mid[i]):
        mid[i] = mid[i - 1]
mid[np.isnan(mid)] = mid[~np.isnan(mid)][0]
t = S[:, 0]


def mid_at(x):
    i = np.clip(np.searchsorted(t, x, side='right') - 1, 0, len(mid) - 1)
    o = mid[i].copy()
    o[x > t[-1]] = np.nan
    return o


def trail_vol(w):
    out = np.full(len(t), np.nan)
    r = (mid - mid_at(t - 1e6)) ** 2
    c = np.concatenate([[0], np.cumsum(r)])
    n = int(w * 10)
    out[n:] = np.sqrt((c[n + 1:] - c[1:len(t) - n + 1]) / n)
    return out


pas = (F[:, 7] != 8) & (F[:, 7] != 9)
take = F[:, 7] == 8
fi = np.clip(np.searchsorted(t, F[:, 0], side='left') - 1, 0, len(t) - 1)  # sample strictly before fill
ft = (F[:, 0] - t[0]) / 1e6
edges = [0, 1.5, 2.5, 3.5, 5, 8, 99]
for w in (30, 120):
    fv = trail_vol(w)[fi]
    for h in (1, 5):
        e = F[:, 1] * (mid_at(F[:, 0] + h * 1e6) - F[:, 2])
        print(f'== trailing {w}s vol, {h}s markout ticks/lot (lots in k)')
        for seg, sm in (('train<3600', ft < 3600), ('check>=3600', ft >= 3600)):
            for kn, km in (('passive', pas), ('take', take)):
                row = []
                for lo, hi in zip(edges[:-1], edges[1:]):
                    m = km & sm & (fv >= lo) & (fv < hi) & ~np.isnan(e)
                    v = np.average(e[m], weights=F[m, 3]) if m.any() else float('nan')
                    row.append(f'[{lo},{hi}) {v:+.2f} ({F[m, 3].sum() / 1e3:.0f}k)')
                print(f'{seg:12s} {kn:8s} ' + ' | '.join(row))
