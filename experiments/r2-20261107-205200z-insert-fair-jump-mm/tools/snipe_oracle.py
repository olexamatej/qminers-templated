"""For each jump, replay full book; at each event time tau in the pre-jump window, compute what a buy (up-jump) / sell (down-jump)
IOC sent at tau would fill at tau+5ms (executes before market events with ts > tau+5ms... approx: book state just before first event with t >= tau+0.005),
limited to prices with edge >= E vs post-jump settle mid (mid at +0.5s)."""
import numpy as np, json, collections, heapq
F='../qminers-templated/data/snapshots/88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4.csv'
jumps = json.load(open('jumps.json'))[1:]
d = np.load('r2_l1.npz'); T = d['t']; B = d['bid']; A = d['ask']
def settle(t0):
    i = np.searchsorted(T, t0 + 0.6) - 1
    return (B[i] + A[i]) / 2
windows = [(j['t0'] - 0.3, j['t0'] + 0.3, j) for j in jumps]
orders = {}
lvl = {'B': collections.defaultdict(int), 'A': collections.defaultdict(int)}
results = {id(j): [] for j in jumps}
def side_book(side):
    return {p: v for p, v in lvl[side].items() if v > 0}
def fill_value(side_book_stale, up, pnew, E, cap):
    # up-jump: buy asks with price <= pnew - E, cheapest first
    items = sorted(side_book_stale.items(), reverse=not up)
    got = 0; val = 0
    for p, v in items:
        edge = (pnew - p) if up else (p - pnew)
        if edge < E: break
        q = min(v, cap - got); got += q; val += q * edge
        if got >= cap: break
    return got, val
wi = 0
pending = []  # (exec_time, jump, tau)
with open(F) as f:
    next(f)
    for line in f:
        tt, op, oid, side, vol, price, life = line.rstrip('\n').split(',')
        t = float(tt)
        # evaluate pending snipes whose exec time <= t (book state now = state before this event)
        while pending and pending[0][0] <= t:
            ex, j, tau = pending.pop(0)
            up = j['move'] > 0
            pnew = j['settle']
            stale = side_book('A' if up else 'B')
            for E in (3, 10):
                g, v = fill_value(stale, up, pnew, E, 900)
                results[id(j)].append((tau, E, g, v))
        if op == 'Cancel':
            o = orders.pop(oid, None)
            if o: lvl[o[0]][o[1]] -= o[2]
        else:
            vol = int(vol); price = int(price)
            opp = 'A' if side == 'B' else 'B'; rem = vol
            # match (aggregate, ignoring per-order FIFO exactness for remaining tracking)
            while rem > 0:
                ps = [p for p, v in lvl[opp].items() if v > 0]
                if not ps: break
                bp = min(ps) if side == 'B' else max(ps)
                if (side == 'B' and bp > price) or (side == 'A' and bp < price): break
                q = min(rem, lvl[opp][bp]); lvl[opp][bp] -= q; rem -= q
                # reduce individual orders FIFO
                need = q
                for k2, o2 in list(orders.items()):
                    if need == 0: break
                    if o2[0] == opp and o2[1] == bp and o2[2] > 0:
                        x = min(need, o2[2]); o2[2] -= x; need -= x
                        if o2[2] == 0: orders.pop(k2)
            if rem > 0 and life == 'G':
                orders[oid] = [side, price, rem]; lvl[side][price] += rem
        # schedule snipes for events inside windows
        for (w0, w1, j) in windows:
            if w0 <= t <= w1:
                j.setdefault('settle', settle(j['t0']))
                pending.append((t + 0.005, j, t))
        if t > windows[-1][1] + 1: break
for j in jumps:
    r = results[id(j)]
    best3 = max(r, key=lambda x: x[3] if x[1] == 3 else -1)
    # first tau where fill value E=3 > 0 and last tau
    pos = [x for x in r if x[1] == 3 and x[2] > 0 and x[0] > j['t0'] - 0.3]
    span = (pos[0][0], pos[-1][0]) if pos else None
    print(f"t0 {j['t0']:9.3f} move {j['move']:+6.1f} settle {j['settle']:7.1f} | best E3: tau {best3[0]:.4f} lots {best3[2]} value {best3[3]:.0f} | positive taus {len(pos)} span {span}")

lines = {}
print('\n==== tail of snipe value curve (E=3) with events')
import itertools
for j in jumps:
    r = [x for x in results[id(j)] if x[1] == 3]
    pos = [k for k, x in enumerate(r) if x[2] > 0]
    if not pos: continue
    last = pos[-1]
    print(f"--- jump {j['t0']:.3f} move {j['move']:+.1f} settle {j['settle']}")
    for x in r[max(0, last - 7): last + 3]:
        i = np.searchsorted(T, x[0]) 
        print(f"   tau {x[0]:.6f} lots {x[2]:4d} value {x[3]:7.0f}  | L1 after evt {B[i]}({d['bv'][i]}) / {A[i]}({d['av'][i]})")
