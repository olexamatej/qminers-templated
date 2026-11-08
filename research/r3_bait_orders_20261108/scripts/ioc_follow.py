"""R3 TRAIN. Online-observable large-IOC signal: executed size per taker id (what a strategy sees in `trades`).
After seeing it, (a) follow with an IOC 5 ms later at the then-opposite touch, (b) the mid drift from +5 ms that a
passive quote on the hit side would face. Ticks per lot, + = good for the follower. usage: ioc_follow.py <inserts.npz>"""
import sys, numpy as np, pandas as pd
d = dict(np.load(sys.argv[1]))
Rt, bb, ba = d['R_t'], d['R_bb'], d['R_ba']
ok = (bb > 0) & (ba > 0); Mt = Rt[ok]; Mb = bb[ok]; Ma = ba[ok]; Mm = (Mb + Ma) / 2.0
def at(ts, arr): return arr[np.clip(np.searchsorted(Mt, ts, side='right') - 1, 0, len(arr) - 1)]
t = pd.DataFrame(dict(t=d['T_t'], k=d['T_taker'], q=d['T_q'], buy=d['T_buy'], px=d['T_px']))
g = t.groupby('k').agg(t=('t', 'first'), q=('q', 'sum'), buy=('buy', 'first'), last_px=('px', 'max'), first_px=('px', 'min'))
g['s'] = np.where(g.buy, 1, -1)
g['levels'] = (g.last_px - g.first_px).abs()            # price levels swept by the IOC (0 = single level)
te = g.t.values + 0.005
entry = np.where(g.s > 0, at(te, Ma), at(te, Mb))         # our follow IOC at the opposite touch after +5 ms
m5 = at(te, Mm)
H = (0.25, 1.0, 5.0, 10.0)
rows = []
for lo, hi in ((1, 60), (60, 150), (150, 300), (300, 600), (600, 10**9)):
    m = (g.q >= lo) & (g.q < hi)
    r = dict(executed=f'[{lo},{hi if hi < 10**9 else "inf"})', n=int(m.sum()), per_min=round(m.sum() / 60, 1),
             sweep_share=round(float((g.levels[m] > 0).mean()), 2))
    for h in H:
        r[f'follow@{h:g}s'] = round(float(np.mean(g.s[m] * (at(g.t[m].values + h, Mm) - entry[m]))), 2)
    for h in (1.0, 10.0):
        r[f'drift@{h:g}s'] = round(float(np.mean(g.s[m] * (at(g.t[m].values + h, Mm) - m5[m]))), 2)
    rows.append(r)
pd.set_option('display.width', 220)
print('per IOC (equal weight). follow = IOC at opposite touch 5 ms after the trade, marked at mid; drift = mid move from +5 ms')
print(pd.DataFrame(rows).to_string(index=False))
# robustness of the best bucket over time: first vs second half of train
for lo in (150, 300):
    m = g.q >= lo
    for a, b in ((0, 1800), (1800, 3600)):
        mm = m & (g.t >= a) & (g.t < b)
        print(f'executed >= {lo}, [{a},{b}) s: n={int(mm.sum())}, follow@1s {np.mean(g.s[mm] * (at(g.t[mm].values + 1, Mm) - entry[mm])):+.2f}, '
              f'drift@1s {np.mean(g.s[mm] * (at(g.t[mm].values + 1, Mm) - m5[mm])):+.2f}, median follow@1s {np.median(g.s[mm] * (at(g.t[mm].values + 1, Mm) - entry[mm])):+.2f}')
