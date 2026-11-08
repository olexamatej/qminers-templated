"""Latent liquidity demand: market aggressive orders whose limit reaches prices where nothing (or too little)
rested. A resting user quote there would have traded with them (the tape does not react to us).
Per category: count, unfilled lots, and maker markout at the IOC limit price vs the market mid h later.
Offline, train only. Usage: uv run python research/fresh_mechanisms_20261108/latent_demand.py [t_end_s]"""
import sys
import numpy as np
from bisect import bisect_right
sys.path.insert(0, 'research/fresh_mechanisms_20261108')
from book_replay import replay

T_END = float(sys.argv[1]) if len(sys.argv) > 1 else 3600.0
ts_mid, mids = [], []
recs = []   # (t, side, P, V, rem, pb, pa, nlev, life)
for i, t, op, oid, s, v, p, life, fills, rem, b, pb, pa in replay('logs/oracle_patterns/train.csv', T_END):
    bb, ba = b.best(0), b.best(1)
    if bb and ba:
        m = (bb + ba) / 2
        if not mids or mids[-1] != m:
            ts_mid.append(t); mids.append(m)
    if op == 'I' and pb and pa:
        crossed = (s == 0 and p >= pa) or (s == 1 and p <= pb)
        if crossed or life == 'F':
            nlev = len({f[2] for f in fills}) if fills else 0
            recs.append((t, s, p, v, rem, pb, pa, nlev, life, sum(f[1] for f in fills)))
ts_mid = np.array(ts_mid); mids = np.array(mids)
def mid_at(t):
    j = bisect_right(ts_mid, t) - 1
    return mids[j] if j >= 0 else np.nan
H = (0, 5_000, 100_000, 1_000_000, 5_000_000)
rows = []
for t, s, p, v, rem, pb, pa, nlev, life, filled in recs:
    sg = 1 if s == 0 else -1
    pre_mid = (pb + pa) / 2
    # maker sells to a buy IOC at price p: pnl/lot = p - mid(t+h) (sign-adjusted)
    mk = [sg * (p - mid_at(t + h)) for h in H]
    rows.append((t, sg, p, v, rem, pb, pa, nlev, life == 'F', filled, sg * (p - pre_mid), *mk))
A = np.array(rows, dtype=float)
cols = ['t','sg','p','v','rem','pb','pa','nlev','ioc','filled','lim_off'] + [f'mk{h//1000}ms' for h in H]
np.savez('logs/fresh_latent_demand.npz', A=A, cols=np.array(cols))
ioc = A[:, 8] == 1
rem = A[:, 4]
lim_off = A[:, 10]
spread = A[:, 6] - A[:, 5]
print(f'window [0,{T_END}) s; aggressive or IOC market inserts: {len(A)}; IOC: {ioc.sum()}')
def show(name, m):
    w = rem[m]
    if m.sum() == 0:
        print(name, 'n=0'); return
    out = [f'{name:42s} n={m.sum():6d} unfilled lots={w.sum():8.0f}']
    for k, h in enumerate(H):
        x = A[m, 11 + k]
        good = ~np.isnan(x)
        out.append(f'{h/1000:g}ms {np.average(x[good], weights=w[good]):+.2f}')
    print(' '.join(out))
show('IOC nonmarketable, limit inside spread', ioc & (rem > 0) & (A[:, 9] == 0) & (lim_off > -spread / 2 + 1e-9) & (lim_off < spread / 2))
show('IOC nonmarketable, limit at/behind own touch', ioc & (rem > 0) & (A[:, 9] == 0) & (lim_off <= -spread / 2 + 1e-9))
show('IOC marketable, residual, limit == opp touch', ioc & (rem > 0) & (A[:, 9] > 0) & (np.abs(lim_off - spread / 2) < 1e-9))
for d in (1, 2, 3, 5, 10):
    show(f'IOC marketable, residual, limit >= touch+{d}', ioc & (rem > 0) & (A[:, 9] > 0) & (lim_off - spread / 2 >= d))
show('LIMIT crossing w/ residual rests (not latent)', (~ioc) & (rem > 0))
print('lim_off - half spread distribution for IOC with residual:',
      np.percentile((lim_off - spread / 2)[ioc & (rem > 0)], [5, 25, 50, 75, 95, 99]))
