import sys, numpy as np
f = np.load(sys.argv[1]); d = f['diag']; T = f['t']; M = (f['bid'] + f['ask']) / 2.0
t, s, px, q, ah, pred, inv, role = (d[:, i] for i in range(8))
def mid_at(x):
    i = np.searchsorted(T, x, side='right') - 1
    return M[np.clip(i, 0, len(M) - 1)]
m0 = mid_at(t)
mk = {h: s * (mid_at(t + h * 1e6) - px) for h in (0.5, 1, 5, 30)}
pre = s * (m0 - mid_at(t - 250_000))
names = {0: 'passive quote', 8: 'TAKE ioc', 9: 'unwind', 10: 'MOM passive', 11: 'MOM ioc'}
print(f"PnL {float(f['pnl']):.0f}  fills {len(t)}  lots {q.sum():.0f}  total markout×lots 1s {np.sum(q*mk[1]):.0f}  5s {np.sum(q*mk[5]):.0f}")
def row(lbl, sel):
    if sel.sum() == 0: return
    Q = q[sel]
    print(f"  {lbl:34s} n={sel.sum():5d} lots={Q.sum():7.0f} | /lot: at fill {np.sum(Q*s[sel]*(m0[sel]-px[sel]))/Q.sum():+5.2f}  0.5s {np.sum(Q*mk[0.5][sel])/Q.sum():+5.2f}  1s {np.sum(Q*mk[1][sel])/Q.sum():+5.2f}  5s {np.sum(Q*mk[5][sel])/Q.sum():+5.2f}  30s {np.sum(Q*mk[30][sel])/Q.sum():+5.2f} | Σ1s {np.sum(Q*mk[1][sel]):+8.0f} Σ5s {np.sum(Q*mk[5][sel]):+8.0f}")
print('By role:')
for r_, n in names.items(): row(n, role == r_)
agg = (role == 8) | (role == 11) | (role == 9)
print('Aggressive fills by pre-move in our direction over the last 250 ms (late = chasing):')
for lo, hi, lbl in [(-1e9, -0.01, 'against us (contrarian)'), (-0.01, 0.01, 'no pre-move'), (0.01, 2.01, 'with us 0.5-2 ticks'), (2.01, 5.01, 'with us 2.5-5 ticks (late?)'), (5.01, 1e9, 'with us >5 ticks (very late?)')]:
    row(lbl, agg & (pre > lo) & (pre <= hi))
print('Aggressive fills by time since previous OPPOSITE-side aggressive fill (churn):')
ai = np.where(agg)[0]; gap = np.full(len(t), np.inf)
last = {1.0: -np.inf, -1.0: -np.inf}
for i in ai:
    gap[i] = (t[i] - last[-s[i]]) / 1e6; last[s[i]] = t[i]
for lo, hi, lbl in [(0, 0.5, '<0.5 s after opposite'), (0.5, 2, '0.5-2 s'), (2, 10, '2-10 s'), (10, np.inf, '>10 s')]:
    row(lbl, agg & (gap >= lo) & (gap < hi))
print('Aggressive fills by |pred| (signal strength, ticks):')
ap = np.abs(pred)
qs = np.quantile(ap[agg], [0, .25, .5, .75, 1.0])
for k in range(4):
    row(f'|pred| q{k+1} [{qs[k]:.2f},{qs[k+1]:.2f}]', agg & (ap >= qs[k]) & (ap <= qs[k+1] + (1e-9 if k == 3 else 0)) & ~((ap == qs[k+1]) & (k < 3)))
print('Passive quote fills by pre-move AGAINST us over last 250 ms (stale/picked-off):')
pas = role == 0
for lo, hi, lbl in [(-1e9, -2.01, 'price moved >2 ticks through us'), (-2.01, -0.01, 'moved 0.5-2 against'), (-0.01, 1e9, 'flat or with us')]:
    row(lbl, pas & (pre > lo) & (pre <= hi))
