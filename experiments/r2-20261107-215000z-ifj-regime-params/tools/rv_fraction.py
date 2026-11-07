"""Offline calibration for r2-20261107-215000z-ifj-regime-params.

Reconstructs the Round 2 train mid from the raw CSV and replays IFJ's realized-vol math
(2 s gate window and the 30 s slow window) to report how often the slow-vol thresholds
fire. Sanity target: the elevated fraction should be well below 50 %.
"""

import gzip
import math
from collections import defaultdict

CSV = 'data/round2.csv.gz'
T_END_US = 3_600_000_000
VG_WIN = 2_000_000
RV_WIN = 30_000_000
VG_TH = 1.5
THS = (0.6, 0.8, 1.0, 1.2, 1.5, 2.0)

bids = defaultdict(int)
asks = defaultdict(int)
orders = {}  # order id -> (side, price, volume)
best_b = 0
best_a = 10**18
vmid = 0.0
vg_t, vg_v = [], []
vi = 0
vsum = 0.0
rv_t, rv_v = [], []
ri = 0
rsum = 0.0
n = 0
elev = [0] * len(THS)
gated_n = 0
until = -1
samples = []  # (time, rvol, gated)

with gzip.open(CSV, 'rt') as f:
    f.readline()
    for line in f:
        p = line.rstrip('\n').split(',')
        t = int(round(float(p[0]) * 1_000_000))
        if t > T_END_US:
            break
        op, oid, side, vol, price, life = p[1], p[2], p[3], p[4], p[5], p[6]
        if op == 'Insert':
            if life == 'F':
                continue          # IOC: residuals never rest
            v = int(vol)
            pr = int(price)
            orders[oid] = (side, pr, v)
            if side == 'B':
                bids[pr] += v
                if pr > best_b:
                    best_b = pr
            else:
                asks[pr] += v
                if pr < best_a:
                    best_a = pr
        else:
            rec = orders.pop(oid, None)
            if rec is None:
                continue
            side, pr, v = rec
            if side == 'B':
                bids[pr] = max(0, bids[pr] - v)
                if bids[pr] == 0:
                    del bids[pr]
                    if pr == best_b:
                        best_b = max(bids, default=0)
            else:
                asks[pr] = max(0, asks[pr] - v)
                if asks[pr] == 0:
                    del asks[pr]
                    if pr == best_a:
                        best_a = min(asks, default=10**18)
        if best_b <= 0 or best_a >= 10**18 or best_a <= best_b:
            continue
        mid = (best_a + best_b) * 0.5
        if vmid and mid != vmid:
            d2 = (mid - vmid) ** 2
            vg_t.append(t); vg_v.append(d2); vsum += d2
            rv_t.append(t); rv_v.append(d2); rsum += d2
        vmid = mid
        cut = t - VG_WIN
        while vi < len(vg_t) and vg_t[vi] <= cut:
            vsum -= vg_v[vi]; vi += 1
        vol2 = math.sqrt(vsum * 1_000_000 / VG_WIN) if vsum > 0 else 0.0
        gated = vol2 > VG_TH
        cut = t - RV_WIN
        while ri < len(rv_t) and rv_t[ri] <= cut:
            rsum -= rv_v[ri]; ri += 1
        rvol = math.sqrt(rsum * 1_000_000 / RV_WIN) if rsum > 0 else 0.0
        n += 1
        if gated:
            gated_n += 1
        for k, th in enumerate(THS):
            if rvol > th and not gated:
                elev[k] += 1
        samples.append((t, rvol))

print(f'events with valid mid: {n}  gated(2s>1.5): {gated_n / n:.3f}')
for k, th in enumerate(THS):
    print(f'RV_TH {th:>4}: elevated (slow>{th}, not gated) {elev[k] / n:6.1%}')
rs = sorted(r for _, r in samples)
print('slow rvol quantiles:', [round(rs[int(q * (len(rs) - 1))], 3) for q in (0.5, 0.8, 0.9, 0.95, 0.99)])
