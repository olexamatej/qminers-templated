"""R3 TRAIN. Anatomy of the large-IOC follow signal (online-observable executed size per taker id).
Decay profile and conditioning, each checked on both train halves. usage: ioc_anatomy.py <inserts.npz> [X=300]"""
import sys, numpy as np, pandas as pd
d = dict(np.load(sys.argv[1])); X = int(sys.argv[2]) if len(sys.argv) > 2 else 300
Rt, bb, ba = d['R_t'], d['R_bb'], d['R_ba']
ok = (bb > 0) & (ba > 0); Mt = Rt[ok]; Mb = bb[ok]; Ma = ba[ok]; Mm = (Mb + Ma) / 2.0
def at(ts, arr): return arr[np.clip(np.searchsorted(Mt, ts, side='right') - 1, 0, len(arr) - 1)]
t = pd.DataFrame(dict(t=d['T_t'], k=d['T_taker'], q=d['T_q'], buy=d['T_buy'], px=d['T_px']))
g = t.groupby('k').agg(t=('t', 'first'), q=('q', 'sum'), buy=('buy', 'first'), hi=('px', 'max'), lo=('px', 'min')).sort_values('t')
g['s'] = np.where(g.buy, 1, -1); g['levels'] = g.hi - g.lo
g['spread0'] = (d['I_ba'] - d['I_bb'])[g.index.values]
te = g.t.values + 0.005
g['entry'] = np.where(g.s > 0, at(te, Ma), at(te, Mb)); g['m5'] = at(te, Mm)
g['spread5'] = at(te, Ma) - at(te, Mb)
g['tr1'] = g.s * (at(g.t.values - 1e-6, Mm) - at(g.t.values - 1.0, Mm))     # prior 1 s move in IOC direction
g['tr10'] = g.s * (at(g.t.values - 1e-6, Mm) - at(g.t.values - 10.0, Mm))
big = g[g.q >= X].copy()
# same-direction large IOCs in the previous 1 s (burst) and time since previous large IOC
tt = big.t.values; ss = big.s.values
big['burst1s'] = [int(((tt >= x - 1) & (tt < x) & (ss == s)).sum()) for x, s in zip(tt, ss)]
big['opp1s'] = [int(((tt >= x - 1) & (tt < x) & (ss != s)).sum()) for x, s in zip(tt, ss)]
H = (0.05, 0.1, 0.25, 0.5, 1.0, 2.0, 5.0, 10.0, 30.0)
for h in H:
    big[f'f{h:g}'] = big.s * (at(big.t.values + h, Mm) - big.entry)
big['half'] = np.where(big.t < 1800, 'H1', 'H2')
print(f'== executed >= {X}: {len(big)} events ({len(big)/60:.1f}/min). Follow = IOC at opposite touch +5 ms, marked at mid (ticks/lot, per event)')
print('decay:', '  '.join(f'{h:g}s {big[f"f{h:g}"].mean():+.2f}' for h in H))
print('decay H1:', '  '.join(f'{h:g}s {big[big.half=="H1"][f"f{h:g}"].mean():+.2f}' for h in H))
print('decay H2:', '  '.join(f'{h:g}s {big[big.half=="H2"][f"f{h:g}"].mean():+.2f}' for h in H))
def tab(col, bins=None, labels=None):
    x = big.copy(); x['b'] = pd.cut(x[col], bins, labels=labels) if bins is not None else x[col]
    o = x.groupby(['b'], observed=True).apply(lambda z: pd.Series(dict(n=len(z), f1=z['f1'].mean(), se=z['f1'].std() / np.sqrt(len(z)),
        H1=z[z.half == 'H1']['f1'].mean(), H2=z[z.half == 'H2']['f1'].mean(), f5=z['f5'].mean(), f10=z['f10'].mean())), include_groups=False)
    print(f'\n-- by {col} (f1 = follow @1 s; se; per half; @5 s; @10 s)'); print(o.round(2).to_string())
tab('levels', [-1, 0, 1, 3, 1000], ['1 level', '2 levels', '3-4', '5+'])
tab('spread5', [-100, 1, 2, 3, 1000], ['1', '2', '3', '4+'])
tab('tr1', [-1000, -2, -0.5, 0.5, 2, 1000], ['against <=-2', 'against', 'flat', 'with', 'with >=2'])
tab('tr10', [-1000, -5, -1, 1, 5, 1000], ['against <=-5', 'against', 'flat', 'with', 'with >=5'])
tab('burst1s', [-1, 0, 1, 1000], ['first', '1 before', '2+ before'])
tab('opp1s', [-1, 0, 1000], ['no opposite', 'opposite in 1 s'])
tab('q', [X - 1, 450, 600, 1000, 10**9], [f'{X}-449', '450-599', '600-999', '1000+'])
big.to_pickle(f'/tmp/r3bait/big_ioc_{X}.pkl')
