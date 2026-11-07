"""Offline causal analysis for the vol-momentum taker (research tool, not a strategy).

Replays the Round 2 book from the raw CSV, samples per-second best market
touch and signed aggressive flow, then measures forward markouts of
hypothetical IOC touch entries conditioned on causal trailing-vol and momentum
buckets. Approximate (no per-order fill tracking on cancels); train segment only.

usage: uv run python tools/offline_analysis.py <round2.csv> [end_s=3600]
"""
import sys
import math

CSV = sys.argv[1]
END_S = int(sys.argv[2]) if len(sys.argv) > 2 else 3600

bids = {}        # price -> resting market size (LIMIT)
asks = {}
rest = {}        # order_id -> (side, price, inserted_vol)

secs = []
b1s = []
a1s = []
flow = []        # signed matched aggressive market lots in that second
sec_now = -1
sec_flow = 0
bb = ba = 0

with open(CSV) as f:
    f.readline()
    for line in f:
        parts = line.rstrip('\n').split(',')
        t = round(float(parts[0]) * 1_000_000)  # Time is in seconds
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
        else:  # Cancel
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
print(f'sampled seconds: {n}, range {secs[0]}..{secs[-1]}')
mid = [(a1s[i] + b1s[i]) / 2 for i in range(n)]

VOL_W = 30
rows = []  # (i, vol, m2, m5, m10, f2, f5, f10)
for i in range(VOL_W + 1, n):
    d1s = [mid[j] - mid[j - 1] for j in range(i - VOL_W, i + 1)]
    vol = math.sqrt(sum(d * d for d in d1s) / len(d1s))
    rows.append((i, vol,
                 mid[i] - mid[i - 2], mid[i] - mid[i - 5], mid[i] - mid[i - 10],
                 flow[i - 1] + flow[i], sum(flow[i - 4:i + 1]), sum(flow[i - 9:i + 1])))

H = (1, 5, 10, 30, 60)


def markout(i, sign, h):
    j = i + h
    if j >= n:
        return None
    entry = a1s[i] if sign > 0 else b1s[i]
    return (mid[j] - entry) * sign


print('\nIOC touch entry markout (ticks/lot) by causal bucket, train [0,%d s)' % END_S)
print('condition                          n_buy  mk(1,5,10,30,60 s)               | n_sell mk(1,5,10,30,60 s)')
for blabel, cond in [
        ('all seconds', lambda s, vol, m2, m5, m10, f2, f5, f10: True),
        ('vol>=1.5', lambda s, vol, *a: vol >= 1.5),
        ('vol>=2.5', lambda s, vol, *a: vol >= 2.5),
        ('vol>=3.5', lambda s, vol, *a: vol >= 3.5),
        ('vol>=5.0', lambda s, vol, *a: vol >= 5.0),
] + [
        (f'vol>=2.5 |m5|>={k} sgn', (lambda s, vol, m2, m5, m10, f2, f5, f10, k=k:
                                     vol >= 2.5 and s * m5 >= k)) for k in (2, 4, 6)
] + [
        (f'vol>=2.5 m5>={k} f5>=50', (lambda s, vol, m2, m5, m10, f2, f5, f10, k=k:
                                      vol >= 2.5 and s * m5 >= k and s * f5 >= 50)) for k in (2, 4, 6)
] + [
        (f'vol>=2.5 m10>={k} f10>=50', (lambda s, vol, m2, m5, m10, f2, f5, f10, k=k:
                                        vol >= 2.5 and s * m10 >= k and s * f10 >= 50)) for k in (3, 5, 8)
] + [
        ('vol>=2.5 m2>=1 f2>=50', lambda s, vol, m2, m5, m10, f2, f5, f10:
         vol >= 2.5 and s * m2 >= 1 and s * f2 >= 50),
        ('vol>=3.5 m5>=4 f5>=100', lambda s, vol, m2, m5, m10, f2, f5, f10:
         vol >= 3.5 and s * m5 >= 4 and s * f5 >= 100),
]:
    line = f'{blabel:<32}'
    for sign in (1, -1):
        accs = [[] for _ in H]
        for row in rows:
            i = row[0]
            if not cond(sign, *row[1:]):
                continue
            vals = [markout(i, sign, h) for h in H]
            if vals[-1] is None:
                continue
            for k, v in enumerate(vals):
                accs[k].append(v)
        cnt = len(accs[0])
        means = [sum(a) / len(a) if a else float('nan') for a in accs]
        line += f' {cnt:>6} [' + ' '.join(f'{m:+.2f}' for m in means) + ']'
    print(line)
