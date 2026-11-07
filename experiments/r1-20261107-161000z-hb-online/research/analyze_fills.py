"""Fill markout / inventory decomposition of diag.py output against the no-trade tape mid.

    uv run python <this> DIAG_DIR /abs/logs/hladder/tape_rich.npz
"""
import sys

import numpy as np

z = np.load(sys.argv[2])
d = z['data']
cols = list(z['columns'])
ts = d[:, cols.index('ts')]
bid = d[:, cols.index('bid')]
ask = d[:, cols.index('ask')]
ok = (bid > 0) & (ask > 0)
ts, mid = ts[ok], (bid[ok] + ask[ok]) / 2


def mid_at(t):
    return mid[np.clip(np.searchsorted(ts, t, side='right') - 1, 0, len(ts) - 1)]


rows = []
for k in range(5):
    f = np.load(f'{sys.argv[1]}/f{k}.npz')
    F = f['fills']
    t, sg, px, q, ahead, pred, inv0, kind, b1, a1 = F.T
    m0 = mid_at(t)
    edge = sg * (m0 - px) * q
    mk = {h: sg * (mid_at(t + h * 1e6) - px) * q for h in (1, 10, 60)}
    inv = inv0 + sg * q
    lo, hi = k * 2400e6, (k + 1) * 2400e6
    # time-weighted |inventory|
    tt = np.r_[lo, t, hi]
    ii = np.r_[0, inv]
    dt = np.diff(tt)
    absinv = np.abs(ii)
    share = {b: dt[absinv >= b].sum() / dt.sum() for b in (50, 90, 100)}
    # inventory holding pnl (mid to mid) over the fold
    grid = np.arange(lo, hi, 1e5)
    inv_g = ii[np.searchsorted(tt[1:-1], grid, side='right')]
    dm = np.diff(mid_at(np.r_[grid, hi]))
    hold = (inv_g * dm).sum()
    print(f'f{k} pnl={float(f["pnl"]):.0f} fills={len(t)} lots={q.sum():.0f} edge@0={edge.sum():.0f} '
          f'mk1={mk[1].sum():.0f} mk10={mk[10].sum():.0f} mk60={mk[60].sum():.0f} hold={hold:.0f} '
          f'|inv|>=50/90/100: {share[50]:.2f}/{share[90]:.2f}/{share[100]:.2f}')
    rows.append(np.column_stack([F, edge, mk[1], mk[10], mk[60], np.full(len(t), k)]))
R = np.vstack(rows)
t, sg, px, q, ahead, pred, inv0, kind, b1, a1, e0, m1, m10, m60, fold = R.T
red = sg * inv0 < 0
sp = a1 - b1
print('\nper-lot markouts by group: lots, edge0, mk1, mk10, mk60')
for name, m in [('all', np.ones(len(t), bool)), ('kind0 touch', kind == 0), ('kind-1 behind', kind == -1),
                ('kind+1 improve', kind == 1), ('unwind', kind == 9), ('reduce', red), ('increase', ~red),
                ('spread1', sp == 1), ('spread2+', sp > 1),
                ('pred with fill', sg * pred > 0.2), ('pred against fill', sg * pred < -0.2),
                ('|pred|<0.2', np.abs(pred) < 0.2)]:
    L = q[m].sum()
    print(f'{name:<20} lots={L:>9.0f} ({L / q.sum():.2f}) e0={e0[m].sum() / L:+.3f} mk1={m1[m].sum() / L:+.3f} '
          f'mk10={m10[m].sum() / L:+.3f} mk60={m60[m].sum() / L:+.3f}')
