"""Event-level FIFO book reconstruction for the Round 3 TRAIN segment only.

Reads exactly the first N_TRAIN rows (all events with Time < 3600 s per the
locked manifest) and never loads validation/test rows.
Outputs numpy arrays to OUT/core.npz.
"""
import collections
import sys
import numpy as np
import pandas as pd

SRC = sys.argv[1]
OUT = sys.argv[2]
N_TRAIN = 1_439_836

df = pd.read_csv(SRC, nrows=N_TRAIN)
assert len(df) == N_TRAIN
assert df["Time"].max() < 3600.0, df["Time"].max()
t_us = np.rint(df["Time"].to_numpy() * 1e6).astype(np.int64)
is_ins = (df["Operation"] == "Insert").to_numpy()
oid = df["OrderId"].to_numpy().astype(np.int64)
side = np.where(df["Side"].to_numpy() == "B", 0, np.where(df["Side"].to_numpy() == "A", 1, -1)).astype(np.int8)
vol = df["Volume"].fillna(0).to_numpy().astype(np.int64)
price = df["Price"].fillna(0).to_numpy().astype(np.int64)
life = np.where(df["Lifespan"].to_numpy() == "F", 1, np.where(df["Lifespan"].to_numpy() == "G", 0, -1)).astype(np.int8)
del df

pmin = int(price[is_ins].min()) - 2
pmax = int(price[is_ins].max()) + 2
P = pmax - pmin + 1
qty = [np.zeros(P, dtype=np.int64), np.zeros(P, dtype=np.int64)]  # 0 bid, 1 ask
queues = [collections.defaultdict(collections.deque), collections.defaultdict(collections.deque)]
orders = {}  # oid -> [side, price, rem, t_ins, life, orig, ev_idx, passive_filled]
best = [None, None]

N = len(t_us)
bb = np.full(N, -1, np.int64); ba = np.full(N, -1, np.int64)
bq = np.zeros(N, np.int64); aq = np.zeros(N, np.int64)

trades = []  # ev, t, price, q, aggr_side, aggr_life, aggr_oid, pass_oid, pass_age, pass_orig, aggr_orig, aggr_limit, depth_ticks
ins_rec = []  # ev, oid, side, price, vol, life, t, bb_before, ba_before, imm_filled, rested
can_rec = []  # ev, oid, found, side, price, age, rem, orig, passive_filled, bb_at, ba_at
fate = {}  # oid -> (kind 1=filled 2=cancel, t)

qb, qa = qty
tl = t_us.tolist(); il = is_ins.tolist(); ol = oid.tolist(); sl = side.tolist()
vl = vol.tolist(); pl = price.tolist(); ll = life.tolist()

def next_best(s, start):
    q = qty[s]
    if s == 0:
        i = start - pmin
        while i >= 0 and q[i] == 0:
            i -= 1
        return None if i < 0 else i + pmin
    i = start - pmin
    while i < P and q[i] == 0:
        i += 1
    return None if i >= P else i + pmin

dup_ids = 0
for k in range(N):
    t = tl[k]
    if il[k]:
        s = sl[k]; p = pl[k]; v = vl[k]; lf = ll[k]; o = ol[k]
        if o in orders:
            dup_ids += 1
        b0 = best[0]; a0 = best[1]
        rem = v
        opp = 1 - s
        start_best = best[opp]
        while rem > 0 and best[opp] is not None and ((s == 0 and best[opp] <= p) or (s == 1 and best[opp] >= p)):
            lvl = best[opp]
            dq = queues[opp][lvl]
            while rem > 0 and dq:
                po = dq[0]
                rec = orders.get(po)
                if rec is None or rec[2] == 0 or rec[1] != lvl:
                    dq.popleft(); continue
                q = rem if rem < rec[2] else rec[2]
                trades.append((k, t, lvl, q, s, lf, o, po, t - rec[3], rec[5], v, p, abs(lvl - start_best)))
                rem -= q; rec[2] -= q; rec[7] += q
                qty[opp][lvl - pmin] -= q
                if rec[2] == 0:
                    dq.popleft(); del orders[po]; fate[po] = (1, t)
            if qty[opp][lvl - pmin] == 0:
                best[opp] = next_best(opp, lvl)
        imm = v - rem
        rested = 0
        if rem > 0 and lf == 0:
            orders[o] = [s, p, rem, t, lf, v, k, 0]
            queues[s][p].append(o)
            qty[s][p - pmin] += rem
            rested = rem
            if best[s] is None or (s == 0 and p > best[s]) or (s == 1 and p < best[s]):
                best[s] = p
        elif imm == v:
            fate[o] = (1, t)
        ins_rec.append((k, o, s, p, v, lf, t, -1 if b0 is None else b0, -1 if a0 is None else a0, imm, rested))
    else:
        o = ol[k]
        rec = orders.pop(o, None)
        if rec is None:
            can_rec.append((k, o, 0, -1, -1, -1, 0, 0, 0, -1 if best[0] is None else best[0], -1 if best[1] is None else best[1]))
        else:
            s, p, rem = rec[0], rec[1], rec[2]
            can_rec.append((k, o, 1, s, p, t - rec[3], rem, rec[5], rec[7], -1 if best[0] is None else best[0], -1 if best[1] is None else best[1]))
            qty[s][p - pmin] -= rem
            fate[o] = (2, t)
            if qty[s][p - pmin] == 0 and best[s] == p:
                best[s] = next_best(s, p)
    b = best[0]; a = best[1]
    if b is not None:
        bb[k] = b; bq[k] = qb[b - pmin]
    if a is not None:
        ba[k] = a; aq[k] = qa[a - pmin]
    if b is not None and a is not None and b >= a:
        raise RuntimeError(f"crossed book at {k}")

tr = np.array(trades, dtype=np.int64).reshape(-1, 13)
ins = np.array(ins_rec, dtype=np.int64).reshape(-1, 11)
can = np.array(can_rec, dtype=np.int64).reshape(-1, 11)
fo = np.array([(o, f[0], f[1]) for o, f in fate.items()], dtype=np.int64).reshape(-1, 3)
resting_end = np.array([(o, r[0], r[1], r[2], r[3], r[5]) for o, r in orders.items()], dtype=np.int64).reshape(-1, 6)
np.savez_compressed(OUT, t_us=t_us, is_ins=is_ins, oid=oid, side=side, vol=vol, price=price, life=life,
                    bb=bb, ba=ba, bq=bq, aq=aq, trades=tr, ins=ins, can=can, fate=fo, resting_end=resting_end,
                    pmin=pmin)
print("events", N, "trades", len(tr), "inserts", len(ins), "cancels", len(can), "dup_ids", dup_ids,
      "resting_end", len(resting_end), "price range", pmin, pmax)
