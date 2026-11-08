"""Compare two fold replays (full logs) around a decisive second: market path, inventory, in-front quotes, fills.
usage: episode.py <inserts.npz> <dirA> <dirB> <T seconds> [pre=3] [post=2]"""
import sys, json, numpy as np, pandas as pd
d = dict(np.load(sys.argv[1])); A, B = sys.argv[2], sys.argv[3]; T = float(sys.argv[4])
pre = float(sys.argv[5]) if len(sys.argv) > 5 else 3.0; post = float(sys.argv[6]) if len(sys.argv) > 6 else 2.0
Rt, bb, ba = d['R_t'], d['R_bb'], d['R_ba']
def touch(ts):
    j = np.searchsorted(Rt, ts, side='right') - 1; return bb[j], ba[j]
def load(dr):
    tr = pd.read_csv(f'{dr}/trades.csv', dtype={'taker_order_id': str, 'maker_order_id': str})
    u = tr[(tr.taker_owner == 'user') | (tr.maker_owner == 'user')].copy(); u['t'] = u.timestamp_us / 1e6
    u['passive'] = u.maker_owner == 'user'
    u['sgn'] = np.where(u.passive, np.where(u.taker_side == 'A', 1, -1), np.where(u.taker_side == 'B', 1, -1))
    u['inv'] = (u.sgn * u.quantity).cumsum()
    subs = []
    for line in open(f'{dr}/run.jsonl'):
        if '"strategy_order_submitted"' in line:
            j = json.loads(line); p = j['payload']; r = p['request']
            subs.append((j['timestamp_us'] / 1e6, p['order_id'], r['side'], r['price'], r['quantity'], r['order_type']))
    s = pd.DataFrame(subs, columns=['t', 'oid', 'side', 'price', 'qty', 'type'])
    b1, a1 = zip(*[touch(x) for x in s.t]) if len(s) else ([], [])
    s['mb'], s['ma'] = b1, a1
    s['front'] = ((s.side == 'B') & (s.price > s.mb)) | ((s.side == 'A') & (s.price < s.ma))
    return u, s
uA, sA = load(A); uB, sB = load(B)
def inv_at(u, ts):
    x = u[u.t < ts]; return int(x.inv.iloc[-1]) if len(x) else 0
lo, hi = T - pre, T + post
print(f'== window [{lo:.1f}, {hi:.1f}) s')
for k in np.arange(lo, hi + 1e-9, 0.5):
    b, a = touch(k); print(f'  t={k:8.1f}  market bid/ask {b}/{a}   inv A {inv_at(uA, k):5d}   inv B {inv_at(uB, k):5d}')
print('first divergence of order submissions in the fold:')
m = min(len(sA), len(sB)); diff = [i for i in range(m) if (sA.iloc[i][['side', 'price', 'qty', 'type']] != sB.iloc[i][['side', 'price', 'qty', 'type']]).any()]
if diff:
    i = diff[0]; print('  A:', sA.iloc[i][['t', 'side', 'price', 'qty', 'type', 'mb', 'ma']].to_dict()); print('  B:', sB.iloc[i][['t', 'side', 'price', 'qty', 'type', 'mb', 'ma']].to_dict())
for name, u, s in (('A', uA, sA), ('B', uB, sB)):
    f = s[(s.t >= lo) & (s.t < hi) & s.front]
    print(f'{name}: in-front quotes sent in window: {len(f)}', f[['t', 'side', 'price', 'qty', 'mb', 'ma']].head(6).round(4).to_dict('records'))
    x = u[(u.t >= lo) & (u.t < hi)]
    g = x.assign(role=np.where(x.passive, 'passive', 'take')).groupby(['role', 'sgn']).agg(lots=('quantity', 'sum'), vwap=('price', lambda p: np.average(p, weights=x.loc[p.index, 'quantity'])), first=('t', 'min'), last=('t', 'max'))
    print(f'{name}: fills in window'); print(g.round(3).to_string())
