"""Compare lane X runs to the C006 parent: python sprint/laneX/cmp.py <run-dir> ... (prints PnL, deltas, halves, penalty, top 10 s buckets of the 1 s pnl difference)."""
import json
import sys
import numpy as np

PARENT = 'sprint/runs/laneH-c006-before'


def load(d):
    p = np.loadtxt(f'{d}/pnl.csv', delimiter=',', skiprows=1)[:, 1]
    r = json.load(open(f'{d}/result.json'))
    return p, r


pp, pr = load(PARENT)
for d in sys.argv[1:]:
    p, r = load(d)
    n = min(len(p), len(pp))
    diff = p[:n] - pp[:n]
    h1 = diff[1800]
    h2 = diff[n - 1] - diff[1800]
    inc = np.diff(diff)
    b = np.add.reduceat(inc, np.arange(0, len(inc), 10))
    order = np.argsort(-np.abs(b))[:3]
    top = ', '.join(f'{i * 10}s:{b[i]:+.0f}' for i in order)
    tot = r['pnl'] - pr['pnl']
    share = b[order[0]] / tot if tot else 0
    print(f"{d.split('/')[-1]:<22} pnl {r['pnl']:>10.2f} d {tot:>+9.2f} H1 {h1:>+8.0f} H2 {h2:>+8.0f} pen {r['breach_penalty']:>7.2f} | top10s {top} (top/total {share:+.2f})")
