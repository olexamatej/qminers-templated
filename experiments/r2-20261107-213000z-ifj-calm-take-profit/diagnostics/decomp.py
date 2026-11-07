"""PnL ~= sum fill instantaneous edge sign*q*(mid_at_fill - px) + carry sum inv*dmid; split by regime, kind and fold."""
import pickle, sys
import numpy as np
data = pickle.load(open(sys.argv[1], 'rb'))
print('fold | pnl | carry calm | carry gated | edge quote | edge take | edge unwind | calm |inv| mean | gated |inv| mean')
for f in data:
    t, mid, sp, vol, g, inv, pr = f['cb'].T
    dmid = np.r_[np.diff(mid), 0]
    carry = inv * dmid
    fl = f['fills']
    ts, sg, px, q, kind = fl[:, 0], fl[:, 1], fl[:, 2], fl[:, 3], fl[:, 4]
    k = np.maximum(np.searchsorted(t, ts, side='right') - 1, 0)
    e = sg * q * (mid[k] - px)
    edges = [e[kind == j].sum() for j in (0, 1, 2)]
    print(f"{f['window'][0]//1_000_000:5d} | {f['pnl']:8.0f} | {carry[g == 0].sum():+8.0f} | {carry[g == 1].sum():+8.0f} | "
          f"{edges[0]:+8.0f} | {edges[1]:+8.0f} | {edges[2]:+6.0f} | {np.abs(inv[g == 0]).mean():5.1f} | {np.abs(inv[g == 1]).mean():5.1f}")
# carry around gate transitions: calm carry within X s before a gate onset vs elsewhere
print('calm carry split by time-to-next-gate-onset (s):')
edges = [0, 2, 5, 15, 60, 1e9]
tot = np.zeros(len(edges) - 1); tim = np.zeros(len(edges) - 1)
for f in data:
    t, mid, sp, vol, g, inv, pr = f['cb'].T
    dmid = np.r_[np.diff(mid), 0]; dt = np.r_[np.diff(t), 0]
    onset = t[np.r_[False, (g[1:] == 1) & (g[:-1] == 0)]]
    nxt = np.searchsorted(onset, t, side='left')
    tt = np.where(nxt < len(onset), onset[np.minimum(nxt, len(onset) - 1)] - t, 1e15) / 1e6
    since = np.searchsorted(onset, t, side='right') - 1
    m = g == 0
    b = np.digitize(tt, edges) - 1
    for i in range(len(edges) - 1):
        tot[i] += (inv * dmid)[m & (b == i)].sum(); tim[i] += dt[m & (b == i)].sum()
for i in range(len(edges) - 1):
    print(f'  [{edges[i]},{edges[i+1]}) carry {tot[i]:+8.0f} time share {tim[i]/tim.sum():.3f}')
