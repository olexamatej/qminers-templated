"""Per-jump anatomy: pre/post PnL split, takeable continuation, precursor inserts.

uv run python research/r3_peaks_20261108/scripts/anatomy.py <bbo.npz> <catalog_dir>
Train rows only (row i <-> callback i; state before row i = callback i-1).
"""
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
from scorecard import curve, MODELS

END = 3600.0


def main(npz, cat):
    z = np.load(npz); t = z['t']; bid = z['bid']; ask = z['ask']; aq = z['aq']; bq = z['bq']
    n = len(t)
    df = pd.read_csv('data/round3.csv', nrows=n)
    assert (np.round(df.Time.values * 1e6).astype(np.int64) == t).all()
    pb = np.r_[-1, bid[:-1]]; pa = np.r_[-1, ask[:-1]]
    g = (df.Operation.values == 'Insert') & (df.Lifespan.values == 'G')
    side = df.Side.values; px = df.Price.fillna(0).values.astype(np.int64); vol = df.Volume.fillna(0).values
    # depth behind own best (positive = behind); direction the price tends to move (toward order)
    behind = np.where(side == 'B', pb - px, px - pa)
    deep = g & (pb > 0) & (pa > 0) & (behind >= 8) & (vol < 1000)
    ddir = np.where(side == 'B', -1, 1)  # deep buy far below -> price goes down
    dt = t[deep] / 1e6; dd = ddir[deep]; dbeh = behind[deep]
    incs = {m: curve(r) for m, r in MODELS.items()}
    rep = {}
    for K in (10, 15, 30):
        ev = json.loads((Path(cat) / f'events_K{K}.json').read_text())
        pre = {m: 0.0 for m in incs}; post = {m: 0.0 for m in incs}
        lead, hit, take = [], 0, {h: [] for h in (0.2, 1, 3, 5)}
        for e in ev:
            t0, ts, d = e['t0_s'], e['start_s'], e['dir']
            # 1 s increments: pre = (t0-2, t0], post = (t0, t0+5]
            for m, inc in incs.items():
                s0 = int(np.ceil(t0))
                pre[m] += inc[max(1, s0 - 1):s0 + 1].sum()
                post[m] += inc[s0 + 1:min(s0 + 6, len(inc))].sum()
            # precursor: same-direction deep insert in [start-1 s, t0]
            j = (dt >= ts - 1.0) & (dt <= t0) & (dd == d)
            if j.any():
                hit += 1; lead.append(t0 - dt[j][0])
            # takeable: IOC at touch, state at t0+5 ms; exit at opposite touch at t0+h
            i = np.searchsorted(t, int(t0 * 1e6) + 5000, side='right') - 1
            entry = ask[i] if d > 0 else bid[i]
            for h in take:
                if t0 + h >= END: continue
                k = np.searchsorted(t, int((t0 + h) * 1e6), side='right') - 1
                ex = bid[k] if d > 0 else ask[k]
                if entry > 0 and ex > 0:
                    take[h].append(d * (ex - entry))
        rep[K] = dict(
            n=len(ev),
            pnl_pre=dict((m, round(v)) for m, v in pre.items()),
            pnl_post=dict((m, round(v)) for m, v in post.items()),
            precursor_cover=f'{hit}/{len(ev)}', precursor_lead_med_ms=round(1e3 * np.median(lead)) if lead else None,
            take_ticks_per_lot={str(h): dict(mean=round(float(np.mean(v)), 2), pos=f'{sum(x > 0 for x in v)}/{len(v)}') for h, v in take.items()})
    # precursor precision: deep inserts followed by a K10 jump start within 1 s, same direction
    ev10 = json.loads((Path(cat) / 'events_K10.json').read_text())
    st = np.array([e['start_s'] for e in ev10]); t0a = np.array([e['t0_s'] for e in ev10]); dr = np.array([e['dir'] for e in ev10])
    for lo in (8, 12, 20):
        sel = dbeh >= lo
        prec = sum(((t0a >= x) & (st <= x + 1.0) & (dr == y)).any() for x, y in zip(dt[sel], dd[sel]))
        rep[f'deep{lo}_precision_K10_1s'] = f'{prec}/{int(sel.sum())}'
    print(json.dumps(rep, indent=1))
    (Path(cat) / 'anatomy.json').write_text(json.dumps(rep, indent=1))


if __name__ == '__main__':
    main(*sys.argv[1:])
