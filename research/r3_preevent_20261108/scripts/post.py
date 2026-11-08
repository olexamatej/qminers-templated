"""After a causally detected jump: does the model keep the jump direction long enough? (R3 train, diagnostic)

uv run python research/r3_preevent_20261108/scripts/post.py <run.npz> [<run.npz> ...]

For K in KS, events are detected online on the run's own market mid (same rule as r3_peaks detect.py:
mid moves >= K ticks within 2 s, t0 = first callback reaching K, 5 s cooldown).
For horizons H after t0 compares the model's holding PnL sum(inv * dmid) on (t0, t0+H] with the
counterfactual "ride" = hold +100 in the jump direction from t0 to t0+H. Execution costs are not included:
riding from an aligned position costs nothing extra, from a non-aligned one it needs a take (~half spread + slip).
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'r3_peaks_20261108' / 'scripts'))
from detect import detect  # noqa: E402

KS = (6, 8, 10, 15)
HS_MS = (100, 250, 500, 1000, 2000, 5000)


def main(*paths):
    for p in paths:
        z = np.load(p)
        t = z['t'].astype(np.int64); inv = z['inv']
        ok = (z['bid'] > 0) & (z['ask'] > z['bid'])
        vi = np.flatnonzero(ok)
        mid_v = (z['bid'][vi] + z['ask'][vi])
        idx = np.where(ok, np.arange(len(t)), 0); np.maximum.accumulate(idx, out=idx)
        mid = ((z['bid'] + z['ask']) / 2)[idx]
        dmid = np.diff(mid, prepend=mid[0])
        chold = np.cumsum(np.concatenate([[0.0], inv[:-1]]) * dmid)
        print(f'== {Path(p).stem}')
        print(' K   n  al@t0 |  H ms  ride  hold  diff/ev  t   H1diff H2diff | aligned-only diff  n_al | al@H')
        for K in KS:
            ev = detect(t[vi], mid_v.astype(np.int64), K)
            i0 = vi[[e[0] for e in ev]]; d = np.array([e[2] for e in ev])
            t0 = t[i0]
            al = inv[i0] * d > 0
            for H in HS_MS:
                j = np.clip(np.searchsorted(t, t0 + H * 1000, side='right') - 1, 0, len(t) - 1)
                ride = 100 * d * (mid[j] - mid[i0])
                hold = chold[j] - chold[i0]
                diff = ride - hold
                h1 = t0 < 1_800_000_000
                tt = diff.mean() / (diff.std(ddof=1) / np.sqrt(len(diff)))
                print(f'{K:2d} {len(ev):4d} {al.mean():5.2f} | {H:5d} {ride.sum():7.0f} {hold.sum():7.0f} {diff.mean():7.1f} {tt:5.2f}'
                      f' {diff[h1].sum():7.0f} {diff[~h1].sum():7.0f} | {diff[al].sum():8.0f} {al.sum():4d}'
                      f' | {(inv[j] * d > 0).mean():.2f}')


if __name__ == '__main__':
    main(*sys.argv[1:])
