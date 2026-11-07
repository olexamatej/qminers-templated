"""Per-event visible-book features (20 ticks from each side's best), market only."""
import numpy as np, collections
F='../qminers-templated/data/snapshots/88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4.csv'
P0 = 8000; NP = 4000
vb = np.zeros(NP, np.int64); va = np.zeros(NP, np.int64)
orders = {}
fifo = {'B': collections.defaultdict(collections.deque), 'A': collections.defaultdict(collections.deque)}
best_b = -1; best_a = 10**9
N = 2193064
T = np.zeros(N); DB = np.zeros(N, np.int32); DA = np.zeros(N, np.int32)
EVT = np.zeros(N, np.int8)  # 1 ins G, 2 ins F, 3 cancel
ESIDE = np.zeros(N, np.int8)  # +1 B, -1 A
EVIS = np.zeros(N, np.int8)  # cancel was within visible range (20 ticks of best before event)
ETOUCH = np.zeros(N, np.int8)
EVOL = np.zeros(N, np.int32)
EPRICE = np.zeros(N, np.int32)
BB = np.zeros(N, np.int32); BA = np.zeros(N, np.int32)
def recompute_best():
    global best_b, best_a
    nz = np.nonzero(vb)[0]; best_b = (nz[-1] + P0) if len(nz) else -1
    nz = np.nonzero(va)[0]; best_a = (nz[0] + P0) if len(nz) else 10**9
i = 0
with open(F) as f:
    next(f)
    for line in f:
        tt, op, oid, side, vol, price, life = line.rstrip('\n').split(',')
        T[i] = float(tt)
        if op == 'Cancel':
            EVT[i] = 3
            o = orders.pop(oid, None)
            if o is not None:
                s, p, q = o
                ESIDE[i] = 1 if s == 'B' else -1; EVOL[i] = q; EPRICE[i] = p
                if s == 'B':
                    EVIS[i] = (best_b - p) < 20; ETOUCH[i] = p == best_b
                    vb[p - P0] -= q
                    if p == best_b and vb[p - P0] == 0: recompute_best()
                else:
                    EVIS[i] = (p - best_a) < 20; ETOUCH[i] = p == best_a
                    va[p - P0] -= q
                    if p == best_a and va[p - P0] == 0: recompute_best()
        else:
            q = int(vol); p = int(price)
            EVT[i] = 1 if life == 'G' else 2; ESIDE[i] = 1 if side == 'B' else -1; EVOL[i] = q; EPRICE[i] = p
            if side == 'B':
                while q > 0 and best_a <= p:
                    dq = fifo['A'][best_a]
                    while q > 0 and dq:
                        oid2 = dq[0]; o2 = orders.get(oid2)
                        if o2 is None: dq.popleft(); continue
                        x = min(q, o2[2]); o2[2] -= x; q -= x; va[best_a - P0] -= x
                        if o2[2] == 0: dq.popleft(); orders.pop(oid2)
                    if va[best_a - P0] == 0: recompute_best()
                    elif q > 0: break
                if q > 0 and life == 'G':
                    orders[oid] = ['B', p, q]; fifo['B'][p].append(oid); vb[p - P0] += q
                    if p > best_b: best_b = p
            else:
                while q > 0 and best_b >= p and best_b > 0:
                    dq = fifo['B'][best_b]
                    while q > 0 and dq:
                        oid2 = dq[0]; o2 = orders.get(oid2)
                        if o2 is None: dq.popleft(); continue
                        x = min(q, o2[2]); o2[2] -= x; q -= x; vb[best_b - P0] -= x
                        if o2[2] == 0: dq.popleft(); orders.pop(oid2)
                    if vb[best_b - P0] == 0: recompute_best()
                    elif q > 0: break
                if q > 0 and life == 'G':
                    orders[oid] = ['A', p, q]; fifo['A'][p].append(oid); va[p - P0] += q
                    if p < best_a: best_a = p
        BB[i] = best_b; BA[i] = best_a if best_a < 10**9 else -1
        if best_b > 0: DB[i] = vb[best_b - P0 - 19: best_b - P0 + 1].sum()
        if best_a < 10**9: DA[i] = va[best_a - P0: best_a - P0 + 20].sum()
        i += 1
np.savez_compressed('r2_vis.npz', t=T[:i], db=DB[:i], da=DA[:i], evt=EVT[:i], eside=ESIDE[:i], evis=EVIS[:i], etouch=ETOUCH[:i], evol=EVOL[:i], eprice=EPRICE[:i], bid=BB[:i], ask=BA[:i])
print('done', i)
