"""Offline single-position trade simulator for exit-rule design (research tool).

Reuses the same per-second book replay as offline_analysis.py, then simulates
one position with entry rule (vol gate + momentum + flow) and exit rules
(take-profit TP ticks above entry touch, trailing stop TRAIL from best mark,
timeout HOLD s, signal reversal) at 1 s granularity. Realized exit at the
opposite touch. Re-enters on the next signal second after a flat exit.

usage: uv run python tools/exit_sim.py <round2.csv> [end_s=3600]
"""
import sys
import math

CSV = sys.argv[1]
END_S = int(sys.argv[2]) if len(sys.argv) > 2 else 3600

# ---- replay (same as offline_analysis.py) ----
bids = {}
asks = {}
rest = {}
secs = []
b1s = []
a1s = []
flow = []
sec_now = -1
sec_flow = 0
bb = ba = 0

with open(CSV) as f:
    f.readline()
    for line in f:
        parts = line.rstrip('\n').split(',')
        t = round(float(parts[0]) * 1_000_000)
        sec = t // 1_000_000
        if sec != sec_now:
            if sec_now >= 0 and bb and ba:
                secs.append(sec_now)
                b1s.append(bb)
                a1s.append(ba)
                flow.append(sec_flow)
            sec_flow = 0
            sec_now = sec
        if sec >= END_S:
            break
        op = parts[1]
        oid = parts[2]
        if op == 'Insert':
            side = parts[3]
            vol = int(parts[4])
            price = int(parts[5])
            life = parts[6]
            if life == 'G':
                book = bids if side == 'B' else asks
                book[price] = book.get(price, 0) + vol
                rest[oid] = (side, price, vol)
                if side == 'B' and (bb == 0 or price > bb):
                    bb = price
                elif side == 'A' and (ba == 0 or price < ba):
                    ba = price
            elif side == 'B' and ba and price >= ba:
                take = vol
                while take > 0 and asks:
                    p = min(asks)
                    if p > price:
                        break
                    q = asks[p]
                    if q <= take:
                        take -= q
                        del asks[p]
                    else:
                        asks[p] = q - take
                        take = 0
                sec_flow += vol - take
                ba = min(asks) if asks else 0
            elif side == 'A' and bb and price <= bb:
                take = vol
                while take > 0 and bids:
                    p = max(bids)
                    if p < price:
                        break
                    q = bids[p]
                    if q <= take:
                        take -= q
                        del bids[p]
                    else:
                        bids[p] = q - take
                        take = 0
                sec_flow -= vol - take
                bb = max(bids) if bids else 0
        else:
            r = rest.pop(oid, None)
            if r is None:
                continue
            side, price, vol = r
            book = bids if side == 'B' else asks
            q = book.get(price, 0)
            q = (q - vol) if q > vol else 0
            if q > 0:
                book[price] = q
            else:
                book.pop(price, None)
            if (side == 'B' and price == bb) or (side == 'A' and price == ba):
                bb = max(bids) if bids else 0
                ba = min(asks) if asks else 0

n = len(secs)
mid = [(a1s[i] + b1s[i]) / 2 for i in range(n)]

# causal features per second
VOL_W = 30
vol = [0.0] * n
mom = {}
flw = {}
for w in (2, 5, 10):
    mom[w] = [0.0] * n
    flw[w] = [0.0] * n
cf = [0] * (n + 1)
for i in range(n):
    cf[i + 1] = cf[i] + flow[i]
for i in range(VOL_W + 1, n):
    s = 0.0
    for j in range(i - VOL_W, i + 1):
        d = mid[j] - mid[j - 1]
        s += d * d
    vol[i] = math.sqrt(s / (VOL_W + 1))
    for w in (2, 5, 10):
        mom[w][i] = mid[i] - mid[i - w]
        flw[w][i] = cf[i + 1] - cf[i + 1 - w]


def simulate(vol_on, mw, eth, fmin, tp, trail, hold, dirs, q):
    """One position; returns (total ticks*q over train, n_trades, per-trade list)."""
    i = VOL_W + 11
    tot = 0.0
    trades = []
    while i < n - 2:
        sig = 0
        if vol[i] >= vol_on:
            if mom[mw][i] >= eth and flw[mw][i] >= max(fmin, 1) and 1 in dirs:
                sig = 1
            elif mom[mw][i] <= -eth and flw[mw][i] <= -max(fmin, 1) and -1 in dirs:
                sig = -1
        if not sig:
            i += 1
            continue
        s = sig
        entry = a1s[i] if s > 0 else b1s[i]
        peak = entry if s > 0 else entry  # long: max bid; short: min ask
        j = i + 1
        exit_i = None
        exit_px = None
        while j < n and j - i <= hold:
            mark = b1s[j] if s > 0 else a1s[j]
            if s > 0:
                if mark > peak:
                    peak = mark
            elif mark < peak:
                peak = mark
            rev = (vol[j] >= vol_on and s * mom[mw][j] <= -eth and s * flw[mw][j] <= -max(fmin, 1))
            hit_tp = (mark - entry) * s >= tp if tp else False
            hit_tr = ((peak - mark) >= trail) if trail else False
            if hit_tp or hit_tr or rev or j - i >= hold:
                exit_i = j
                exit_px = mark
                break
            j += 1
        if exit_i is None:
            break
        tot += (exit_px - entry) * s * q
        trades.append((secs[i], s, (exit_px - entry) * s))
        i = exit_i + 1
    return tot, len(trades), trades


print(f'per-second trade sim, {n} s, train [0,{END_S} s)')
print('cfg                                          total(60 lots)  trades  mean/trade')
results = []
for vol_on in (2.0, 2.5, 3.0):
    for mw, eth in ((5, 3), (5, 4), (5, 6), (10, 4), (10, 6)):
        for tp in (0, 4, 8, 15):
            for trail in (0, 3, 5, 8):
                for hold in (10, 30, 60):
                    for dirs in ((1, -1), (1,)):
                        tag = f'v{vol_on} m{mw}>={eth} tp{tp} tr{trail} h{hold} {"both" if len(dirs)>1 else "long"}'
                        tot, nt, tr = simulate(vol_on, mw, eth, 50, tp, trail, hold, dirs, 60)
                        results.append((tot, tag, nt))
results.sort(reverse=True)
for tot, tag, nt in results[:40]:
    print(f'{tag:<42} {tot:>13.0f} {nt:>7}  {tot/nt if nt else 0:+.1f}')
print('--- top 10 with both directions ---')
for tot, tag, nt in [r for r in results if r[1].endswith('both')][:10]:
    print(f'{tag:<42} {tot:>13.0f} {nt:>7}  {tot/nt if nt else 0:+.1f}')
