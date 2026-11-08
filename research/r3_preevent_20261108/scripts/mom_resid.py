"""Residual of short mid momentum vs. the model forecast, split by regime and by what moved (R3 train, 50 ms grid).

uv run python research/r3_preevent_20261108/scripts/mom_resid.py <run.npz>

resid = mid(t+1 s) - mid(t+5 ms) - OLS(pred+fv) fitted on the other train half. Momentum variants over 500 ms:
mid, bid only, ask only, and 'both' = min-move of bid and ask (a level change seen on both sides, i.e. no spread noise).
Edge column = mean of -sign(mom) * resid in ticks (what fading the momentum would add per lot, before costs).
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze import at, load  # noqa: E402


def main(p):
    z = load(p)
    t = z['t']
    g = np.arange(10_000_000, 3_588_000_000, 50_000)
    i = at(t, g); j = at(t, g - 500_000)
    f = z['pred'][i] + z['fv'][i]
    y = z['mid'][at(t, g + 1_000_000)] - z['mid'][at(t, g + 5_000)]
    ok_b = (z['bid'] > 0); ok_a = (z['ask'] > 0)
    bid = z['bid'].copy(); ask = z['ask'].copy()
    db = np.where(ok_b[i] & ok_b[j], bid[i] - bid[j], 0.0); da = np.where(ok_a[i] & ok_a[j], ask[i] - ask[j], 0.0)
    moms = {'mid': z['mid'][i] - z['mid'][j], 'bid': db, 'ask': da,
            'both': np.where(np.sign(db) == np.sign(da), np.sign(db) * np.minimum(np.abs(db), np.abs(da)), 0.0),
            'spread_only': (z['mid'][i] - z['mid'][j]) - np.where(np.sign(db) == np.sign(da), np.sign(db) * np.minimum(np.abs(db), np.abs(da)), 0.0)}
    h1 = g < 1_800_000_000
    ok = np.isfinite(y) & np.isfinite(f)
    r = np.full(len(g), np.nan)
    for fit, ev in ((h1 & ok, ~h1 & ok), (~h1 & ok, h1 & ok)):
        A = np.column_stack([np.ones(fit.sum()), f[fit]])
        b, *_ = np.linalg.lstsq(A, y[fit], rcond=None)
        r[ev] = y[ev] - (b[0] + b[1] * f[ev])
    vol = z['regime'][i] == 1
    print(f'== {Path(p).stem}  corr(mom500 variant, resid) and fade edge (ticks/lot) by regime, H1/H2')
    for name, m in moms.items():
        line = f'{name:12s}'
        for rn, rm in (('calm', ~vol), ('vol', vol)):
            for hn, hm in (('H1', h1), ('H2', ~h1)):
                mm = rm & hm & ok & (m != 0)
                c = np.corrcoef(m[mm], r[mm])[0, 1]
                e = (-np.sign(m[mm]) * r[mm]).mean()
                line += f' {rn}-{hn} c{c:+.3f} e{e:+.2f} n{mm.sum():5d} |'
        print(line)


if __name__ == '__main__':
    main(*sys.argv[1:])
