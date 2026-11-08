"""Which causal observable separates pre-onset calm callbacks (gated-rule take edge +4..6 ticks/lot) from ordinary
calm ones (~0)? Samples: calm, spread 1 at landing, |pred+fv| > .5, >= 50 ms apart. Outcome: 1 s IOC edge.
For each feature: AUC for 'gate onset within 1 s' and mean edge in the top 5%/top 1% by feature, split into
design part [0,1350) s and the rest of train. Offline only."""
import numpy as np
c = np.load('logs/fresh_cb.npz'); s = np.load('logs/oracle_patterns/c003_state.npz')
t = c['t']; bid = c['bid']; ask = c['ask']; tr = c['tr']
reg = s['regime']; tp = s['pred'] + s['fv']; vol5 = s['vol']
ok = (bid > 0) & (ask > 0)
mid = np.where(ok, (bid + ask) / 2, np.nan)
idx = np.where(ok, np.arange(len(t)), 0); np.maximum.accumulate(idx, out=idx); midf = mid[idx]
dm = np.diff(midf, prepend=midf[0]); dm = np.nan_to_num(dm)
cs2 = np.cumsum(dm * dm); csv = np.cumsum(np.abs(tr)); csn = np.cumsum(dm != 0); css = np.cumsum(tr)
def win(cs, i, w):
    j = np.searchsorted(t, t[i] - w, side='right') - 1
    return cs[i] - (cs[j] if j >= 0 else 0)
on = np.flatnonzero(np.diff(reg) == 1) + 1; t_on = t[on]
nxt = np.searchsorted(t_on, t, side='right')
dt_on = np.where(nxt < len(t_on), t_on[np.minimum(nxt, len(t_on) - 1)] - t, 10**12)
rows = []; last = -10**18
for i in np.flatnonzero(ok & (reg == 0) & (np.abs(tp) > 0.5)):
    if t[i] - last < 50_000:
        continue
    j = np.searchsorted(t, t[i] + 5000); jj = max(j - 1, i)
    if ask[jj] - bid[jj] != 1:
        continue
    last = t[i]
    sg = 1 if tp[i] > 0 else -1
    px = ask[jj] if sg > 0 else bid[jj]
    e1 = sg * (midf[np.searchsorted(t, t[i] + 1_005_000) - 1] - px)
    f = {'vol5': vol5[i], 'abs_tp': abs(tp[i])}
    for w in (250_000, 500_000, 1_000_000, 2_000_000):
        f[f'rv{w//1000}'] = np.sqrt(win(cs2, i, w) * 1e6 / w)
        f[f'vlm{w//1000}'] = win(csv, i, w)
        f[f'nchg{w//1000}'] = win(csn, i, w)
        f[f'mv{w//1000}'] = abs(midf[i] - midf[max(np.searchsorted(t, t[i] - w) - 1, 0)])
        f[f'algn_flow{w//1000}'] = sg * win(css, i, w)
    f['n_ev100'] = i - np.searchsorted(t, t[i] - 100_000)
    rows.append((t[i], dt_on[i] < 1_000_000, e1, f))
T = np.array([r[0] for r in rows]); L = np.array([r[1] for r in rows]); E = np.array([r[2] for r in rows])
names = list(rows[0][3]); F = np.array([[r[3][k] for k in names] for r in rows])
def auc(x, y):
    r = np.argsort(np.argsort(x)); n1 = y.sum(); n0 = len(y) - n1
    return (r[y].sum() - n1 * (n1 - 1) / 2) / (n1 * n0) if n1 and n0 else np.nan
print(f'samples {len(E)}; pre-onset(1s) {L.sum()}; mean edge all {E.mean():+.2f}, pre-onset {E[L].mean():+.2f}')
for part, m in [('design [0,1350)', T < 1350e6), ('rest [1350,3600)', T >= 1350e6)]:
    print('==', part, 'n', m.sum(), 'pre-onset', L[m].sum())
    for k, nm in enumerate(names):
        x = F[m, k]; y = L[m]; e = E[m]
        q95, q99 = np.quantile(x, [.95, .99])
        print(f'  {nm:14s} AUC {auc(x, y):.3f}  top5% edge {e[x >= q95].mean():+.2f} (pre {y[x >= q95].mean():.2f})'
              f'  top1% edge {e[x >= q99].mean():+.2f} (pre {y[x >= q99].mean():.2f})')
