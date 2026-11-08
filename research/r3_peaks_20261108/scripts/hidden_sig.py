"""Describe what a strategy can see around hidden rows (deep inserts vs. non-matching IOCs) on R3 train.

uv run python research/r3_peaks_20261108/scripts/hidden_sig.py <out.pkl>

Rebuilds the L3 book from data/round3.csv rows with t < 3600 s (price-time FIFO, IOC residual cancelled),
classifies every row by its public footprint and, for each *hidden* row (no visible book change, no trade),
records only features observable in the callback stream (20-tick snapshot, trades, timestamps, id gaps).
Labels (deep side, IOC miss, hidden cancel) and the forward mid path come from the CSV and are for evaluation only.
"""
import collections
import heapq
import sys

import numpy as np
import pandas as pd

END = 3600.0
DEPTH = 20


def main(out):
    t_l, op_l, oid_l, side_l, vol_l, px_l, ioc_l = [], [], [], [], [], [], []
    with open('data/round3.csv') as f:
        next(f)
        for line in f:
            tt, op, oid, sd, vol, pr, life = line.rstrip('\n').split(',')
            t = float(tt)
            if t >= END:
                break
            t_l.append(t); op_l.append(op == 'Insert'); oid_l.append(int(oid)); side_l.append(sd == 'B')
            vol_l.append(int(vol) if vol else 0); px_l.append(int(pr) if pr else 0); ioc_l.append(life == 'F')
    n = len(t_l)
    orders = {}
    lv = {True: collections.defaultdict(int), False: collections.defaultdict(int)}
    fifo = {True: collections.defaultdict(collections.deque), False: collections.defaultdict(collections.deque)}
    heaps = {True: [], False: []}

    def best(s):
        h = heaps[s]
        while h:
            p = -h[0] if s else h[0]
            if lv[s].get(p, 0) > 0:
                return p
            heapq.heappop(h)
        return None

    # per-row arrays
    T = np.array(t_l)
    BID = np.full(n, -1, np.int64); ASK = np.full(n, -1, np.int64)
    BQ = np.zeros(n, np.int64); AQ = np.zeros(n, np.int64)
    KIND = np.empty(n, dtype=object)  # vis_ins, deep_ins, traded, ioc_miss, cancel_vis, cancel_hid
    SIDE = np.zeros(n, np.int8)       # +1 bid / -1 ask side of the row's order
    BEH = np.zeros(n, np.int64)       # ticks behind own best (inserts)
    TVOL = np.zeros(n, np.int64); TSV = np.zeros(n, np.int64)
    for r in range(n):
        s = side_l[r]; p = px_l[r]
        if op_l[r]:
            rem = vol_l[r]; opp = not s; traded = 0; sv = 0
            while rem > 0:
                bp = best(opp)
                if bp is None or (s and bp > p) or ((not s) and bp < p):
                    break
                dq = fifo[opp][bp]
                while rem > 0 and dq:
                    o = orders.get(dq[0])
                    if o is None:
                        dq.popleft(); continue
                    x = min(o[2], rem); o[2] -= x; rem -= x; lv[opp][bp] -= x; traded += x
                    if o[2] == 0:
                        orders.pop(dq.popleft())
            own_before = best(s)
            rested = rem > 0 and not ioc_l[r]
            if rested:
                orders[oid_l[r]] = [s, p, rem]
                if lv[s][p] <= 0:
                    heapq.heappush(heaps[s], -p if s else p)
                lv[s][p] += rem; fifo[s][p].append(oid_l[r])
            beh = (own_before - p if s else p - own_before) if own_before is not None else 0
            BEH[r] = beh; SIDE[r] = 1 if s else -1
            if traded:
                KIND[r] = 'traded'; TVOL[r] = traded; TSV[r] = traded if s else -traded
            elif rested and own_before is not None and beh >= DEPTH:
                KIND[r] = 'deep_ins'
            elif rested:
                KIND[r] = 'vis_ins'
            else:
                KIND[r] = 'ioc_miss'
        else:
            o = orders.pop(oid_l[r], None)
            if o is None:
                KIND[r] = 'cancel_none'
            else:
                bs = best(o[0])
                vis = bs is not None and abs(bs - o[1]) < DEPTH
                lv[o[0]][o[1]] -= o[2]
                KIND[r] = 'cancel_vis' if vis else 'cancel_hid'
                SIDE[r] = 1 if o[0] else -1
        b = best(True); a = best(False)
        if b is not None:
            BID[r] = b; BQ[r] = lv[True][b]
        if a is not None:
            ASK[r] = a; AQ[r] = lv[False][a]
    hidden = np.isin(KIND, ['deep_ins', 'ioc_miss', 'cancel_hid'])
    vis = ~hidden & (KIND != 'cancel_none')
    print(pd.Series(KIND).value_counts().to_string())

    # causal running features at each row, from visible rows only
    last_trade = -1e9; last_touch = -1e9; last_vis = -1e9
    hid_times = collections.deque()
    canc = {1: collections.deque(), -1: collections.deque()}   # (t, qty) visible cancels
    ins = {1: collections.deque(), -1: collections.deque()}    # (t, qty) visible inserts
    trd = collections.deque()                                  # (t, signed vol)
    touch_moves = collections.deque()                          # (t, signed mid change)
    pb = pa = -1
    rows = []
    mid = (BID + ASK) / 2.0
    for r in range(n):
        t = T[r]
        if hidden[r]:
            hid_times.append(t)
            while hid_times and hid_times[0] < t - 0.1:
                hid_times.popleft()
            for d in (1, -1):
                for q in (canc[d], ins[d]):
                    while q and q[0][0] < t - 0.1:
                        q.popleft()
            while trd and trd[0][0] < t - 0.5:
                trd.popleft()
            while touch_moves and touch_moves[0][0] < t - 2.0:
                touch_moves.popleft()
            c50 = {d: sum(q for tt, q in canc[d] if tt >= t - 0.05) for d in (1, -1)}
            n50 = {d: sum(1 for tt, q in canc[d] if tt >= t - 0.05) for d in (1, -1)}
            i50 = {d: sum(1 for tt, q in ins[d] if tt >= t - 0.05) for d in (1, -1)}
            rows.append(dict(
                r=r, t=t, kind=KIND[r], side=int(SIDE[r]), behind=int(BEH[r]),
                spread=int(ASK[r] - BID[r]), bq=int(BQ[r]), aq=int(AQ[r]),
                dt_trade=t - last_trade, dt_touch=t - last_touch, dt_vis=t - last_vis,
                nh10=sum(1 for x in hid_times if x >= t - 0.01), nh30=sum(1 for x in hid_times if x >= t - 0.03),
                nh100=len(hid_times),
                cb50=n50[1], ca50=n50[-1], cbq50=c50[1], caq50=c50[-1],
                cb100=len(canc[1]), ca100=len(canc[-1]), ib50=i50[1], ia50=i50[-1], ib100=len(ins[1]), ia100=len(ins[-1]),
                sv500=sum(v for _, v in trd), sv100=sum(v for tt, v in trd if tt >= t - 0.1),
                mv2s=sum(v for _, v in touch_moves),
            ))
            continue
        if KIND[r] == 'cancel_none':
            continue
        last_vis = t
        if TVOL[r]:
            last_trade = t; trd.append((t, TSV[r]))
        if KIND[r] == 'cancel_vis':
            canc[int(SIDE[r])].append((t, 1))
        elif KIND[r] == 'vis_ins':
            ins[int(SIDE[r])].append((t, 1))
        if BID[r] != pb or ASK[r] != pa:
            if pb > 0 and pa > 0 and BID[r] > 0 and ASK[r] > 0:
                touch_moves.append((t, (BID[r] + ASK[r] - pb - pa) / 2))
            last_touch = t
        pb, pa = BID[r], ASK[r]
    df = pd.DataFrame(rows)
    # forward outcomes (evaluation only): mid change and touch state at fixed horizons
    tt = df.t.values
    for h, name in ((0.005, '5ms'), (0.03, '30ms'), (0.1, '100ms'), (0.3, '300ms'), (1.0, '1s')):
        j = np.searchsorted(T, tt + h, side='right') - 1
        df[f'dmid_{name}'] = mid[j] - mid[df.r.values]
        df[f'bid_{name}'] = BID[j]; df[f'ask_{name}'] = ASK[j]
    df['bid0'] = BID[df.r.values]; df['ask0'] = ASK[df.r.values]
    df.to_pickle(out)
    np.savez_compressed(out + '.book.npz', t=T, bid=BID, ask=ASK, bq=BQ, aq=AQ, kind=KIND.astype('U12'), side=SIDE,
                        beh=BEH, tsv=TSV)
    print(len(df), 'hidden rows ->', out)


if __name__ == '__main__':
    main(sys.argv[1])
