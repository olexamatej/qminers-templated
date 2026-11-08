"""Tape-only (no-us) measurement of the a7 deep-insert signal on Round 3 TRAIN ONLY [0, 3600) s.

Rebuilds the market-only book from data/round3.csv.gz exactly as the simulator feed sees it
(price-time FIFO matching, IOC residuals dropped), and for every resting LIMIT insert that lands
DI_MIN..DI_MAX ticks behind its own side's best price measures the mid markout in the direction
"the price moves TOWARD the insert" (a deep bid insert -> sign -1), at several horizons.

usage: uv run python .../a7/di_scan.py [csv]  -> prints a table per (depth bucket, size bucket)
"""
import bisect
import collections
import gzip
import heapq
import sys

CSV = sys.argv[1] if len(sys.argv) > 1 else 'data/round3.csv.gz'
END = 3600.0
HS = (0.005, 0.05, 0.1, 0.5, 1.0, 3.0)          # markout horizons, seconds

lv = {True: collections.defaultdict(int), False: collections.defaultdict(int)}
fifo = {True: collections.defaultdict(collections.deque), False: collections.defaultdict(collections.deque)}
heap = {True: [], False: []}
orders = {}


def best(s):
    h = heap[s]
    while h:
        p = -h[0] if s else h[0]
        if lv[s].get(p, 0) > 0:
            return p
        heapq.heappop(h)
    return None


T = []
MID = []
EV = []        # (row index, sign, depth, quantity)
with gzip.open(CSV, 'rt') as f:
    next(f)
    for line in f:
        tt, op, oid, sd, vol, pr, life = line.rstrip('\r\n').split(',')
        t = float(tt)
        if t >= END:
            break
        oid = int(oid)
        if op == 'Insert':
            side = sd == 'B'
            p = int(pr)
            v = int(vol)
            ioc = life == 'F'
            rem = v
            opp = not side
            while rem > 0:
                bp = best(opp)
                if bp is None or (side and bp > p) or ((not side) and bp < p):
                    break
                dq = fifo[opp][bp]
                while rem > 0 and dq:
                    o = orders.get(dq[0])
                    if o is None:
                        dq.popleft()
                        continue
                    x = min(o[2], rem)
                    o[2] -= x
                    rem -= x
                    lv[opp][bp] -= x
                    if o[2] == 0:
                        orders.pop(dq.popleft())
            if rem > 0 and not ioc:
                orders[oid] = [side, p, rem]
                if lv[side][p] <= 0:
                    heapq.heappush(heap[side], -p if side else p)
                lv[side][p] += rem
                fifo[side][p].append(oid)
                bb, ba = best(True), best(False)
                if bb and ba:
                    d = (bb - p) if side else (p - ba)
                    if 1 <= d <= 19:
                        EV.append((len(T), -1 if side else 1, d, v))
        else:
            o = orders.pop(oid, None)
            if o:
                lv[o[0]][o[1]] -= o[2]
        b, a = best(True), best(False)
        T.append(t)
        MID.append((b + a) * 0.5 if b and a else None)

print(f'rows {len(T)}, resting LIMIT inserts 1..19 ticks behind own best: {len(EV)}')
buckets = {}
for i, sign, d, q in EV:
    t0 = T[i]
    g = {}
    for h in HS:
        j = bisect.bisect_right(T, t0 + h) - 1
        g[h] = None
        while j < len(T) and MID[j] is None:
            j += 1
        if j < len(MID) and MID[i] is not None:
            g[h] = sign * (MID[j] - MID[i])
    db = '8-19' if 8 <= d <= 19 else ('1-2' if d <= 2 else '3-7')
    qb = ('>=1000' if q >= 1000 else '500-999' if q >= 500 else '200-499' if q >= 200
          else '100-199' if q >= 100 else '<100')
    k = (db, qb)
    s = buckets.setdefault(k, [0] + [0.0] * len(HS) + [0] * len(HS))
    s[0] += 1
    for n, h in enumerate(HS):
        if g[h] is not None:
            s[1 + n] += g[h]
            s[1 + len(HS) + n] += 1

print(f"{'depth':6} {'size':8} {'n':>7} " + ' '.join(f'{"@" + str(h) + "s":>8}' for h in HS))
for (db, qb), s in sorted(buckets.items()):
    ms = ' '.join(f'{s[1 + n] / s[1 + len(HS) + n]:8.3f}' if s[1 + len(HS) + n] else '     n/a'
                  for n in range(len(HS)))
    print(f'{db:6} {qb:8} {s[0]:7d} {ms}')
print('gain = sign*(mid(t+h)-mid(t)), sign=-1 for a bid insert (price expected to fall toward it)')
