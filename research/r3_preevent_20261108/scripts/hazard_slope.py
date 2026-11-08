"""Selection-free check: is the model forecast still right when the book signals a jump is near? (R3 train)

uv run python research/r3_preevent_20261108/scripts/hazard_slope.py <run.npz>

50 ms grid, all times (no event labels). Hazard bins from causal book state (depth within 20 ticks, spread,
regime). Target = mid(t+H) - mid(t+5 ms). Reports OLS slope of target on forecast (pred + fv) and the 1-lot
directional edge E[sign(f) * target] per bin, separately for H1/H2 of train.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze import at, features, load  # noqa: E402


def main(p):
    z = load(p)
    t = z['t']
    g = np.arange(10_000_000, 3_588_000_000, 50_000)
    F = features(z, g)
    f = F['predfv']
    h1 = g < 1_800_000_000
    vol = F['regime'] == 1
    dep = F['depth20']
    q = np.nanquantile(dep[vol], [0.2, 0.5, 0.8])
    for H in (1_000_000, 2_000_000):
        y = z['mid'][at(t, g + H)] - z['mid'][at(t, g + 5_000)]
        print(f'== {Path(p).stem}  H={H // 1000} ms   bins in volatile regime by depth20 (log lots) and spread')
        bins = {
            'calm': ~vol,
            'vol all': vol,
            'vol depth<q20': vol & (dep < q[0]),
            'vol q20-q50': vol & (dep >= q[0]) & (dep < q[1]),
            'vol q50-q80': vol & (dep >= q[1]) & (dep < q[2]),
            'vol >=q80': vol & (dep >= q[2]),
            'vol spread>=3': vol & (F['spread'] >= 3),
            'vol spread<=1': vol & (F['spread'] <= 1),
            'vol |f|>2': vol & (np.abs(f) > 2),
        }
        print(f'{"bin":16s} {"n":>7s} {"slope":>6s} {"H1":>6s} {"H2":>6s} {"edge":>6s} {"H1":>6s} {"H2":>6s} {"|y|":>5s}')
        for name, m in bins.items():
            m = m & np.isfinite(y) & np.isfinite(f)
            def slope(mm):
                x, yy = f[mm], y[mm]
                return float(np.cov(x, yy)[0, 1] / np.var(x)) if mm.sum() > 10 and np.var(x) > 0 else np.nan
            e = np.sign(f) * y
            print(f'{name:16s} {m.sum():7d} {slope(m):6.2f} {slope(m & h1):6.2f} {slope(m & ~h1):6.2f}'
                  f' {e[m].mean():6.2f} {e[m & h1].mean():6.2f} {e[m & ~h1].mean():6.2f} {np.abs(y[m]).mean():5.2f}')


if __name__ == '__main__':
    main(*sys.argv[1:])
