"""Attribute the continuous-train PnL gain of Ah150 over C006 to individual alarm-driven takes.

python research/ah150_investigation_20261108/attribute.py   (reads sprint/runs/laneH-{Ah150,c006-before}/pnl.csv and train_*.json)
"""
import csv, json, bisect
X = 'research/ah150_investigation_20261108'
def path(p): return {int(float(r['elapsed_s'])): float(r['pnl']) for r in csv.DictReader(open(p))}
a, c = path('sprint/runs/laneH-Ah150/pnl.csv'), path('sprint/runs/laneH-c006-before/pnl.csv')
T = sorted(set(a) & set(c)); diff = [a[t] - c[t] for t in T]
print('total diff', round(diff[-1]), 'H1', round(a[1800]-c[1800]), 'H2', round(diff[-1]-(a[1800]-c[1800])))
steps = sorted(((diff[i] - diff[i-1], T[i]) for i in range(1, len(T))), key=lambda x: -abs(x[0]))
print('largest 1 s steps of the gap:', [(t, round(d)) for d, t in steps[:12]])
takes = json.load(open(f'{X}/train_ah150.json'))['takes']
ts = sorted(int(t[0] / 1e6) for t in takes)
# gap change in the 10 s after each take cluster
out, seen = [], set()
for t0 in ts:
    if t0 in seen: continue
    cl = [t for t in ts if t0 <= t < t0 + 10]; seen.update(cl)
    i0, i1 = bisect.bisect_left(T, t0), min(bisect.bisect_left(T, t0 + 10), len(T) - 1)
    out.append((round(diff[i1] - diff[max(i0 - 1, 0)]), t0, len(cl)))
out.sort()
print('clusters', len(out), 'sum', sum(o[0] for o in out))
print('worst 5', out[:5]); print('best 8', out[-8:])
noj = sum(o[0] for o in out if not 2610 <= o[1] <= 2625)
print('sum excluding the 2617 s jump window', noj)
