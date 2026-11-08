import sys, json, numpy as np
npz, curvejs, thr = sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 15
f = np.load(npz); T = f['t']; M = (f['bid'] + f['ask']) / 2.0; d = f['diag']
g0, g1 = T[0] // 100000 * 100000, T[-1]
G = np.arange(g0, g1, 100000); m = M[np.clip(np.searchsorted(T, G, side='right') - 1, 0, None)]
mv = m[20:] - m[:-20]
ev, last = [], -1e18
for i in np.where(np.abs(mv) >= thr)[0]:
    if G[i] - last < 10e6: continue
    j = i + np.argmax(np.abs(m[i:i + 21] - m[i]) >= thr); ev.append((G[j], np.sign(mv[i]), mv[i])); last = G[i]
c = {t // 1000000: v for t, v in json.load(open(curvejs))['curve']}
ft, fs, fq = d[:, 0], d[:, 1], d[:, 3]
inv_after = np.cumsum(fs * fq) + (d[0, 6] if len(d) else 0)
def inv_at(x):
    k = np.searchsorted(ft, x, side='right') - 1
    return inv_after[k] if k >= 0 else d[0, 6]
def P(x): x = int(x // 1e6); return c.get(x, c[min(c, key=lambda k: abs(k - x))])
rows = []
for t0, sg, size in ev:
    side = inv_at(t0 - 500000) * sg
    rows.append((t0 / 1e6, size, side, P(t0 + 30e6) - P(t0 - 5e6)))
rows = np.array(rows)
tot = list(c.values())[-1] - list(c.values())[0]
print(f'{len(rows)} moves >= {thr} ticks in 2 s | PnL in [t0-5,t0+30] windows: {rows[:,3].sum():.0f} of total {tot:.0f}')
for lbl, sel in [('inventory on RIGHT side', rows[:, 2] > 0), ('inventory on WRONG side', rows[:, 2] < 0), ('flat', rows[:, 2] == 0)]:
    if sel.sum(): print(f'  {lbl:24s} n={sel.sum():3d}  window PnL Σ {rows[sel,3].sum():+8.0f}  mean {rows[sel,3].mean():+7.0f}  worst {rows[sel,3].min():+7.0f}')
