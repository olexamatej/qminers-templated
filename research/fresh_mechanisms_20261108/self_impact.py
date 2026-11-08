"""Self-impact contamination: C003 (trading) vs shadow C003 (no orders) features at the same tape rows.
Reports regime disagreement, |pred| difference overall and after own take fills, signed with the take direction."""
import numpy as np, pandas as pd
a = np.load('logs/oracle_patterns/c003_state.npz'); b = np.load('logs/fresh_shadow_state.npz')
assert (a['ts'] == b['ts']).all()
t = a['ts']; dt = np.diff(t, append=t[-1])
dp = a['pred'] - b['pred']; dv = a['vol'] - b['vol']; dtp = (a['pred'] + a['fv']) - (b['pred'] + b['fv'])
ra, rb = a['regime'], b['regime']
print(f'time gated: trading {dt[ra == 1].sum()/1e6:.0f}s, shadow {dt[rb == 1].sum()/1e6:.0f}s; disagree {dt[ra != rb].sum()/1e6:.1f}s '
      f'(trading-only gated {dt[(ra == 1) & (rb == 0)].sum()/1e6:.1f}s, shadow-only {dt[(ra == 0) & (rb == 1)].sum()/1e6:.1f}s)')
print(f'|dpred| time-weighted mean {np.average(np.abs(dp), weights=dt):.3f}; share of time |dpred|>.1: {dt[np.abs(dp) > .1].sum()/dt.sum():.3f}, >.3: {dt[np.abs(dp) > .3].sum()/dt.sum():.3f}')
print(f'|dvol| mean {np.average(np.abs(dv), weights=dt):.3f}; vol trading > shadow share {dt[dv > 1e-9].sum()/dt.sum():.3f}')
f = pd.read_pickle('logs/oracle_patterns/c003_fills.pkl')
tk = f[f.kind == 8].groupby('ts').agg(sign=('sign', 'first'), qty=('qty', 'sum')).reset_index()
print('own take fill events', len(tk))
for lag in (0, 2_000, 10_000, 50_000, 100_000, 300_000, 1_000_000):
    i = np.searchsorted(t, tk.ts.values + lag, side='right') - 1
    i = i[i >= 0]; sg = tk.sign.values[:len(i)]
    x = sg * dp[i]; y = sg * dtp[i]
    print(f'  {lag/1000:7.0f} ms after own take fill: sign*dpred mean {x.mean():+.3f} (|.|>.3 share {(np.abs(x) > .3).mean():.2f}); sign*d(pred+fv) {y.mean():+.3f}')
