import numpy as np
A = np.load('/tmp/qm-paired/audit_C006_train.npz'); T = A['t']; M = (A['bid'] + A['ask']) / 2.0; d = A['diag']
Z = np.load('/tmp/qm-paired/send_C006_train.npz'); S = Z['sends']; E = Z['events']
def mid_at(x): return M[np.clip(np.searchsorted(T, x, side='right') - 1, 0, len(M) - 1)]
filled = {}
for o, t, st, q, p in E:
    if st in (1, 2): filled[o] = filled.get(o, 0) + q
ioc = S[S[:, 5] == 1]; lim = S[S[:, 5] == 0]
fq = np.array([filled.get(o, 0) for o in ioc[:, 0]])
print(f'IOC sends {len(ioc)}  lots sent {ioc[:,4].sum()}  lots filled {fq.sum()} ({fq.sum()/ioc[:,4].sum():.0%})  fully missed {np.mean(fq==0):.0%}  partial {np.mean((fq>0)&(fq<ioc[:,4])):.0%}')
miss = fq == 0
for h in (0.5, 1, 5):
    mk = ioc[:, 2] * (mid_at(ioc[:, 1] + h * 1e6) - ioc[:, 3])
    unf = ioc[:, 4] - fq
    print(f'  missed/unfilled IOC lots: mid at +{h}s vs our limit price, per lot {np.sum(unf*mk)/unf.sum():+.2f}  -> lost opportunity Σ {np.sum(unf*mk):+.0f}   | filled per lot {np.sum(fq*mk)/max(fq.sum(),1):+.2f}')
# how far did price run away: mid at send vs limit
gap = ioc[:, 2] * (mid_at(ioc[:, 1] + 5000) - ioc[:, 3])
print(f'  at activation (+5 ms) mid beyond our IOC limit: missed {np.mean(gap[miss] > 0):.0%}, filled {np.mean(gap[~miss] > 0):.0%}; missed median gap {np.median(gap[miss]):+.1f}')
lq = np.array([filled.get(o, 0) for o in lim[:, 0]])
nc = sum(1 for o, t, st, q, p in E if st == 4)
print(f'LIMIT sends {len(lim)} lots {lim[:,4].sum()} filled {lq.sum()} ({lq.sum()/lim[:,4].sum():.0%}); cancels {nc}; quote sends/min {len(lim)/60:.0f}')
# passive fills by recent realized vol and queue-ahead
t, s, px, q, ah, pred, inv, role = (d[:, i] for i in range(8))
m0 = mid_at(t); rv = np.abs(m0 - mid_at(t - 2e6)) + np.abs(mid_at(t - 2e6) - mid_at(t - 4e6))
mk1, mk5 = s * (mid_at(t + 1e6) - px), s * (mid_at(t + 5e6) - px)
def row(lbl, sel):
    if sel.sum() == 0: return
    Q = q[sel]; print(f'  {lbl:30s} n={sel.sum():5d} lots={Q.sum():7.0f}  1s {np.sum(Q*mk1[sel])/Q.sum():+5.2f}  5s {np.sum(Q*mk5[sel])/Q.sum():+5.2f}  Σ5s {np.sum(Q*mk5[sel]):+8.0f}')
pas = role == 0; tk = (role == 8) | (role == 11)
print('Passive fills by |mid move| over last 4 s (vol proxy, ticks):')
for lo, hi in [(0, 1), (1, 3), (3, 8), (8, 1e9)]: row(f'vol {lo}-{hi}', pas & (rv >= lo) & (rv < hi))
print('Passive fills by queue ahead at fill (lots ahead of us):')
for lo, hi in [(-1, 0.5), (0.5, 100), (100, 400), (400, 1e9)]: row(f'ahead {lo}-{hi}', pas & (ah > lo) & (ah <= hi))
print('Passive fills by inventory direction: fill that REDUCES |inv| vs ADDS:')
row('reduces |inv|', pas & (s * inv < 0)); row('adds / from flat', pas & (s * inv >= 0))
print('Takes by recent vol:')
for lo, hi in [(0, 1), (1, 3), (3, 8), (8, 1e9)]: row(f'vol {lo}-{hi}', tk & (rv >= lo) & (rv < hi))
print('Takes by fill size:')
for lo, hi in [(0, 20), (20, 60), (60, 120), (120, 1e9)]: row(f'size {lo}-{hi}', tk & (q > lo) & (q <= hi))
print('Takes: reduce |inv| (flip leg) vs add:')
row('reduces |inv|', tk & (s * inv < 0)); row('adds', tk & (s * inv >= 0))
