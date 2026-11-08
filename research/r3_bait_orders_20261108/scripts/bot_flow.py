"""R3 TRAIN. Does any participant class trade ahead of moves? Lead/lag of class inventory changes vs mid changes, and
class net flow in the 5 s before each >=15-tick jump (signed by jump direction). usage: bot_flow.py <bot_inv.npz> <jumps.csv> <inserts.npz>"""
import sys, numpy as np, pandas as pd
b = np.load(sys.argv[1], allow_pickle=True); j = pd.read_csv(sys.argv[2]); d = dict(np.load(sys.argv[3]))
grid, mid, cls, inv = b['grid'], b['mid'], list(b['cls']), b['inv']
dm = np.diff(mid)
print('corr of 1 s class inventory change with mid change: same second | next second | next 10 s')
for c, x in zip(cls, inv):
    dx = np.diff(x); n10 = np.r_[[mid[i + 11] - mid[i + 1] for i in range(len(dm) - 10)], [np.nan] * 10]
    v = np.isfinite(n10)
    print(f'  {c:14s} {np.corrcoef(dx, dm)[0,1]:+.3f} | {np.corrcoef(dx[:-1], dm[1:])[0,1]:+.3f} | {np.corrcoef(dx[v], n10[v])[0,1]:+.3f}')
# event-level flow before jumps from the insert classes (exact times, not 1 s grid)
cl = b['ins_cls']; Tt, Tq, Tk, Tm, Tb = d['T_t'], d['T_q'], d['T_taker'], d['T_maker'], d['T_buy']
sg = np.where(Tb, 1, -1)
print('\nnet flow (lots, signed by jump direction) in [-5 s, -0.1 s] before each >=15-tick jump onset:')
rows = []
for on, mv in zip(j.onset, j.move):
    w = (Tt >= on - 5) & (Tt < on - 0.1); s = np.sign(mv); r = dict(onset=on, move=mv)
    for c in ('T IOC large', 'T IOC small'):
        m = w & (cl[Tk] == c); r[c] = int(s * (sg[m] * Tq[m]).sum())
    rows.append(r)
x = pd.DataFrame(rows); print(x.to_string(index=False))
for c in ('T IOC large', 'T IOC small'):
    print(f'{c}: pre-jump flow WITH the jump {int((x[c] > 0).sum())}, AGAINST {int((x[c] < 0).sum())}, zero {int((x[c] == 0).sum())}')
