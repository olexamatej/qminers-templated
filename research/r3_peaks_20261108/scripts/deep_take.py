"""Takeable edge after a deep G insert (>= N ticks behind own best, < 1000 lots).

uv run python research/r3_peaks_20261108/scripts/deep_take.py <bbo.npz> <catalog_dir>
IOC at the touch in the predicted direction using state at insert+5 ms; exit at the
opposite touch at +h. Ignores depth beyond touch and our own impact: an upper bound
per first lot. Clusters: one trigger per 1 s per direction. Base rate = random times.
"""
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd


def main(npz, cat):
    z = np.load(npz); t = z['t']; bid = z['bid']; ask = z['ask']; bq = z['bq']; aq = z['aq']
    n = len(t)
    df = pd.read_csv('data/round3.csv', nrows=n)
    pb = np.r_[-1, bid[:-1]]; pa = np.r_[-1, ask[:-1]]
    g = (df.Operation.values == 'Insert') & (df.Lifespan.values == 'G')
    side = df.Side.values; px = df.Price.fillna(0).values.astype(np.int64); vol = df.Volume.fillna(0).values
    behind = np.where(side == 'B', pb - px, px - pa)
    base = g & (pb > 0) & (pa > 0) & (pa - pb <= 2) & (vol < 1000)
    ev = json.loads((Path(cat) / 'events_K10.json').read_text())
    st = np.array([e['start_s'] for e in ev]); dr = np.array([e['dir'] for e in ev])
    out = {}

    def stats(ts, ds):
        r = {}
        for h in (0.2, 1, 3):
            v = []
            for x, d in zip(ts, ds):
                if x + h >= 3600: continue
                i = np.searchsorted(t, int(x * 1e6) + 5000, side='right') - 1
                k = np.searchsorted(t, int((x + h) * 1e6), side='right') - 1
                en = ask[i] if d > 0 else bid[i]; ex = bid[k] if d > 0 else ask[k]
                if en > 0 and ex > 0: v.append(d * (ex - en))
            v = np.array(v)
            r[str(h)] = round(float(v.mean()), 2) if len(v) else None
        lead = [st[(dr == d) & (st >= x - 0.5) & (st <= x + 1.0)] - x for x, d in zip(ts, ds)]
        r['jump_within_1s'] = round(float(np.mean([len(l) > 0 for l in lead])), 3)
        return r

    for lo in (8, 12, 20):
        sel = np.flatnonzero(base & (behind >= lo))
        ts, ds, last = [], [], {1: -9, -1: -9}
        for i in sel:
            x = t[i] / 1e6; d = -1 if side[i] == 'B' else 1
            if x - last[d] >= 1.0:
                ts.append(x); ds.append(d)
            last[d] = x
        ts = np.array(ts); ds = np.array(ds)
        h1 = ts < 1800
        out[f'deep>={lo}'] = dict(clusters=len(ts), all=stats(ts, ds), H1=stats(ts[h1], ds[h1]), H2=stats(ts[~h1], ds[~h1]))
    rng = np.random.default_rng(0)
    rt = np.sort(rng.uniform(1, 3599, 2000)); rd = rng.choice([-1, 1], 2000)
    out['random'] = stats(rt, rd)
    print(json.dumps(out, indent=1))
    (Path(cat) / 'deep_take.json').write_text(json.dumps(out, indent=1))


if __name__ == '__main__':
    main(*sys.argv[1:])
