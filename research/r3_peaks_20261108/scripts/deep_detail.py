"""List deep>=12 insert clusters: touch qty at +5 ms, edge, next K10 jump timing.

uv run python research/r3_peaks_20261108/scripts/deep_detail.py <bbo.npz> <catalog_dir>
"""
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd

z = np.load(sys.argv[1]); t = z['t']; bid = z['bid']; ask = z['ask']; bq = z['bq']; aq = z['aq']
n = len(t); df = pd.read_csv('data/round3.csv', nrows=n)
ev = json.loads((Path(sys.argv[2]) / 'events_K10.json').read_text())
pb = np.r_[-1, bid[:-1]]; pa = np.r_[-1, ask[:-1]]
side = df.Side.values; px = df.Price.fillna(0).values.astype(np.int64); vol = df.Volume.fillna(0).values
g = (df.Operation.values == 'Insert') & (df.Lifespan.values == 'G')
behind = np.where(side == 'B', pb - px, px - pa)
sel = np.flatnonzero(g & (pb > 0) & (pa > 0) & (pa - pb <= 2) & (vol < 1000) & (behind >= 12))
rows, last = [], {1: -9, -1: -9}
for i in sel:
    x = t[i] / 1e6; d = -1 if side[i] == 'B' else 1
    if x - last[d] < 1.0:
        last[d] = x; continue
    last[d] = x
    j = np.searchsorted(t, t[i] + 5000, side='right') - 1
    k = np.searchsorted(t, t[i] + 1_000_000, side='right') - 1
    en = ask[j] if d > 0 else bid[j]; q = aq[j] if d > 0 else bq[j]
    ex = bid[k] if d > 0 else ask[k]
    nxt = [e for e in ev if e['dir'] == d and e['t0_s'] >= x - 0.5][:1]
    rows.append(dict(t=round(x, 3), dir=d, behind=int(behind[i]), lots=int(vol[i]), spread_before=int(pa[i] - pb[i]),
                     touch_moved_5ms=int(d * (en - (pa[i] if d > 0 else pb[i]))), touch_qty_5ms=int(q),
                     edge_1s=int(d * (ex - en)),
                     jump=(f"t0+{nxt[0]['t0_s'] - x:.2f}s {nxt[0]['move_ticks']:.0f}t" if nxt and nxt[0]['t0_s'] - x < 3 else '-')))
print(pd.DataFrame(rows).to_string(index=False))
