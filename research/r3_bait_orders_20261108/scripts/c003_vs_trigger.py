"""C003 inventory at follow-trigger events (continuous train replay) and the mid move it rides over the next 2 s.
usage: c003_vs_trigger.py <inserts.npz> <c003 trades.csv>"""
import sys, numpy as np, pandas as pd
d = dict(np.load(sys.argv[1])); tr = pd.read_csv(sys.argv[2], dtype={'taker_order_id': str, 'maker_order_id': str})
ok = (d['R_bb'] > 0) & (d['R_ba'] > 0); Mt = d['R_t'][ok]; Mm = ((d['R_bb'] + d['R_ba']) / 2.0)[ok]
def mid_at(ts): return Mm[np.clip(np.searchsorted(Mt, ts, side='right') - 1, 0, len(Mm) - 1)]
t = pd.DataFrame(dict(t=d['T_t'], k=d['T_taker'], q=d['T_q'], buy=d['T_buy'], px=d['T_px']))
g = t.groupby('k').agg(t=('t', 'first'), q=('q', 'sum'), buy=('buy', 'first'), hi=('px', 'max'), lo=('px', 'min'))
g['s'] = np.where(g.buy, 1, -1); g['lv'] = g.hi - g.lo
u = tr[(tr.taker_owner == 'user') | (tr.maker_owner == 'user')].copy(); u['t'] = u.timestamp_us / 1e6
u['sgn'] = np.where(u.maker_owner == 'user', np.where(u.taker_side == 'A', 1, -1), np.where(u.taker_side == 'B', 1, -1))
u = u.sort_values('t'); u['inv'] = (u.sgn * u.quantity).cumsum()
ut, ui = u.t.values, u.inv.values
def inv_at(ts):
    j = np.searchsorted(ut, ts, side='left') - 1; return np.where(j >= 0, ui[np.clip(j, 0, None)], 0)
for name, m in (('executed >= 600', g.q >= 600), ('sweep 3+ levels, >= 300', (g.q >= 300) & (g.lv >= 2))):
    e = g[m].copy(); e['inv'] = inv_at(e.t.values); e['w'] = e.s * e.inv
    e['inv2'] = inv_at(e.t.values + 2.0)
    e['dm2'] = e.s * (mid_at(e.t.values + 2.0) - mid_at(e.t.values + 0.005))
    b = pd.cut(e.w, [-1000, -100, -1, 0, 99, 1000], labels=['against at -100', 'against', 'flat', 'with', 'with at +100'])
    o = e.groupby(b, observed=True).agg(n=('w', 'size'), drift2s=('dm2', 'mean'), inv_with_after2s=('inv2', lambda x: np.mean(e.loc[x.index, 's'] * x)))
    print(f'== {name}: {len(e)} events. C003 position relative to the IOC direction just before it:')
    print(o.round(2).to_string())
