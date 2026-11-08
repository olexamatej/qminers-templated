"""R3 TRAIN ONLY. Treat each order class as one participant: inventory, cash and PnL from its own tape fills.
Every tape trade is IOC taker vs resting LIMIT maker, so maker classes come from how the resting order was placed and
taker classes from IOC size. usage: bot_inventory.py <inserts.npz> [out.npz]"""
import sys, numpy as np, pandas as pd
d = dict(np.load(sys.argv[1])); out = sys.argv[2] if len(sys.argv) > 2 else '/tmp/r3bait/bot_inv.npz'
It, side, px, vol, ioc, taken, row = d['I_t'], d['I_side'], d['I_px'], d['I_vol'], d['I_ioc'], d['I_taken'], d['I_row']
Rt, pbb, pba = d['R_t'], d['R_pbb'], d['R_pba']
n = len(It); s = np.where(side, 1, -1)
own = np.where(side, d['I_bb'], d['I_ba']); rel = (px - own) * s
# trap flag: resting LIMIT at a price the opposite touch held within 50 ms (vectorised per order via running extremes)
W = 0.05
trap = np.zeros(n, bool)
lim = np.nonzero((~ioc) & (taken == 0))[0]
for k in lim:
    r = row[k]; lo = np.searchsorted(Rt, It[k] - W, side='left')
    seg = (pba if side[k] else pbb)[lo:r + 1]
    seg = seg[seg > 0]
    if len(seg) and ((seg.min() <= px[k]) if side[k] else (seg.max() >= px[k])):
        trap[k] = True
cls = np.full(n, '', dtype=object)
L = (~ioc) & (taken == 0)
cls[L & trap] = 'M trap-refill'
cls[L & ~trap & (rel > 0)] = 'M improve'
cls[L & ~trap & (rel == 0)] = 'M join'
cls[L & ~trap & (rel < 0) & (rel >= -2)] = 'M behind 1-2'
cls[L & ~trap & (rel < -2) & (rel > -20)] = 'M behind 3-19'
cls[L & ~trap & (rel <= -20)] = 'M deep >=20'
med = np.median(vol[ioc])
cls[ioc & (vol <= med)] = 'T IOC small'
cls[ioc & (vol > med)] = 'T IOC large'
# fills: maker side = opposite of taker
Tt, Tp, Tq, Tk, Tm, Tb = d['T_t'], d['T_px'], d['T_q'], d['T_taker'], d['T_maker'], d['T_buy']
tsg = np.where(Tb, 1, -1)
rec = []
for who, idx, sg in (('taker', Tk, tsg), ('maker', Tm, -tsg)):
    rec.append(pd.DataFrame(dict(t=Tt, cls=cls[idx], dq=sg * Tq, dc=-sg * Tq * Tp)))
f = pd.concat(rec).sort_values('t', kind='stable')
ok = (d['R_bb'] > 0) & (d['R_ba'] > 0); Mt = Rt[ok]; Mm = ((d['R_bb'] + d['R_ba']) / 2.0)[ok]
grid = np.arange(1.0, 3600.0, 1.0); mg = Mm[np.searchsorted(Mt, grid, side='right') - 1]
classes = sorted(c for c in set(cls) if c)
inv = {}; rows = []
for c in classes:
    x = f[f.cls == c]
    q = np.cumsum(x.dq.values); cash = np.cumsum(x.dc.values)
    j = np.searchsorted(x.t.values, grid, side='right') - 1
    ig = np.where(j >= 0, q[np.clip(j, 0, None)], 0); cg = np.where(j >= 0, cash[np.clip(j, 0, None)], 0)
    inv[c] = ig
    pnl = cg + ig * mg
    dm1 = np.r_[mg[1:] - mg[:-1], np.nan]; dm10 = np.r_[mg[10:] - mg[:-10], [np.nan] * 10]
    v = np.isfinite(dm10)
    di = np.diff(ig); ac = np.corrcoef(ig[:-1] - ig.mean(), ig[1:] - ig.mean())[0, 1] if ig.std() > 0 else np.nan
    rows.append(dict(cls=c, orders=int((cls == c).sum()), traded=int(np.abs(x.dq).sum()), inv_end=int(ig[-1]),
                     inv_min=int(ig.min()), inv_max=int(ig.max()), inv_std=round(ig.std()),
                     ac1s=round(ac, 4), halflife_s=round(np.log(0.5) / np.log(ac)) if 0 < ac < 1 else np.inf,
                     pnl_end=round(pnl[-1]), pnl_per_lot=round(pnl[-1] / max(1, np.abs(x.dq).sum()), 3),
                     corr_inv_dm1=round(np.corrcoef(ig[v], dm1[v])[0, 1], 3), corr_inv_dm10=round(np.corrcoef(ig[v], dm10[v])[0, 1], 3),
                     corr_inv_mid=round(np.corrcoef(ig, mg)[0, 1], 3)))
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 30)
df = pd.DataFrame(rows).set_index('cls'); print(df.to_string())
print(f'\nIOC size split at median {med:.0f} lots; trap window {W*1e3:.0f} ms; inventory sampled each second on [1, 3599] s.')
np.savez_compressed(out, grid=grid, mid=mg, cls=np.array(classes), inv=np.array([inv[c] for c in classes]), ins_cls=cls.astype(str))
