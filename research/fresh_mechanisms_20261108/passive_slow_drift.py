"""Calm passive fills: drift from 5 s to 30 s after the fill (per lot, signed with fill side), by train thirds and
excluding fills with a gate onset within 30 s. Checks whether the +132k 30 s markout is a broad effect or a few jumps."""
import numpy as np, pandas as pd
c = np.load('logs/fresh_cb.npz'); s = np.load('logs/oracle_patterns/c003_state.npz')
t = c['t']; bid = c['bid']; ask = c['ask']; reg = s['regime']
ok = (bid > 0) & (ask > 0)
mid = np.where(ok, (bid + ask) / 2, np.nan)
idx = np.where(ok, np.arange(len(t)), 0); np.maximum.accumulate(idx, out=idx); midf = mid[idx]
M = lambda x: midf[np.searchsorted(t, x, side='right') - 1]
f = pd.read_pickle('logs/oracle_patterns/c003_fills.pkl')
f = f[(f.kind != 8) & (f.kind != 9)].copy()
f['reg'] = reg[np.searchsorted(t, f.ts.values, side='right') - 1]
f = f[f.reg == 0]
on = np.flatnonzero(np.diff(reg) == 1) + 1; t_on = t[on]
k = np.searchsorted(t_on, f.ts.values)
nxt = np.where(k < len(t_on), t_on[np.minimum(k, len(t_on) - 1)], 10**13)
f['pre'] = (nxt - f.ts.values) < 30e6
f['d5_30'] = f.sign * (M(f.ts.values + 30e6) - M(f.ts.values + 5e6))
f['d0_5'] = f.sign * (M(f.ts.values + 5e6) - f.price)
f['third'] = np.digitize(f.ts.values / 1e6, [1350, 2475])
f['w'] = f.qty
g = f.groupby(['pre', 'third']).apply(lambda x: pd.Series({'lots': x.qty.sum(), 'd0_5': np.average(x.d0_5, weights=x.qty),
                                                          'd5_30': np.average(x.d5_30, weights=x.qty),
                                                          'pnl5_30': (x.d5_30 * x.qty).sum()}), include_groups=False)
print(g.round(3).to_string())
# 30 s blocks contribution concentration (non-pre-onset)
x = f[~f.pre]
blk = (x.ts // 30e6).astype(int)
b = (x.d5_30 * x.qty).groupby(blk).sum().sort_values()
print('non-pre-onset 5->30 s pnl total', round(b.sum()), 'blocks', len(b), 'top5', b.tail(5).round().tolist(), 'bottom5', b.head(5).round().tolist())
