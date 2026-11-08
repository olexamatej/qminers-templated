"""Trace follow takes in a continuous replay of the follow variant vs C003: fill rate, markout of the follow fills,
and how long the extra position survives. usage: follow_trace.py <inserts.npz> <follow run dir> <c003 run dir> [X=600]"""
import sys, json, numpy as np, pandas as pd
d = dict(np.load(sys.argv[1])); F, B = sys.argv[2], sys.argv[3]; X = int(sys.argv[4]) if len(sys.argv) > 4 else 600
ok = (d['R_bb'] > 0) & (d['R_ba'] > 0); Mt = d['R_t'][ok]; Mm = ((d['R_bb'] + d['R_ba']) / 2.0)[ok]
def mid_at(ts): return Mm[np.clip(np.searchsorted(Mt, ts, side='right') - 1, 0, len(Mm) - 1)]
t = pd.DataFrame(dict(t=d['T_t'], k=d['T_taker'], q=d['T_q'], buy=d['T_buy']))
g = t.groupby('k').agg(t=('t', 'first'), q=('q', 'sum'), buy=('buy', 'first')); ev = g[g.q >= X].copy(); ev['s'] = np.where(ev.buy, 1, -1)
evt = dict(zip((ev.t * 1e6).round().astype(np.int64), ev.s))
def load(dr):
    tr = pd.read_csv(f'{dr}/trades.csv', dtype={'taker_order_id': str, 'maker_order_id': str})
    u = tr[(tr.taker_owner == 'user') | (tr.maker_owner == 'user')].copy(); u['t'] = u.timestamp_us / 1e6
    u['sgn'] = np.where(u.maker_owner == 'user', np.where(u.taker_side == 'A', 1, -1), np.where(u.taker_side == 'B', 1, -1))
    u = u.sort_values('t', kind='stable'); u['inv'] = (u.sgn * u.quantity).cumsum(); return u
uF, uB = load(F), load(B)
def inv_at(u, ts):
    j = np.searchsorted(u.t.values, ts, side='left') - 1; return np.where(j >= 0, u.inv.values[np.clip(j, 0, None)], 0)
subs = []
for line in open(f'{F}/run.jsonl'):
    if '"strategy_order_submitted"' in line:
        j = json.loads(line); p = j['payload']; r = p['request']
        if r['order_type'] == 'ioc' and j['timestamp_us'] in evt:
            s = 1 if r['side'] == 'B' else -1
            if s == evt[j['timestamp_us']]:
                subs.append((j['timestamp_us'] / 1e6, p['order_id'], s, r['quantity'], r['price']))
fo = pd.DataFrame(subs, columns=['t', 'oid', 's', 'req', 'px'])
fills = uF[uF.taker_owner == 'user'].groupby('taker_order_id').agg(fq=('quantity', 'sum'), vw=('price', lambda p: np.average(p, weights=uF.loc[p.index, 'quantity'])))
fo = fo.join(fills, on='oid'); fo['fq'] = fo.fq.fillna(0)
f = fo[fo.fq > 0].copy()
print(f'trigger events (executed >= {X}): {len(ev)}; follow-direction IOCs sent at trigger callbacks: {len(fo)}; filled: {len(f)}; '
      f'requested {int(fo.req.sum())} lots, filled {int(fo.fq.sum())} ({fo.fq.sum() / max(1, fo.req.sum()) * 100:.0f}%)')
H = (1, 2, 5, 10, 30, 60)
print('follow fills, ticks/lot vs mid (lot-weighted):', '  '.join(f'{h}s {np.average(f.s * (mid_at(f.t.values + h) - f.vw), weights=f.fq):+.2f}' for h in H))
print('extra position vs C003, in follow direction (mean lots):')
for h in (0.005, 0.5, 1, 2, 5, 10, 30, 60):
    xf = f.s * inv_at(uF, f.t.values + h); xb = f.s * inv_at(uB, f.t.values + h)
    print(f'   +{h:>5}s  follow variant {np.mean(xf):+7.1f}   C003 {np.mean(xb):+7.1f}   difference {np.mean(xf - xb):+7.1f}')
pre = f.s * inv_at(uF, f.t.values - 1e-6)
print('position before the follow (in follow direction):', pd.cut(pre, [-1000, -100, -1, 0, 99, 1000], labels=['-100', 'against', 'flat', 'with', '+100']).value_counts().sort_index().to_dict())
