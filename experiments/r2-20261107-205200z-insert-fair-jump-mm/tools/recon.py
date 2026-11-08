"""Reconstruct L1 book + trades from the R2 tape (market only). Outputs npz with per-event arrays."""
import sys, numpy as np, collections, heapq
path = sys.argv[1]; out = sys.argv[2]
orders = {}  # id -> [side, price, remaining]
levels = {'B': collections.defaultdict(collections.deque), 'A': collections.defaultdict(collections.deque)}
lvlvol = {'B': collections.defaultdict(int), 'A': collections.defaultdict(int)}
bheap = []; aheap = []
T=[]; BB=[]; BA=[]; BV=[]; AV=[]
TT=[]; TP=[]; TQ=[]; TS=[]  # trades: time, price, qty, aggressor side (+1 buy, -1 sell)
def best(side):
    h = bheap if side=='B' else aheap
    lv = lvlvol[side]
    while h:
        p = -h[0] if side=='B' else h[0]
        if lv.get(p,0) > 0: return p
        heapq.heappop(h)
    return None
def add(side, p):
    if side=='B': heapq.heappush(bheap, -p)
    else: heapq.heappush(aheap, p)
with open(path) as f:
    next(f)
    for line in f:
        t, op, oid, side, vol, price, life = line.rstrip('\n').split(',')
        t = float(t)
        if op == 'Cancel':
            o = orders.pop(oid, None)
            if o is not None and o[2] > 0:
                lvlvol[o[0]][o[1]] -= o[2]
                o[2] = 0
        else:
            vol = int(vol); price = int(price)
            opp = 'A' if side == 'B' else 'B'
            rem = vol
            while rem > 0:
                bp = best(opp)
                if bp is None: break
                if side == 'B' and bp > price: break
                if side == 'A' and bp < price: break
                dq = levels[opp][bp]
                while rem > 0 and dq:
                    o2id = dq[0]
                    o2 = orders.get(o2id)
                    if o2 is None or o2[2] == 0:
                        dq.popleft(); continue
                    q = min(rem, o2[2])
                    o2[2] -= q; rem -= q; lvlvol[opp][bp] -= q
                    TT.append(t); TP.append(bp); TQ.append(q); TS.append(1 if side=='B' else -1)
                    if o2[2] == 0:
                        dq.popleft(); orders.pop(o2id, None)
                if not dq or lvlvol[opp][bp] <= 0:
                    pass
            if rem > 0 and life == 'G':
                orders[oid] = [side, price, rem]
                if lvlvol[side][price] <= 0: add(side, price)
                levels[side][price].append(oid)
                lvlvol[side][price] += rem
        b = best('B'); a = best('A')
        T.append(t); BB.append(b if b is not None else -1); BA.append(a if a is not None else -1)
        BV.append(lvlvol['B'][b] if b is not None else 0); AV.append(lvlvol['A'][a] if a is not None else 0)
np.savez_compressed(out, t=np.array(T), bid=np.array(BB), ask=np.array(BA), bv=np.array(BV), av=np.array(AV),
                    tt=np.array(TT), tp=np.array(TP), tq=np.array(TQ), ts=np.array(TS))
print('done', len(T), len(TT))
