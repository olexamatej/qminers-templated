"""C003 fills (continuous train replay) by channel x own regime at fill: lots and markout-PnL (side*qty*(mid(t+h)-px))."""
import numpy as np, pandas as pd
c = np.load('logs/fresh_cb.npz'); s = np.load('logs/oracle_patterns/c003_state.npz')
t = c['t']; bid = c['bid']; ask = c['ask']; reg = s['regime']
ok = (bid > 0) & (ask > 0)
mid = np.where(ok, (bid + ask) / 2, np.nan)
idx = np.where(ok, np.arange(len(t)), 0); np.maximum.accumulate(idx, out=idx); midf = mid[idx]
f = pd.read_pickle('logs/oracle_patterns/c003_fills.pkl')
i0 = np.searchsorted(t, f.ts.values, side='right') - 1
f['reg'] = reg[np.maximum(i0, 0)]
f['chan'] = np.where(f.kind == 8, 'take', np.where(f.kind == 9, 'unwind', 'passive'))
f['opening'] = (f.sign * f.inv_before >= 0)
f['spread'] = f.a1 - f.b1
for h in (0, 100_000, 1_000_000, 5_000_000, 30_000_000):
    j = np.searchsorted(t, f.ts.values + h, side='right') - 1
    f[f'm{h//1000}'] = f.sign * f.qty * (midf[j] - f.price)
cols = ['qty', 'm0', 'm100', 'm1000', 'm5000', 'm30000']
g = f.groupby(['chan', 'reg']).agg({k: 'sum' for k in cols}).round(0)
print(g.to_string())
print()
p = f[f.chan == 'passive']
print(p.groupby(['reg', 'spread']).agg({k: 'sum' for k in cols}).round(0).head(12).to_string())
