"""Slow calm-state reversion: corr / regression of the next H s mid change on the past L s mid change, sampled every
1 s at calm (C003 not gated, at both ends) seconds. Split by train thirds to check stability. Offline."""
import numpy as np
c = np.load('logs/fresh_cb.npz'); s = np.load('logs/oracle_patterns/c003_state.npz')
t = c['t']; bid = c['bid']; ask = c['ask']; reg = s['regime']
ok = (bid > 0) & (ask > 0)
mid = np.where(ok, (bid + ask) / 2, np.nan)
idx = np.where(ok, np.arange(len(t)), 0); np.maximum.accumulate(idx, out=idx); midf = mid[idx]
grid = np.arange(70, 3590) * 1_000_000
gi = np.searchsorted(t, grid, side='right') - 1
m = midf[gi]; g = reg[gi]
# gated within the past window or future window -> exclude
gated_any = np.convolve(g.astype(float), np.ones(61), mode='same') > 0  # +-30 s
for L in (5, 10, 30, 60):
    for H in (5, 10, 30):
        past = m[L:-H] - m[:-H - L] if H else None
        fut = m[L + H:] - m[L:-H]
        calm = ~gated_any[L:-H]
        tt = grid[L:-H] / 1e6
        out = []
        for lo, hi in ((0, 1350), (1350, 2475), (2475, 3600)):
            sel = calm & (tt >= lo) & (tt < hi)
            x, y = past[sel], fut[sel]
            beta = (x * y).sum() / (x * x).sum()
            out.append(f'[{lo},{hi}) n={sel.sum()} corr {np.corrcoef(x, y)[0, 1]:+.3f} beta {beta:+.3f}')
        print(f'L={L:2d}s H={H:2d}s: ' + ' | '.join(out))
