"""Wrong-side inventory after large jumps: is the model's post-jump (mean-reversion) forecast right on R3 train?

uv run python research/r3_preevent_20261108/scripts/stuck.py <run.npz> [...]

Online jump detection on the run's own valid mid (r3_peaks detect rule). t1 = first callback at or after t0 with
spread <= 3 (the book has refilled, so the mid is meaningful again). At t1 records model inventory and forecast
(pred + fv) in jump units and the continuation of the mid. "Flatten" = sell/buy the wrong-side inventory at the
touch of the t1+5 ms callback (execution delay), valued against mid(t1+H); compared with the model's actual
holding PnL on (t1, t1+H] for those events (its later trades' costs are ignored, which favours the model).
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'r3_peaks_20261108' / 'scripts'))
from detect import detect  # noqa: E402

KS = (10, 15, 20, 30)
HS = (1, 5, 30)


def main(*paths):
    for p in paths:
        z = np.load(p)
        t = z['t'].astype(np.int64); inv = z['inv']; bid = z['bid']; ask = z['ask']
        f = z['pred'] + z['fv']
        ok = (bid > 0) & (ask > bid)
        vi = np.flatnonzero(ok)
        idx = np.where(ok, np.arange(len(t)), 0); np.maximum.accumulate(idx, out=idx)
        mid = ((bid + ask) / 2)[idx]
        chold = np.cumsum(np.concatenate([[0.0], inv[:-1]]) * np.diff(mid, prepend=mid[0]))
        good = ok & (ask - bid <= 3)
        gi = np.flatnonzero(good)
        print(f'== {Path(p).stem}')
        for K in KS:
            ev = detect(t[vi], (bid[vi] + ask[vi]).astype(np.int64), K)
            rows = []
            for i0v, _, d in ev:
                i0 = vi[i0v]
                k = np.searchsorted(gi, i0)
                if k >= len(gi):
                    continue
                i1 = gi[k]
                t1 = t[i1]
                if t1 - t[i0] > 1_000_000 or t1 + 30_000_000 > t[-1]:
                    continue
                ie = np.searchsorted(t, t1 + 5_000, side='left')  # first callback our order can meet
                side = ask if d > 0 else bid
                while ie < len(t) - 1 and side[ie] <= 0:  # empty side: wait for the first quote
                    ie += 1
                ex = side[ie]
                r = dict(t1=t1 / 1e6, d=d, inv=inv[i1] * d, f=f[i1] * d, h1=t1 < 1_800_000_000)
                for H in HS:
                    j = np.searchsorted(t, t1 + H * 1_000_000, side='right') - 1
                    r[f'cont{H}'] = d * (mid[j] - mid[i1])
                    r[f'flat{H}'] = max(0.0, -r['inv']) * d * (mid[j] - ex)  # edge of flattening wrong lots
                    r[f'hold{H}'] = chold[j] - chold[i1]
                    r[f'inv{H}'] = inv[j] * d
                rows.append(r)
            R = {k: np.array([r[k] for r in rows], float) for k in rows[0]}
            wrong = R['inv'] < 0
            fwrong = R['f'] < 0
            print(f'K{K}: n={len(rows)} cont1/5/30 {R["cont1"].mean():+.1f}/{R["cont5"].mean():+.1f}/{R["cont30"].mean():+.1f}'
                  f'  forecast against jump at t1: {fwrong.mean():.2f}  (cont1 when against {R["cont1"][fwrong].mean():+.1f},'
                  f' when with {R["cont1"][~fwrong].mean():+.1f})  inv wrong at t1: {wrong.sum()}'
                  f'  inv wrong at +1s/+5s: {(R["inv1"] < 0).sum()}/{(R["inv5"] < 0).sum()}')
            if wrong.any():
                for H in HS:
                    print(f'    wrong-side events, H={H:2d}s: flatten edge {R[f"flat{H}"][wrong].sum():8.0f}'
                          f'  model hold {R[f"hold{H}"][wrong].sum():8.0f}  cont {R[f"cont{H}"][wrong].mean():+.1f}'
                          f'  H1/H2 flatten {R[f"flat{H}"][wrong & (R["h1"] > 0)].sum():.0f}/{R[f"flat{H}"][wrong & (R["h1"] == 0)].sum():.0f}')
                print('    events:', ' '.join(f'{r["t1"]:.0f}({r["inv"]:+.0f},f{r["f"]:+.1f},c5{r["cont5"]:+.0f})' for r in rows if r['inv'] < 0))


if __name__ == '__main__':
    main(*sys.argv[1:])
