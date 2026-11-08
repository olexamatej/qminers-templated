"""Paired block analysis of 1 s PnL curves vs a reference candidate. Usage: analyze.py REF NAME... (files /tmp/qm-paired/<NAME>_<win>.json)"""
import json, math, sys
from pathlib import Path
D = Path('/tmp/qm-paired')
def curve(name, win):
    p = D / f'{name}_{win}.json'
    if not p.exists(): return None, None
    d = json.loads(p.read_text())
    return {t // 1_000_000: v for t, v in d['curve']}, d['result']
def blocks(c, block):
    ks = sorted(c); start, end = ks[0], ks[-1]
    out, prev = [], c[start]
    for t in range(start + block, end + 1, block):
        out.append(c[t] - prev); prev = c[t]
    out.append(c[end] - prev)  # tail incl. final valuation
    return out
def stats(d):
    n = len(d); m = sum(d) / n; s = math.sqrt(sum((x - m) ** 2 for x in d) / (n - 1)) if n > 1 else float('nan')
    return sum(d), m / (s / math.sqrt(n)) if s else float('nan')
ref, names = sys.argv[1], sys.argv[2:]
print(f'{"cand":10s} {"train":>9s} {"val":>9s} | {"Δtrain":>8s} {"t60":>5s} {"H1Δ":>7s} {"H2Δ":>7s} | {"Δval":>8s} {"t60":>5s} | {"Δ80min":>8s} {"t60":>5s} {"win%5m":>6s}')
rc = {w: curve(ref, w) for w in ('train', 'val')}
for n in [ref] + names:
    row, allb, all5 = [], [], []
    tot = {}
    for w in ('train', 'val'):
        c, r = curve(n, w); cr, rr = rc[w]
        if c is None or cr is None: row.append(None); continue
        tot[w] = r['pnl']
        b = [x - y for x, y in zip(blocks(c, 60), blocks(cr, 60))]
        b5 = [x - y for x, y in zip(blocks(c, 300), blocks(cr, 300))]
        allb += b; all5 += b5
        s, t = stats(b)
        h = None
        if w == 'train':
            h = (c[1800] - c[0]) - (cr[1800] - cr[0]), (r['pnl'] - c[1800]) - (rr['pnl'] - cr[1800])
        row.append((s, t, h))
    def f(x): return f'{x:9.0f}' if x is not None else '        -'
    tr, va = row
    line = f'{n:10s} {f(tot.get("train"))} {f(tot.get("val"))} | '
    line += (f'{tr[0]:8.0f} {tr[1]:5.2f} {tr[2][0]:7.0f} {tr[2][1]:7.0f} | ' if tr and n != ref else ' ' * 31 + '| ')
    line += (f'{va[0]:8.0f} {va[1]:5.2f} | ' if va and n != ref else ' ' * 15 + '| ')
    if allb and n != ref:
        s, t = stats(allb); w5 = sum(1 for x in all5 if x > 0) / len(all5) * 100
        line += f'{s:8.0f} {t:5.2f} {w5:5.0f}%'
    print(line)
