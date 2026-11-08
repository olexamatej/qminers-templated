"""Gated-state blind spot: edge of acting on C003's gated take forecast (t_pred = pred + fv) by spread bucket.
IOC: cross at the opposite touch 5 ms later; markout vs market mid h later. Passive: rest one tick inside the
spread (only spread >= 2) from t+5 ms; filled when a market aggressor trades at/through that price within W.
Samples: gated callbacks with |t_pred| > TH, >= 50 ms apart. Offline, train only (continuous C003 replay state)."""
import sys
import numpy as np
c = np.load('logs/fresh_cb.npz'); s = np.load('logs/oracle_patterns/c003_state.npz')
t = c['t']; bid = c['bid']; ask = c['ask']; tr = c['tr']
reg = s['regime']; tp = s['pred'] + s['fv']
ok = (bid > 0) & (ask > 0)
mid = np.where(ok, (bid + ask) / 2, np.nan)
mid = np.where(ok, mid, np.nan)
# forward-fill mid
idx = np.where(ok, np.arange(len(t)), 0); np.maximum.accumulate(idx, out=idx); midf = mid[idx]
TH = float(sys.argv[1]) if len(sys.argv) > 1 else 0.5
W = 200_000
H = (100_000, 500_000, 1_000_000, 2_000_000, 5_000_000)
cand = np.flatnonzero(ok & (reg == 1) & (np.abs(tp) > TH))
last = -10**18; rows = []
for i in cand:
    if t[i] - last < 50_000:
        continue
    last = t[i]
    sg = 1 if tp[i] > 0 else -1
    sp = ask[i] - bid[i]
    j = np.searchsorted(t, t[i] + 5000)           # first row at/after landing
    if j >= len(t) - 1:
        break
    jj = max(j - 1, i)                            # book just before landing row
    fill_ioc = ask[jj] if sg > 0 else bid[jj]
    sp_land = ask[jj] - bid[jj]
    mk_ioc = [sg * (midf[np.searchsorted(t, t[i] + 5000 + h) - 1] - fill_ioc) for h in H]
    # passive one tick inside (if spread >= 2 at landing)
    pas = [np.nan] * len(H); filled = 0
    if sp_land >= 2:
        px = bid[jj] + 1 if sg > 0 else ask[jj] - 1
        k_end = np.searchsorted(t, t[i] + 5000 + W)
        for k in range(j, k_end):
            # aggressive sell (tr<0) reaching price <= px fills our bid: approximate by post-row best bid <= px
            if sg > 0 and tr[k] < 0 and bid[k] <= px:
                filled = 1; break
            if sg < 0 and tr[k] > 0 and ask[k] >= px:
                filled = 1; break
            # market improves beyond our price -> we are no longer best; stop (conservative)
            if (sg > 0 and bid[k] > px) or (sg < 0 and ask[k] < px):
                break
        if filled:
            pas = [sg * (midf[np.searchsorted(t, t[k] + h) - 1] - px) for h in H]
    rows.append((t[i], sg, sp, sp_land, abs(tp[i]), *mk_ioc, filled, *pas))
R = np.array(rows, dtype=float)
print(f'TH={TH} gated samples {len(R)}')
for name, m in [('spread 1', R[:, 3] == 1), ('spread 2', R[:, 3] == 2), ('spread >=3', R[:, 3] >= 3)]:
    x = R[m]
    if not len(x):
        continue
    folds = np.digitize(x[:, 0] / 1e6, [1350, 1800, 2250, 2700, 3150])
    ioc1 = x[:, 7]
    per = [np.nanmean(ioc1[folds == f]) if (folds == f).any() else np.nan for f in range(6)]
    print(f'{name:10s} n={len(x):5d} IOC markout ' + ' '.join(f'{h/1e6:g}s {np.nanmean(x[:, 5+k]):+.2f}' for k, h in enumerate(H))
          + ' | 1s by [0,1350),F1..F5: ' + ' '.join(f'{v:+.2f}' for v in per))
    if name != 'spread 1':
        f = x[:, 10] == 1
        print(f'{"":10s} passive fill rate {f.mean():.2f} markout ' + ' '.join(f'{h/1e6:g}s {np.nanmean(x[f, 11+k]):+.2f}' for k, h in enumerate(H)))
