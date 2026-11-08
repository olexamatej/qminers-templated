"""R3 TRAIN ONLY (t < 3600 s). Rebuild the market-only book row by row (price-time FIFO, as simulator/_execute_taker)
and dump one record per insert: arrival touch, fate, fills, lifetime. Output: npz in /tmp/r3bait (bulk, ignored)."""
import gzip, heapq, collections, sys, numpy as np
F = sys.argv[1] if len(sys.argv) > 1 else '/home/lufy/hackathons/qminers/qminers-templated/data/round3.csv.gz'
OUT = sys.argv[2] if len(sys.argv) > 2 else '/tmp/r3bait/inserts.npz'
END = 3600.0
lv = {True: collections.defaultdict(int), False: collections.defaultdict(int)}
fifo = {True: collections.defaultdict(collections.deque), False: collections.defaultdict(collections.deque)}
hb, ha = [], []
id2rec = {}
orders = {}  # oid -> [side, price, rem, rec_index]
def best(s):
    h = hb if s else ha
    while h:
        p = -h[0] if s else h[0]
        if lv[s].get(p, 0) > 0: return p
        heapq.heappop(h)
    return None
# per-insert columns
I_t=[];I_row=[];I_id=[];I_side=[];I_px=[];I_vol=[];I_ioc=[];I_bb=[];I_ba=[];I_bbq=[];I_baq=[]
I_taken=[];I_rested=[];I_filled_as_maker=[];I_first_fill_t=[];I_end_t=[];I_end_kind=[]
# per-row mid after the row (for markouts)
R_t=[];R_bb=[];R_ba=[];R_op=[];R_rec=[];R_pbb=[];R_pba=[]
# trades: t, price, qty, taker_rec, maker_rec, aggressor_buy
T_t=[];T_px=[];T_q=[];T_taker=[];T_maker=[];T_buy=[]
row = 0
with gzip.open(F, 'rt') as f:
    next(f)
    for line in f:
        tt, op, oid, sd, vol, pr, life = line.rstrip('\r\n').split(',')
        t = float(tt)
        if t >= END: break
        oid = int(oid)
        _pb = best(True); _pa = best(False)
        R_pbb.append(_pb if _pb is not None else -1); R_pba.append(_pa if _pa is not None else -1)
        if op == 'Insert':
            R_op.append(0); R_rec.append(len(I_t))
            side = sd == 'B'; p = int(pr); v = int(vol); ioc = life == 'F'
            bb = best(True); ba = best(False)
            k = len(I_t)
            id2rec[oid] = k
            I_t.append(t); I_row.append(row); I_id.append(oid); I_side.append(side); I_px.append(p); I_vol.append(v); I_ioc.append(ioc)
            I_bb.append(bb if bb is not None else -1); I_ba.append(ba if ba is not None else -1)
            I_bbq.append(lv[True][bb] if bb is not None else 0); I_baq.append(lv[False][ba] if ba is not None else 0)
            I_filled_as_maker.append(0); I_first_fill_t.append(np.nan); I_end_t.append(np.nan); I_end_kind.append(0)
            rem = v; opp = not side; taken = 0
            while rem > 0:
                bp = best(opp)
                if bp is None or (side and bp > p) or ((not side) and bp < p): break
                dq = fifo[opp][bp]
                while rem > 0 and dq:
                    o = orders.get(dq[0])
                    if o is None: dq.popleft(); continue
                    x = min(o[2], rem); o[2] -= x; rem -= x; lv[opp][bp] -= x; taken += x
                    mk = o[3]
                    I_filled_as_maker[mk] += x
                    if np.isnan(I_first_fill_t[mk]): I_first_fill_t[mk] = t
                    T_t.append(t); T_px.append(bp); T_q.append(x); T_taker.append(k); T_maker.append(mk); T_buy.append(side)
                    if o[2] == 0:
                        orders.pop(dq.popleft()); I_end_t[mk] = t; I_end_kind[mk] = 1  # 1 = fully filled
            I_taken.append(taken)
            rested = rem > 0 and not ioc
            I_rested.append(rem if rested else 0)
            if rested:
                orders[oid] = [side, p, rem, k]
                if lv[side][p] <= 0: heapq.heappush(hb if side else ha, -p if side else p)
                lv[side][p] += rem; fifo[side][p].append(oid)
            else:
                I_end_t[k] = t; I_end_kind[k] = 3  # 3 = IOC/no residual
        else:
            R_op.append(1); R_rec.append(id2rec.get(oid, -1))
            o = orders.pop(oid, None)
            if o:
                lv[o[0]][o[1]] -= o[2]
                I_end_t[o[3]] = t; I_end_kind[o[3]] = 2  # 2 = cancelled (possibly after partial fill)
        b = best(True); a = best(False)
        R_t.append(t); R_bb.append(b if b is not None else -1); R_ba.append(a if a is not None else -1)
        row += 1
np.savez_compressed(OUT,
    I_t=np.array(I_t), I_row=np.array(I_row), I_id=np.array(I_id), I_side=np.array(I_side), I_px=np.array(I_px), I_vol=np.array(I_vol),
    I_ioc=np.array(I_ioc), I_bb=np.array(I_bb), I_ba=np.array(I_ba), I_bbq=np.array(I_bbq), I_baq=np.array(I_baq),
    I_taken=np.array(I_taken), I_rested=np.array(I_rested), I_fm=np.array(I_filled_as_maker), I_fft=np.array(I_first_fill_t),
    I_end_t=np.array(I_end_t), I_end_kind=np.array(I_end_kind),
    R_t=np.array(R_t), R_bb=np.array(R_bb), R_ba=np.array(R_ba), R_op=np.array(R_op,dtype=np.int8), R_rec=np.array(R_rec), R_pbb=np.array(R_pbb), R_pba=np.array(R_pba),
    T_t=np.array(T_t), T_px=np.array(T_px), T_q=np.array(T_q), T_taker=np.array(T_taker), T_maker=np.array(T_maker), T_buy=np.array(T_buy))
print('rows', row, 'inserts', len(I_t), 'trades', len(T_t))
