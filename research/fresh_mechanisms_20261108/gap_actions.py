"""Does a revealed order-ID gap change the edge of other actions? IOC edge at 1 s for |pred+fv| > .5 by
(C003 regime) x (spread at landing) x (gap revealed within 100 ms or not); and the 1 s markout of a hypothetical
passive fill at the touch on the forecast-ADVERSE side (the side C003 would keep quoting). Offline, train only."""
import sys
import numpy as np
sys.path.insert(0, 'research/fresh_mechanisms_20261108')
from book_replay import replay
c = np.load('logs/fresh_cb.npz'); s = np.load('logs/oracle_patterns/c003_state.npz')
t = c['t']; bid = c['bid']; ask = c['ask']; reg = s['regime']; tp = s['pred'] + s['fv']
reveal = []; last_trade_t = -10**18; pending = 0
for i, ts, op, oid, sd, v, p, life, fills, rem, b, pb, pa in replay('logs/oracle_patterns/train.csv', 3600.0):
    if op != 'I':
        continue
    traded = bool(fills); rested = life == 'G' and rem > 0
    best_own = pb if sd == 0 else pa
    if not (traded or (rested and best_own and abs(p - best_own) < 20) or (rested and not best_own)):
        pending += 1; continue
    if pending and ts - last_trade_t >= 5000:
        reveal.append(ts)
    pending = 0
    if traded:
        last_trade_t = ts
gt = np.array(reveal)
ok = (bid > 0) & (ask > 0)
mid = np.where(ok, (bid + ask) / 2, np.nan)
idx = np.where(ok, np.arange(len(t)), 0); np.maximum.accumulate(idx, out=idx); midf = mid[idx]
kk = np.searchsorted(gt, t, side='right') - 1
gap = (kk >= 0) & (t - gt[np.maximum(kk, 0)] <= 100_000)
rows = []; last = -10**18
for i in np.flatnonzero(ok & (np.abs(tp) > 0.5)):
    if t[i] - last < 50_000:
        continue
    jj = max(np.searchsorted(t, t[i] + 5000) - 1, i)
    sp = ask[jj] - bid[jj]
    if sp < 1 or sp > 2:
        continue
    last = t[i]
    sg = 1 if tp[i] > 0 else -1
    m1 = midf[np.searchsorted(t, t[i] + 1_005_000) - 1]
    ioc = sg * (m1 - (ask[jj] if sg > 0 else bid[jj]))
    adverse_passive = -sg * (m1 - (bid[jj] if sg < 0 else ask[jj]))  # we sell at ask when forecast up (filled), etc.
    rows.append((t[i], reg[i], sp, gap[i], ioc, adverse_passive))
X = np.array(rows, dtype=float)
for r in (0, 1):
    for sp in (1, 2):
        for g in (1, 0):
            m = (X[:, 1] == r) & (X[:, 2] == sp) & (X[:, 3] == g)
            th = np.digitize(X[m, 0] / 1e6, [1350, 2475])
            print(f'{"gated" if r else "calm "} spread {sp} gap100={g}: n={m.sum():5d} IOC 1s {X[m, 4].mean():+.2f} '
                  f'(thirds ' + ' '.join(f'{X[m, 4][th == q].mean():+.2f}' for q in range(3)) + ')'
                  f' | adverse-side passive fill 1s {X[m, 5].mean():+.2f}')
