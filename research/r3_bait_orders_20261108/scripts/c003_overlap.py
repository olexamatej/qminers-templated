"""How much of the large-IOC follow signal does C003 already trade? Share of large-IOC events (executed >= X) that C003
follows with a same-direction take within 50 ms, and what C003's quotes on the hit side do. usage: c003_overlap.py <inserts.npz> <c003 trades.csv>"""
import sys, numpy as np, pandas as pd
d = dict(np.load(sys.argv[1])); tr = pd.read_csv(sys.argv[2], dtype={'taker_order_id': str, 'maker_order_id': str})
t = pd.DataFrame(dict(t=d['T_t'], k=d['T_taker'], q=d['T_q'], buy=d['T_buy']))
g = t.groupby('k').agg(t=('t', 'first'), q=('q', 'sum'), buy=('buy', 'first')); g['s'] = np.where(g.buy, 1, -1)
u = tr[(tr.taker_owner == 'user') | (tr.maker_owner == 'user')].copy(); u['t'] = u.timestamp_us / 1e6
u['sgn'] = np.where(u.maker_owner == 'user', np.where(u.taker_side == 'A', 1, -1), np.where(u.taker_side == 'B', 1, -1))
tk = u[u.taker_owner == 'user']; ps = u[u.maker_owner == 'user']
for X in (300, 600):
    ev = g[g.q >= X]
    fol = np.array([((tk.t > e.t) & (tk.t <= e.t + 0.05) & (tk.sgn == e.s)).any() for e in ev.itertuples()])
    # passive fills of C003 on the hit side (it sold into a big buy or bought into a big sell) within 1 s after
    hit = np.array([int(ps[(ps.t > e.t) & (ps.t <= e.t + 1.0) & (ps.sgn == -e.s)].quantity.sum()) for e in ev.itertuples()])
    print(f'executed >= {X}: {len(ev)} events; C003 follows with a same-direction take within 50 ms: {fol.mean()*100:.1f}%; '
          f'C003 passive lots filled AGAINST the flow within 1 s after: {hit.sum()} (in {(hit > 0).mean()*100:.1f}% of events)')
# markout of C003 passive fills that come within 1 s after a large IOC and against its direction, vs all other passive
if len(sys.argv) > 3:
    f = pd.read_pickle(sys.argv[3]); p = f[f.passive].copy()
    for X in (300, 600):
        ev = g[g.q >= X].sort_values('t'); et = ev.t.values; es = ev.s.values
        j = np.searchsorted(et, p.t.values, side='left') - 1          # last large IOC strictly before the fill
        jj = np.clip(j, 0, None)
        after = (j >= 0) & (p.t.values - et[jj] <= 1.0) & (p.t.values > et[jj]) & (p.sgn.values == -es[jj])
        for name, m in (('after large IOC, against it', after), ('all other passive', ~after)):
            x = p[m]
            print(f'  X={X} {name:28s} lots {int(x.lots.sum()):>7}  ticks/lot @1s {x["m1.0"].sum()/x.lots.sum():+.2f}  @5s {x["m5.0"].sum()/x.lots.sum():+.2f}  '
                  f'@30s {x["m30.0"].sum()/x.lots.sum():+.2f}   PnL@1s {x["m1.0"].sum():+.0f}')
