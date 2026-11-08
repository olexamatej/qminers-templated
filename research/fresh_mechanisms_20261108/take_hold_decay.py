"""Calm take positions that C003 still holds: drift from T1 to T2 after the take, conditional on inventory sign
unchanged through T1 (|inv| >= 50 in the take direction). Shows whether an exit timer on calm-take positions could
save money. Inventory path reconstructed from the recorded fills (continuous train replay). Offline."""
import numpy as np, pandas as pd
c = np.load('logs/fresh_cb.npz'); s = np.load('logs/oracle_patterns/c003_state.npz')
t = c['t']; bid = c['bid']; ask = c['ask']; reg = s['regime']
ok = (bid > 0) & (ask > 0)
mid = np.where(ok, (bid + ask) / 2, np.nan)
idx = np.where(ok, np.arange(len(t)), 0); np.maximum.accumulate(idx, out=idx); midf = mid[idx]
f = pd.read_pickle('logs/oracle_patterns/c003_fills.pkl')
f['inv_after'] = f.inv_before + f.sign * f.qty
ft = f.ts.values; fi = f.inv_after.values
def inv_at(x):
    j = np.searchsorted(ft, x, side='right') - 1
    return fi[j] if j >= 0 else 0
def M(x):
    return midf[np.searchsorted(t, x, side='right') - 1]
tk = f[(f.kind == 8)].groupby('ts').agg(sign=('sign', 'first')).reset_index()
i0 = np.searchsorted(t, tk.ts.values, side='right') - 1
tk['reg'] = reg[i0]
on = np.flatnonzero(np.diff(reg) == 1) + 1; t_on = t[on]
for regv, name in ((0, 'calm'), (1, 'gated')):
    sub = tk[tk.reg == regv]
    for T1 in (2, 5, 10):
        rows = []
        for ts, sg in zip(sub.ts.values, sub.sign.values):
            # still holding through T1: sample inventory on a 100 ms grid
            hold = all(sg * inv_at(ts + k * 100_000) >= 50 for k in range(1, T1 * 10 + 1))
            if not hold:
                continue
            nxt = t_on[np.searchsorted(t_on, ts + T1 * 1e6)] if np.searchsorted(t_on, ts + T1 * 1e6) < len(t_on) else 1e18
            row = [ts, nxt - (ts + T1 * 1e6) < 30e6]
            for T2 in (10, 20, 30, 60):
                row.append(sg * (M(ts + T2 * 1e6) - M(ts + T1 * 1e6)) if T2 > T1 else np.nan)
            rows.append(row)
        R = np.array(rows, dtype=float)
        if not len(R):
            continue
        thirds = np.digitize(R[:, 0] / 1e6, [1350, 2475])
        msg = ' '.join(f'->{T2}s {np.nanmean(R[:, 2 + k]):+.2f}' for k, T2 in enumerate((10, 20, 30, 60)))
        by = ' '.join(f'{np.nanmean(R[thirds == q, 4]):+.2f}' for q in range(3))
        print(f'{name} takes held through {T1:2d}s: n={len(R):4d} (of {len(sub)}), drift {msg} | ->30s by thirds {by}'
              f' | onset within 30s share {R[:, 1].mean():.2f}, drift->30s excl. pre-onset {np.nanmean(R[R[:, 1] == 0, 4]):+.2f}')
