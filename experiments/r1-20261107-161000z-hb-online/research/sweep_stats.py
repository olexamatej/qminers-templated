"""Clustering of large aggressive trades (self-excitation) on the no-trade tape.

    uv run python <this> /abs/logs/hladder/tape_rich.npz

For each side, P(an aggressive event of >= S lots on that side within the next W ms) unconditionally
and conditional on a recent large event on the same side / recent flow, to judge whether a sweep
predictor could add information beyond HB3's flow features.
"""
import sys

import numpy as np

z = np.load(sys.argv[1])
d = z['data']
cols = list(z['columns'])
c = {k: d[:, i] for i, k in enumerate(cols)}
ts = c['ts']
for side in ('sv', 'bv'):
    v = c[side]
    for S in (200, 500):
        big = np.where(v >= S)[0]
        tb = ts[big]
        for W in (50_000, 200_000, 1_000_000):
            # unconditional: sample all events
            nxt = np.searchsorted(tb, ts, side='right')
            has = (nxt < len(tb)) & (tb[np.minimum(nxt, len(tb) - 1)] <= ts + W)
            # conditional on a big event on the same side within the previous W
            prv = np.searchsorted(tb, ts, side='right') - 1
            rec = (prv >= 0) & (ts - tb[np.maximum(prv, 0)] <= W)
            print(f'{side} S>={S} W={W // 1000}ms P(big next)={has.mean():.4f} | after big: {has[rec].mean():.4f} '
                  f'| no recent big: {has[~rec].mean():.4f} (recent share {rec.mean():.3f})', flush=True)
