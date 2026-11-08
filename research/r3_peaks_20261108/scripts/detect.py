"""Causal jump ("peak") catalog from the market-only BBO replay.

uv run python research/r3_peaks_20261108/scripts/detect.py <bbo.npz> <out_dir>
Event: mid moves >= K ticks within <= 2 s (running min/max of the last 2 s).
t0 = first callback reaching K; start = last extreme before t0. 5 s cooldown per K.
Mid is kept in half-ticks; one-sided/empty book is not a mid sample (no fill-forward
of price), but the gap does not reset the window, so vacuum jumps are kept and flagged.
"""
import json, sys
from collections import deque
from pathlib import Path
import numpy as np

WIN_US, COOL_US = 2_000_000, 5_000_000
THRESHOLDS = (10, 15, 30, 50)
HORIZONS = (0.1, 1, 5, 30)


def load(path):
    z = np.load(path)
    valid = (z['bid'] > 0) & (z['ask'] > 0) & (z['ask'] > z['bid'])
    return z, valid


def detect(t, mid2, K):
    """Return list of (i0, i_start, direction). mid2 = 2*mid on valid samples only."""
    k2 = 2 * K
    mx, mn = deque(), deque()  # monotonic deques of indices
    out, cool = [], -1
    for i in range(len(t)):
        ti, m = t[i], mid2[i]
        while mx and t[mx[0]] < ti - WIN_US: mx.popleft()
        while mn and t[mn[0]] < ti - WIN_US: mn.popleft()
        while mx and mid2[mx[-1]] <= m: mx.pop()
        mx.append(i)
        while mn and mid2[mn[-1]] >= m: mn.pop()
        mn.append(i)
        if ti < cool:
            continue
        if m - mid2[mn[0]] >= k2:
            out.append((i, mn[0], 1)); cool = ti + COOL_US
        elif mid2[mx[0]] - m >= k2:
            out.append((i, mx[0], -1)); cool = ti + COOL_US
    return out


def main(npz, out_dir):
    z, valid = load(npz)
    idx = np.flatnonzero(valid)
    t = z['t'][idx]; bid = z['bid'][idx]; ask = z['ask'][idx]
    mid2 = bid + ask
    spread = ask - bid
    # invalid-book gaps (as callback ranges) for flagging
    inv_t = z['t'][~valid]
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    summary = {}
    for K in THRESHOLDS:
        rows = []
        for i0, i_s, d in detect(t, mid2, K):
            t0, ts = int(t[i0]), int(t[i_s])
            r = dict(K=K, t0_s=t0 / 1e6, start_s=ts / 1e6, dir=d, dur_ms=(t0 - ts) / 1e3,
                     move_ticks=d * (mid2[i0] - mid2[i_s]) / 2, spread_t0=int(spread[i0]),
                     max_spread=int(spread[i_s:i0 + 1].max()),
                     invalid_rows=int(((inv_t >= ts) & (inv_t <= t0)).sum()),
                     mid_start=mid2[i_s] / 2, mid_t0=mid2[i0] / 2)
            for h in HORIZONS:
                j = np.searchsorted(t, t0 + int(h * 1e6), side='right') - 1
                censored = t0 + h * 1e6 > t[-1]
                r[f'cont_{h}s'] = None if censored else float(d * (mid2[j] - mid2[i0]) / 2)
            # max further extension within 5 s (how far the peak ran)
            j5 = np.searchsorted(t, t0 + 5_000_000, side='right')
            seg = mid2[i0:j5]
            r['ext_5s'] = float((seg.max() - mid2[i0]) / 2 if d > 0 else (mid2[i0] - seg.min()) / 2)
            r['vacuum'] = bool(r['max_spread'] >= 5 or r['invalid_rows'] > 0)
            rows.append(r)
        (out / f'events_K{K}.json').write_text(json.dumps(rows, indent=0))
        c1 = [r['cont_1s'] for r in rows if r['cont_1s'] is not None]
        c30 = [r['cont_30s'] for r in rows if r['cont_30s'] is not None]
        summary[K] = dict(n=len(rows), up=sum(r['dir'] > 0 for r in rows),
                          h1=sum(r['t0_s'] < 1800 for r in rows),
                          vacuum=sum(r['vacuum'] for r in rows),
                          med_dur_ms=float(np.median([r['dur_ms'] for r in rows])) if rows else None,
                          mean_cont_1s=float(np.mean(c1)) if c1 else None,
                          mean_cont_5s=float(np.mean([r['cont_5s'] for r in rows if r['cont_5s'] is not None])) if rows else None,
                          mean_cont_30s=float(np.mean(c30)) if c30 else None,
                          mean_ext_5s=float(np.mean([r['ext_5s'] for r in rows])) if rows else None)
    (out / 'summary.json').write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == '__main__':
    main(*sys.argv[1:])
