import numpy as np
d = np.load('r2_l1.npz')
t, b, a = d['t'], d['bid'], d['ask']
ok = (b > 0) & (a > 0)
mid = np.where(ok, (b + a) / 2, np.nan)
# 1-second grid (as-of)
grid = np.arange(0, 6000, 1.0)
idx = np.searchsorted(t, grid, side='right') - 1
m1 = mid[np.clip(idx, 0, None)]
print('min/max mid', np.nanmin(mid), np.nanmax(mid), 'start', m1[1], 'end', m1[-1])
for blk in range(0, 6000, 300):
    s = m1[blk:blk+300]
    dm = np.diff(s)
    print(f'{blk:5d}-{blk+300:5d}s  open {s[0]:7.1f} close {s[-1]:7.1f} hi {np.nanmax(s):7.1f} lo {np.nanmin(s):7.1f} sd1s {np.nanstd(dm):5.2f} maxabs1s {np.nanmax(np.abs(dm)):5.1f}')
dm = np.diff(m1)
big = np.where(np.abs(dm) >= 8)[0]
print('n 1s moves >=8 ticks:', len(big))
for i in big[:200]:
    print(f'  t={i}s  {m1[i]:.1f} -> {m1[i+1]:.1f}  d={dm[i]:+.1f}   next10s: {m1[min(i+11,5999)]-m1[i+1]:+.1f}  next60s: {m1[min(i+61,5999)]-m1[i+1]:+.1f}')
