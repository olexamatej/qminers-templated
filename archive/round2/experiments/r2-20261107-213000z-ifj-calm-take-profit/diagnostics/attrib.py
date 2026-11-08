import pickle, sys
import numpy as np
data = pickle.load(open(sys.argv[1], 'rb'))
KIND = {0: 'quote', 1: 'take', 2: 'unwind', 3: 'snipe'}
H = (0.1e6, 1e6, 5e6, 30e6)
rows = []
for f in data:
    cb, fl = f['cb'], f['fills']
    t, mid = cb[:, 0], cb[:, 1]
    for r in fl:
        ts, sg, px, q, kind, inv_before, pred, gated, vol, b1, a1 = r
        mk = []
        for h in H:
            k = min(np.searchsorted(t, ts + h, side='left'), len(t) - 1)
            mk.append(sg * (mid[k] - px))
        k0 = max(np.searchsorted(t, ts, side='right') - 1, 0)
        red = 1 if sg * inv_before < 0 else 0
        rows.append([kind, q, gated, red, vol, sg * pred, a1 - b1, inv_before * sg] + mk)
R = np.array(rows)
def rep(mask, label):
    q = R[mask, 1]
    if q.sum() == 0: return
    m = [(R[mask, 8 + i] * q).sum() / q.sum() for i in range(4)]
    tot5 = (R[mask, 10] * q).sum()
    print(f'{label:38s} n={mask.sum():5d} lots={q.sum():8.0f}  mk/lot 0.1s {m[0]:+.2f} 1s {m[1]:+.2f} 5s {m[2]:+.2f} 30s {m[3]:+.2f}  total@5s {tot5:+9.0f}')
for k in (0, 1, 2):
    rep(R[:, 0] == k, KIND[k])
print('--- quotes by state')
q0 = R[:, 0] == 0
rep(q0 & (R[:, 3] == 1), 'quote reducing |inv|')
rep(q0 & (R[:, 3] == 0), 'quote increasing |inv|')
rep(q0 & (R[:, 6] == 1), 'quote spread1')
rep(q0 & (R[:, 6] >= 2), 'quote spread>=2')
for lo, hi in ((0, .5), (.5, 1), (1, 1.5), (1.5, 9)):
    rep(q0 & (R[:, 4] >= lo) & (R[:, 4] < hi), f'quote vol [{lo},{hi})')
for lo, hi in ((-9, -.3), (-.3, 0), (0, .3), (.3, 9)):
    rep(q0 & (R[:, 5] >= lo) & (R[:, 5] < hi), f'quote side*pred [{lo},{hi})')
print('--- takes by state')
t1 = R[:, 0] == 1
rep(t1 & (R[:, 2] == 1), 'take gated'); rep(t1 & (R[:, 2] == 0), 'take ungated')
rep(t1 & (R[:, 3] == 1), 'take reducing'); rep(t1 & (R[:, 3] == 0), 'take increasing')
for lo, hi in ((0, .9), (.9, 1.2), (1.2, 1.6), (1.6, 9)):
    rep(t1 & (R[:, 5] >= lo) & (R[:, 5] < hi), f'take side*pred [{lo},{hi})')
# inventory occupancy
inv = np.concatenate([f['cb'][:, 5] for f in data]); g = np.concatenate([f['cb'][:, 4] for f in data])
print('callbacks frac |inv|>=95:', (np.abs(inv) >= 95).mean(), 'frac gated:', g.mean())
# signal at cap: pred beyond take threshold and inventory already at cap in that direction
pr = np.concatenate([f['cb'][:, 6] for f in data]); sp = np.concatenate([f['cb'][:, 2] for f in data])
th = sp * 0.5 + np.where(g > 0, 0.1, 0.4)
sig = np.abs(pr) > th
print('take signal callbacks', sig.sum(), 'of which at cap in signal dir', (sig & (np.sign(pr) * inv >= 99)).mean() / max(sig.mean(), 1e-9))
