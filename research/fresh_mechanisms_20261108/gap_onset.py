"""Order-ID gaps as a volatility-onset signal (not a jump/direction alarm). A market insert is 'unseen' if it neither
traded nor rested within 20 ticks of its side's best. Live detection: the next seen insert (a higher visible ID)
reveals the gap. Gaps revealed < 5 ms after a market trade are dropped (prior finding: never hidden inserts).
For calm callbacks at spread 1 with |pred+fv| > .5 (gated take rule would fire): IOC edge at 1 s and pre-onset share,
conditional on a gap revealed in the last W ms, compared with fast RV > 2 (0.5 s) and with neither. Offline."""
import sys
import numpy as np
sys.path.insert(0, 'research/fresh_mechanisms_20261108')
from book_replay import replay
c = np.load('logs/fresh_cb.npz'); s = np.load('logs/oracle_patterns/c003_state.npz')
t = c['t']; bid = c['bid']; ask = c['ask']; reg = s['regime']; tp = s['pred'] + s['fv']
unseen = []; reveal_t = []; last_trade_t = -10**18; pending = 0
for i, ts, op, oid, sd, v, p, life, fills, rem, b, pb, pa in replay('logs/oracle_patterns/train.csv', 3600.0):
    if op != 'I':
        continue
    traded = bool(fills)
    rested = life == 'G' and rem > 0
    best_own = pb if sd == 0 else pa
    visible = traded or (rested and best_own and abs(p - best_own) < 20) or (rested and not best_own)
    if not visible:
        pending += 1
        continue
    if pending:
        if ts - last_trade_t >= 5000:
            reveal_t.append((ts, pending))
        pending = 0
    if traded:
        last_trade_t = ts
R = np.array(reveal_t)
print('gap reveal events', len(R), 'per min %.1f' % (len(R) / 60))
gt = R[:, 0]
ok = (bid > 0) & (ask > 0)
mid = np.where(ok, (bid + ask) / 2, np.nan)
idx = np.where(ok, np.arange(len(t)), 0); np.maximum.accumulate(idx, out=idx); midf = mid[idx]
dm = np.nan_to_num(np.diff(midf, prepend=midf[0])); cs2 = np.cumsum(dm * dm)
j = np.searchsorted(t, t - 500_000, side='right') - 1
rv05 = np.sqrt((cs2 - np.where(j >= 0, cs2[np.maximum(j, 0)], 0)) * 1e6 / 500_000)
on = np.flatnonzero(np.diff(reg) == 1) + 1; t_on = t[on]
k = np.searchsorted(t_on, t); dt_on = np.where(k < len(t_on), t_on[np.minimum(k, len(t_on) - 1)] - t, 10**13)
for W in (100_000, 300_000, 1_000_000):
    kk = np.searchsorted(gt, t, side='right') - 1
    recent_gap = (kk >= 0) & (t - gt[np.maximum(kk, 0)] <= W)
    calm = ok & (reg == 0)
    tf = np.diff(t, append=t[-1])
    print(f'W={W/1000:.0f}ms: gap-armed share of calm time {tf[calm & recent_gap].sum()/tf[calm].sum():.3f}; '
          f'onset within 1s: P(|armed) {np.average(dt_on[calm & recent_gap] < 1e6, weights=tf[calm & recent_gap]):.4f} '
          f'vs P(|not) {np.average(dt_on[calm & ~recent_gap] < 1e6, weights=tf[calm & ~recent_gap]):.4f}')
    rows = []; last = -10**18
    for i in np.flatnonzero(calm & (np.abs(tp) > 0.5)):
        if t[i] - last < 50_000:
            continue
        jj = max(np.searchsorted(t, t[i] + 5000) - 1, i)
        if ask[jj] - bid[jj] != 1:
            continue
        last = t[i]
        sg = 1 if tp[i] > 0 else -1
        px = ask[jj] if sg > 0 else bid[jj]
        e1 = sg * (midf[np.searchsorted(t, t[i] + 1_005_000) - 1] - px)
        rows.append((t[i], recent_gap[i], rv05[i] > 2.0, e1, dt_on[i] < 1e6))
    X = np.array(rows, dtype=float)
    for name, m in [('gap only', (X[:, 1] == 1) & (X[:, 2] == 0)), ('rv only', (X[:, 1] == 0) & (X[:, 2] == 1)),
                    ('both', (X[:, 1] == 1) & (X[:, 2] == 1)), ('neither', (X[:, 1] == 0) & (X[:, 2] == 0))]:
        th = np.digitize(X[m, 0] / 1e6, [1350, 2475])
        print(f'   {name:8s} n={m.sum():5d} edge1s {X[m, 3].mean():+.2f} by thirds '
              + ' '.join(f'{X[m, 3][th == q].mean():+.2f}' for q in range(3)) + f' pre-onset {X[m, 4].mean():.3f}')
