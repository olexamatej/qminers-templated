"""Does aggressive flow depend on the book state? Rate and size of aggressive sells/buys per event by
touch queue imbalance bucket, plus the size distribution, on the no-trade tape.

    uv run python <this> /abs/logs/hladder/tape_rich.npz
"""
import sys

import numpy as np

z = np.load(sys.argv[1])
d = z['data']
cols = list(z['columns'])
c = {k: d[:, i] for i, k in enumerate(cols)}
ok = (c['bid'] > 0) & (c['ask'] > 0)
c = {k: v[ok] for k, v in c.items()}
ts = c['ts']
dt = np.diff(ts)
qi = ((c['bq'] - c['aq']) / (c['bq'] + c['aq']))[:-1]
sp = (c['ask'] - c['bid'])[:-1]
# the event after state i carries the aggression (state before it is i)
sv, bv = c['sv'][1:], c['bv'][1:]
print('qi bucket: share, sell-aggr events/s, mean size | buy-aggr events/s, mean size')
for lo, hi in [(-1, -0.6), (-0.6, -0.2), (-0.2, 0.2), (0.2, 0.6), (0.6, 1.01)]:
    m = (qi >= lo) & (qi < hi) & (sp == 1)
    T = dt[m].sum() / 1e6
    ns, nb = (sv[m] > 0).sum(), (bv[m] > 0).sum()
    print(f'[{lo},{hi}) {m.mean():.3f} sell {ns / T:.2f}/s {sv[m][sv[m] > 0].mean():.0f} | '
          f'buy {nb / T:.2f}/s {bv[m][bv[m] > 0].mean():.0f}')
s = np.r_[sv[sv > 0], bv[bv > 0]]
print('aggressor size quantiles 10/50/90/99:', np.percentile(s, [10, 50, 90, 99]))
for sp_ in (1, 2):
    m = sp == sp_
    T = dt[m].sum() / 1e6
    print(f'spread {sp_}: time share {dt[m].sum() / dt.sum():.3f}, aggr events/s {((sv[m] > 0) | (bv[m] > 0)).sum() / T:.2f}')
