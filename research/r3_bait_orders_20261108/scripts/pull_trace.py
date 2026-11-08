"""Pull variant vs C003: what happened to the inventory C003 would have unloaded into the flow, and horizon PnL.
usage: pull_trace.py <inserts.npz> <pull dir> <c003 dir> [X=600]"""
import sys, numpy as np, pandas as pd
d = dict(np.load(sys.argv[1])); F, B = sys.argv[2], sys.argv[3]; X = int(sys.argv[4]) if len(sys.argv) > 4 else 600
ok = (d['R_bb'] > 0) & (d['R_ba'] > 0); Mt = d['R_t'][ok]; Mm = ((d['R_bb'] + d['R_ba']) / 2.0)[ok]
def mid_at(ts): return Mm[np.clip(np.searchsorted(Mt, ts, side='right') - 1, 0, len(Mm) - 1)]
t = pd.DataFrame(dict(t=d['T_t'], k=d['T_taker'], q=d['T_q'], buy=d['T_buy']))
g = t.groupby('k').agg(t=('t', 'first'), q=('q', 'sum'), buy=('buy', 'first')); ev = g[g.q >= X].sort_values('t'); es = np.where(ev.buy, 1, -1); et = ev.t.values
def load(dr):
    tr = pd.read_csv(f'{dr}/trades.csv', dtype={'taker_order_id': str, 'maker_order_id': str})
    u = tr[(tr.taker_owner == 'user') | (tr.maker_owner == 'user')].copy(); u['t'] = u.timestamp_us / 1e6
    u['sgn'] = np.where(u.maker_owner == 'user', np.where(u.taker_side == 'A', 1, -1), np.where(u.taker_side == 'B', 1, -1))
    u = u.sort_values('t', kind='stable'); u['inv'] = (u.sgn * u.quantity).cumsum(); return u
uF, uB = load(F), load(B)
def inv_at(u, ts):
    j = np.searchsorted(u.t.values, ts, side='left') - 1; return np.where(j >= 0, u.inv.values[np.clip(j, 0, None)], 0)
pre = es * inv_at(uB, et - 1e-6)
for lab, m in (('C003 with flow (+1..+100) before', pre > 0), ('C003 against/flat before', pre <= 0)):
    print(f'== events where {lab}: {int(m.sum())}')
    for h in (0.5, 1, 2, 5, 10, 30):
        a = es[m] * inv_at(uF, et[m] + h); b = es[m] * inv_at(uB, et[m] + h)
        dm = es[m] * (mid_at(et[m] + h) - mid_at(et[m]))
        print(f'   +{h:>4}s  pull {a.mean():+6.1f}  C003 {b.mean():+6.1f}  extra {np.mean(a - b):+6.1f} lots   mid drift since event {dm.mean():+.2f}')
