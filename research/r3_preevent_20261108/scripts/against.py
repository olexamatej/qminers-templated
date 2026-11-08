"""Break down inventory changes against the jump in [ts, t0] (R3 train K10): passive vs take, forecast sign, timing,
plus a selection-free test of the forecast sign before jumps.

uv run python research/r3_preevent_20261108/scripts/against.py <run.npz> [...]

Passive = a resting user order existed on the filled side in the previous callback (ubid for buys, uask for sells);
otherwise the change is attributed to a take. Markout = lots * mid move to t0 + 1 s (ticks*lots, mid based).
Selection-free test: at 50 ms grid points in the volatile regime, label = direction of the next K10 move that starts
within 2 s; AUC of the causal forecast (pred + fv) for that label.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze import CAT, at, auc, load  # noqa: E402


def main(*paths):
    ev = json.loads(CAT.read_text())
    for p in paths:
        z = load(p)
        t, inv, mid = z['t'], z['inv'], z['mid']
        f = z['pred'] + z['fv']
        dinv = np.diff(inv, prepend=inv[0])
        prev_ub = np.concatenate([[0], z['ubid'][:-1]]); prev_ua = np.concatenate([[0], z['uask'][:-1]])
        acc = {}
        for e in ev:
            ts, t0, d = int(e['start_s'] * 1e6), int(e['t0_s'] * 1e6), e['dir']
            a, b = at(t, ts) + 1, at(t, t0)
            j = at(t, t0 + 1_000_000)
            for i in range(a, b + 1):
                if dinv[i] * d >= 0:
                    continue
                passive = (prev_ub[i] > 0) if dinv[i] > 0 else (prev_ua[i] > 0)
                fs = 'f_with' if f[i - 1] * d > 0 else 'f_against'
                phase = 'first_half' if t[i] - ts < (t0 - ts) / 2 else 'second_half'
                key = ('passive' if passive else 'take', fs, phase)
                lots = -dinv[i] * d
                mk = dinv[i] * (mid[j] - mid[i])
                c = acc.setdefault(key, [0, 0.0, 0])
                c[0] += lots; c[1] += mk; c[2] += 1
        print(f'== {Path(p).stem}: inventory changes against the jump in [ts, t0]')
        print(f'{"kind":8s} {"forecast":10s} {"phase":12s} {"n":>5s} {"lots":>6s} {"markout":>9s} {"per lot":>7s}')
        for k in sorted(acc):
            n_l, m, n = acc[k]
            print(f'{k[0]:8s} {k[1]:10s} {k[2]:12s} {n:5d} {n_l:6.0f} {m:9.0f} {m / n_l:7.1f}')
        # selection-free forecast test
        grid = np.arange(10_000_000, 3_590_000_000, 50_000)
        gi = at(t, grid)
        vol = z['regime'][gi] == 1
        ts_all = np.array([int(e['start_s'] * 1e6) for e in ev]); d_all = np.array([e['dir'] for e in ev])
        k = np.searchsorted(ts_all, grid, side='right')
        has = (k < len(ts_all)) & (ts_all[np.minimum(k, len(ts_all) - 1)] - grid <= 2_000_000)
        lab = d_all[np.minimum(k, len(ts_all) - 1)]
        for name, m in (('volatile', vol & has), ('all', has)):
            fv = f[gi][m]; lb = lab[m]
            h1 = grid[m] < 1_800_000_000
            print(f'   forecast vs next-jump direction ({name}, n={m.sum()}): AUC {auc(fv[lb > 0], fv[lb < 0]):.3f}'
                  f'  H1 {auc(fv[h1 & (lb > 0)], fv[h1 & (lb < 0)]):.3f}  H2 {auc(fv[~h1 & (lb > 0)], fv[~h1 & (lb < 0)]):.3f}'
                  f'  sign right {(np.sign(fv) == lb).mean():.3f}')
        # same, by time-to-start bucket
        dt = (ts_all[np.minimum(k, len(ts_all) - 1)] - grid)
        for lo, hi in ((0, 200_000), (200_000, 500_000), (500_000, 1_000_000), (1_000_000, 2_000_000)):
            m = has & vol & (dt > lo) & (dt <= hi)
            fv = f[gi][m]; lb = lab[m]
            print(f'      starts in ({lo // 1000:4d},{hi // 1000:4d}] ms: n={m.sum():5d} AUC {auc(fv[lb > 0], fv[lb < 0]):.3f}')


if __name__ == '__main__':
    main(*sys.argv[1:])
