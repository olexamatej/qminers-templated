#!/usr/bin/env python3
"""Offline post-jump edge analysis for the a4 mid-jump over-band scenario.

Replays the L3 feed in data/round3.csv to a per-callback BBO/mid series (same granularity as
simulator callbacks: one CSV row = one callback), then measures what a mid jump of >= N ticks in
ONE callback is worth at horizons 2..1000 ms, both following (JS_DIR=1) and fading (JS_DIR=-1).

Costs modelled as the strategy pays them:
  * reaction latency LAT_US (5 ms send + queue) before the IOC can even be placed,
  * entry at the touch of the entry callback (IOC at touch, + JS_SLIP through it),
  * exit IOC at the opposite touch minus UNWIND_SLIP after the hold,
  * flat over-band penalty 10 per ms for the time |inv| > 100 (= hold + one unwind latency).

usage: uv run python a4/edge_analysis.py [start_s end_s]
Writes a4/edge_analysis.txt (and prints it).
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
ROOT = HERE.parent.parent.parent
TICK = 1.0
LAT_US = 5_000          # one send/cancel latency before the IOC is live
UNWIND_LAT_US = 5_000   # one send latency for the unwind IOC
UNWIND_SLIP = 1.0
LOTS = 100
PENALTY_PER_MS = 10.0

a = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
b = float(sys.argv[2]) if len(sys.argv) > 2 else 3600.0

df = pd.read_csv(ROOT / 'data/round3.csv', usecols=['Time', 'Operation', 'OrderId', 'Side', 'Volume', 'Price'])
df = df[(df.Time >= a) & (df.Time < b)]
t_us = (df.Time.to_numpy() * 1e6).astype(np.int64)
op = df.Operation.to_numpy()
oid = df.OrderId.fillna(0).to_numpy()
side = df.Side.fillna('').to_numpy()
vol = df.Volume.fillna(0).to_numpy().astype(np.int64)
px = df.Price.fillna(0).to_numpy().astype(np.int64)

n = len(t_us)
ins = op == 'Insert'
ids = oid[ins]
sds = side[ins]
prs = px[ins]
vols = vol[ins]
oids_c = oid[~ins]
# Single pass. Levels counted by qty of resting orders (enough for BBO).
levels = {}
rest = {}
out_bid = np.zeros(n, dtype=np.int64)
out_ask = np.zeros(n, dtype=np.int64)
# lazy heaps: bids as -price, asks as +price; a stale top is dropped when its level qty is 0
import heapq
h_b: list[int] = []
h_a: list[int] = []
best_b = best_a = 0
idx_ins = np.flatnonzero(ins)
idx_can = np.flatnonzero(~ins)
li = 0
ci = 0
for i in range(n):
    if li < len(idx_ins) and idx_ins[li] == i:
        s, p, v, o = sds[li], prs[li], vols[li], ids[li]
        rest[o] = (s, p)
        key = (s, p)
        levels[key] = levels.get(key, 0) + v
        if s == 'B':
            if p > best_b:
                best_b = p
            heapq.heappush(h_b, -p)
        else:
            if best_a == 0 or p < best_a:
                best_a = p
            heapq.heappush(h_a, p)
        li += 1
    elif ci < len(idx_can) and idx_can[ci] == i:
        o = oids_c[ci]
        sp = rest.pop(o, None)
        if sp is not None:
            s, p = sp
            key = (s, p)
            levels[key] -= 1
            if levels[key] <= 0:
                del levels[key]
                if s == 'B' and p == best_b:
                    while h_b and levels.get(('B', -h_b[0]), 0) <= 0:
                        heapq.heappop(h_b)
                    best_b = -h_b[0] if h_b else 0
                elif s == 'A' and p == best_a:
                    while h_a and levels.get(('A', h_a[0]), 0) <= 0:
                        heapq.heappop(h_a)
                    best_a = h_a[0] if h_a else 0
        ci += 1
    out_bid[i] = best_b
    out_ask[i] = best_a

live = (out_bid > 0) & (out_ask > 0) & (out_ask >= out_bid)
mid = (out_bid + out_ask) / 2.0
d = np.zeros(n)
d[1:] = mid[1:] - mid[:-1]
d[~live] = 0.0

lines = []
P = lines.append
P(f'post-jump edge, train [{a},{b}) s, {n} callbacks, {live.sum()} with a valid BBO')
P(f'costs: {LAT_US/1000:.0f} ms reaction, entry at touch, exit at touch - {UNWIND_SLIP:.0f}, '
  f'{LOTS} lots, penalty {PENALTY_PER_MS:.0f}/ms while over band')
H = [2_000, 5_000, 10_000, 20_000, 50_000, 100_000, 200_000, 500_000, 1_000_000]
for J in (2, 3, 5, 8, 12):
    ev = np.flatnonzero((np.abs(d[1:]) >= J * TICK) & live[1:] & live[:-1]) + 1
    if len(ev) == 0:
        continue
    ev = ev[(ev > 0) & (ev < n - 2)]
    P(f'\n== jump >= {J} ticks in one callback: {len(ev)} events '
      f'({len(ev)/((b-a)/60):.1f}/min), follow-share {np.mean(np.sign(d[ev+1])):+.2f}')
    hdr = ['hold_ms', 'net_follow', 'net_fade', 'breakeven_ms_follow', 'breakeven_ms_fade']
    P(f"{'hold':>7} {'n':>5} {'mid_fol':>8} {'mid_fade':>9} {'exe_fol':>8} {'exe_fade':>9} "
      f"{'pen/ep':>7} {'net_fol':>9} {'net_fade':>9}")
    raws = []
    for h in H:
        # entry callback: first live row at/after trigger + reaction latency
        ent = np.searchsorted(t_us, t_us[ev] + LAT_US)
        ok = (ent < n - 1) & live[ent]
        e = ent[ok]
        dirn = np.sign(d[ev][ok])
        if len(e) < 5:
            continue
        ex = np.searchsorted(t_us, t_us[e] + h)
        ex = np.clip(ex, 0, n - 1)
        ok2 = live[ex] & (ex > e)
        e2, ex2, dirn2 = e[ok2], ex[ok2], dirn[ok2]
        if len(e2) < 5:
            continue
        # executable per-lot pnl for a follow trade (dirn2 == +1 -> buy at ask, exit at bid-slip)
        entry = np.where(dirn2 > 0, out_ask[e2], out_bid[e2]).astype(float)
        exit_ = np.where(dirn2 > 0, out_bid[ex2] - UNWIND_SLIP, out_ask[ex2] + UNWIND_SLIP).astype(float)
        exe_f = dirn2 * (exit_ - entry)
        exe_r = -exe_f
        mid_f = dirn2 * (mid[ex2] - mid[e2])          # mid edge from entry to exit
        raw_f = dirn2 * (mid[ex2] - mid[ev[ok2]])     # mid edge from the jump callback to exit
        ms_over = (h + LAT_US + UNWIND_LAT_US) / 1000.0
        pen = PENALTY_PER_MS * ms_over
        net_f = LOTS * exe_f.mean() - pen
        net_r = LOTS * exe_r.mean() - pen
        P(f'{h/1000:>7.0f} {len(e2):>5} {mid_f.mean():>8.2f} {-mid_f.mean():>9.2f} '
          f'{exe_f.mean():>8.2f} {exe_r.mean():>9.2f} {pen:>7.0f} {net_f:>9.0f} {net_r:>9.0f}')
        raws.append(raw_f.mean())
    if raws:
        P('   raw mid edge from the jump callback (follow): ' +
          ' '.join(f'{h/1000:.0f}ms={v:+.2f}' for h, v in zip(H, raws)))

txt = '\n'.join(lines)
(HERE / 'edge_analysis.txt').write_text(txt + '\n')
print(txt)
