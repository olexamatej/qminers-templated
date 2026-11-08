"""Gate timing: IOC edge of C003's take forecast at spread 1 in CALM callbacks, bucketed by time to the next gate
onset (hindsight) and time since the last gate exit. Shows how much edge the gated rule could harvest if the
gate came earlier / left later. Offline, train only (continuous C003 replay state)."""
import numpy as np
c = np.load('logs/fresh_cb.npz'); s = np.load('logs/oracle_patterns/c003_state.npz')
t = c['t']; bid = c['bid']; ask = c['ask']
reg = s['regime']; tp_g = s['pred'] + s['fv']; tp_c = s['pred']; cal = s['cal_r']
ok = (bid > 0) & (ask > 0)
mid = np.where(ok, (bid + ask) / 2, np.nan)
idx = np.where(ok, np.arange(len(t)), 0); np.maximum.accumulate(idx, out=idx); midf = mid[idx]
on = np.flatnonzero(np.diff(reg) == 1) + 1; off = np.flatnonzero(np.diff(reg) == -1) + 1
t_on = t[on]; t_off = t[off]
H = (100_000, 1_000_000, 2_000_000)
def edge(sel, tp):
    rows = []; last = -10**18
    for i in sel:
        if t[i] - last < 50_000:
            continue
        last = t[i]
        sg = 1 if tp[i] > 0 else -1
        j = np.searchsorted(t, t[i] + 5000); jj = max(j - 1, i)
        if ask[jj] - bid[jj] != 1:
            continue
        px = ask[jj] if sg > 0 else bid[jj]
        rows.append([sg * (midf[np.searchsorted(t, t[i] + 5000 + h) - 1] - px) for h in H] + [t[i]])
    return np.array(rows)
nxt = np.searchsorted(t_on, t, side='right'); prv = np.searchsorted(t_off, t, side='right') - 1
dt_on = np.where(nxt < len(t_on), t_on[np.minimum(nxt, len(t_on) - 1)] - t, 10**12)
dt_off = np.where(prv >= 0, t - t_off[np.maximum(prv, 0)], 10**12)
base = ok & (reg == 0) & (ask - bid == 1)
for lab, tp, th in [('gated t_pred (pred+fv) > .5', tp_g, 0.5), ('calm pred > .85', tp_c, 0.85)]:
    print('==', lab)
    for name, m in [('to onset <0.5s', dt_on < 500_000), ('to onset 0.5-1s', (dt_on >= 500_000) & (dt_on < 1_000_000)),
                    ('to onset 1-2s', (dt_on >= 1_000_000) & (dt_on < 2_000_000)),
                    ('since exit <1s', dt_off < 1_000_000), ('since exit 1-3s', (dt_off >= 1_000_000) & (dt_off < 3_000_000)),
                    ('since exit 3-10s', (dt_off >= 3_000_000) & (dt_off < 10_000_000)),
                    ('other calm', (dt_on >= 2_000_000) & (dt_off >= 10_000_000))]:
        R = edge(np.flatnonzero(base & m & (np.abs(tp) > th)), tp)
        if len(R):
            print(f'  {name:16s} n={len(R):5d} ' + ' '.join(f'{h/1e6:g}s {R[:, k].mean():+.2f}' for k, h in enumerate(H)))
