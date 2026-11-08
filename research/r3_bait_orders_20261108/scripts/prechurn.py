"""For jumps with heavy pre-jump passive churn: C003 position before the churn (onset-3 s, -5 s) vs at onset."""
import sys, numpy as np, pandas as pd
j = pd.read_csv(sys.argv[1]); tr = pd.read_csv(sys.argv[2], dtype={'taker_order_id': str, 'maker_order_id': str})
u = tr[(tr.taker_owner == 'user') | (tr.maker_owner == 'user')].copy(); u['t'] = u.timestamp_us / 1e6
u['sgn'] = np.where(u.maker_owner == 'user', np.where(u.taker_side == 'A', 1, -1), np.where(u.taker_side == 'B', 1, -1))
u['inv'] = (u.sgn * u.quantity).cumsum()
def inv_at(ts):
    x = u[u.t < ts]; return int(x.inv.iloc[-1]) if len(x) else 0
h = j[j.pasA_vol3s >= 300].copy()
for k in (5, 3):
    h[f'with_at_-{k}s'] = [int(np.sign(m) * inv_at(t - k)) for t, m in zip(h.onset, h.move)]
h['with_at_onset'] = h.withA
print(h[['onset', 'move', 'pasA_vol3s', 'with_at_-5s', 'with_at_-3s', 'with_at_onset']].to_string(index=False))
for c in ('with_at_-5s', 'with_at_-3s', 'with_at_onset'):
    print(f'{c}: with {int((h[c] > 0).sum())}, against {int((h[c] < 0).sum())}, flat {int((h[c] == 0).sum())}')
