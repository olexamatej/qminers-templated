"""Where does the follow variant lose vs C003? (1) per-second PnL difference inside vs outside the 10 s after trigger
events; (2) how each run acquires follow-direction lots in the 2 s after events (passive vs taker, price vs mid at the
event). usage: follow_cost.py <inserts.npz> <variant dir> <c003 dir> [X=600]"""
import sys, numpy as np, pandas as pd
d = dict(np.load(sys.argv[1])); F, B = sys.argv[2], sys.argv[3]; X = int(sys.argv[4]) if len(sys.argv) > 4 else 600
ok = (d['R_bb'] > 0) & (d['R_ba'] > 0); Mt = d['R_t'][ok]; Mm = ((d['R_bb'] + d['R_ba']) / 2.0)[ok]
def mid_at(ts): return Mm[np.clip(np.searchsorted(Mt, ts, side='right') - 1, 0, len(Mm) - 1)]
t = pd.DataFrame(dict(t=d['T_t'], k=d['T_taker'], q=d['T_q'], buy=d['T_buy']))
g = t.groupby('k').agg(t=('t', 'first'), q=('q', 'sum'), buy=('buy', 'first')); ev = g[g.q >= X].sort_values('t'); es = np.where(ev.buy, 1, -1); et = ev.t.values
pf = pd.read_csv(f'{F}/pnl.csv').set_index('elapsed_s').pnl; pb = pd.read_csv(f'{B}/pnl.csv').set_index('elapsed_s').pnl
dd = (pf - pb).diff().dropna(); sec = dd.index.values
inside = np.array([((et > s - 1 - 10) & (et <= s)).any() for s in sec])   # second s overlaps (event, event+10 s]
print(f'PnL difference (variant - C003): total {dd.sum():+.0f}; in seconds within 10 s after an event {dd[inside].sum():+.0f} '
      f'({inside.mean()*100:.0f}% of seconds); elsewhere {dd[~inside].sum():+.0f}')
def comp(dr):
    tr = pd.read_csv(f'{dr}/trades.csv', dtype={'taker_order_id': str, 'maker_order_id': str})
    u = tr[(tr.taker_owner == 'user') | (tr.maker_owner == 'user')].copy(); u['t'] = u.timestamp_us / 1e6
    u['sgn'] = np.where(u.maker_owner == 'user', np.where(u.taker_side == 'A', 1, -1), np.where(u.taker_side == 'B', 1, -1))
    u['role'] = np.where(u.maker_owner == 'user', 'passive', 'taker')
    j = np.searchsorted(et, u.t.values, side='left') - 1; jj = np.clip(j, 0, None)
    w = (j >= 0) & (u.t.values - et[jj] <= 2.0) & (u.t.values >= et[jj])
    x = u[w].copy(); x['es'] = es[jj[w]]; x['dir'] = np.where(x.sgn == x.es, 'with flow', 'against flow')
    x['cost'] = x.sgn * (x.price - mid_at(et[jj[w]]))          # paid vs mid at the event (+ = paid up)
    x['m2'] = x.sgn * (mid_at(et[jj[w]] + 2.0) - x.price)      # value at event + 2 s
    o = x.groupby(['dir', 'role']).apply(lambda z: pd.Series(dict(lots=int(z.quantity.sum()), paid_vs_event_mid=np.average(z.cost, weights=z.quantity),
                                                                     pnl_at_2s=float((z.m2 * z.quantity).sum()))), include_groups=False)
    return o
for name, dr in (('C003', B), ('variant', F)):
    print(f'\n{name}: fills within 2 s after events'); print(comp(dr).round(2).to_string())
