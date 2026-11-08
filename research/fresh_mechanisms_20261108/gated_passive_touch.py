"""Gated spread-1: passive join at the touch on the forecast side (bid if pred+fv > 0) for up to W after landing.
Queue-aware approximation: we sit behind the touch quantity at landing; filled when market sell volume traded at
our price (or through it) exceeds that queue ahead (cancels ahead ignored -> conservative fill), or the level
clears. Markout vs market mid. Compared with the IOC alternative on the same samples. Offline, train only."""
import numpy as np
c = np.load('logs/fresh_cb.npz'); s = np.load('logs/oracle_patterns/c003_state.npz')
t = c['t']; bid = c['bid']; ask = c['ask']; tr = c['tr']; bq = c['bq']; aq = c['aq']
reg = s['regime']; tp = s['pred'] + s['fv']
ok = (bid > 0) & (ask > 0)
mid = np.where(ok, (bid + ask) / 2, np.nan)
idx = np.where(ok, np.arange(len(t)), 0); np.maximum.accumulate(idx, out=idx); midf = mid[idx]
H = (100_000, 1_000_000, 2_000_000)
W = 300_000
for lo, hi in [(0.0, 0.25), (0.25, 0.5), (0.5, 99)]:
    rows = []; last = -10**18
    for i in np.flatnonzero(ok & (reg == 1) & (np.abs(tp) > lo) & (np.abs(tp) <= hi)):
        if t[i] - last < 50_000:
            continue
        j = np.searchsorted(t, t[i] + 5000); jj = max(j - 1, i)
        if ask[jj] - bid[jj] != 1:
            continue
        last = t[i]
        sg = 1 if tp[i] > 0 else -1
        px = bid[jj] if sg > 0 else ask[jj]
        ahead = bq[jj] if sg > 0 else aq[jj]
        ioc_px = ask[jj] if sg > 0 else bid[jj]
        ioc = [sg * (midf[np.searchsorted(t, t[i] + 5000 + h) - 1] - ioc_px) for h in H]
        k_end = np.searchsorted(t, t[i] + 5000 + W); filled = -1; vol = 0
        for k in range(j, k_end):
            if sg > 0:
                if bid[k] < px or (bid[k] == px and False):
                    filled = k; break
                if tr[k] < 0:
                    vol += -tr[k]
                if bid[k] > px:      # market improved past us: we are no longer at the touch -> give up
                    break
            else:
                if ask[k] > px:
                    filled = k; break
                if tr[k] > 0:
                    vol += tr[k]
                if ask[k] < px:
                    break
            if vol > ahead:
                filled = k; break
        pas = [sg * (midf[np.searchsorted(t, t[filled] + h) - 1] - px) for h in H] if filled >= 0 else [np.nan] * 3
        rows.append(ioc + [filled >= 0] + pas)
    R = np.array(rows, dtype=float); f = R[:, 3] == 1
    print(f'|t_pred| in ({lo},{hi}] n={len(R)} IOC ' + ' '.join(f'{h/1e6:g}s {R[:, k].mean():+.2f}' for k, h in enumerate(H))
          + f' | passive fill {f.mean():.2f}: ' + ' '.join(f'{h/1e6:g}s {np.nanmean(R[f, 4+k]):+.2f}' for k, h in enumerate(H))
          + f' | IOC on filled subset 1s {R[f,1].mean():+.2f}, unfilled {R[~f,1].mean():+.2f}')
