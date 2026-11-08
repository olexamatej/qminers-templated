"""Attribute an instrumented replay's mid-marked equity changes to segment part (fine/pad/core) x gate state.

usage: attrib.py <diag.npz> <segments.json>
Equity = cash + inv * mid at 100 ms samples; per interval: carry = inv_start * dmid, edge = sum over fills of
sign*qty*(mid_at_sample_end - price) minus their carry share (i.e. fill edge marked at the next sample).
"""
import json
import sys

import numpy as np

d = np.load(sys.argv[1])
seg = json.load(open(sys.argv[2]))
F = d['fills']
S = d['samples']
t = S[:, 0]
mid = (S[:, 1] + S[:, 2]) / 2
inv = S[:, 3]
gated = S[:, 4]
# label each sample: 0 fine, 1 pad, 2 core
lab = np.zeros(len(t), dtype=int)
for s in seg['segments']:
    if s['kind'] != 'volatile':
        continue
    m = (t >= s['start_us']) & (t < s['end_us'])
    lab[m] = np.maximum(lab[m], 1)
    for c0, c1 in s['core']:
        lab[(t >= c0) & (t < c1)] = 2
# fills into intervals: fill at time tf belongs to interval k where t[k] <= tf < t[k+1]
k = np.searchsorted(t, F[:, 0], 'right') - 1
k = np.clip(k, 0, len(t) - 2)
sign, price, qty, kind = F[:, 1], F[:, 2], F[:, 3], F[:, 4]
# edge marked at end of interval: sign*qty*(mid[k+1]-price)
edge_f = sign * qty * (mid[k + 1] - price)
take = (kind == 8) | (kind == 9)
carry = np.zeros(len(t))
carry[:-1] = inv[:-1] * np.diff(mid)
# inv at sample k already includes fills before t[k]; fills inside interval affect inv from fill time; edge_f marks
# them to the interval end so carry + edge = exact equity change up to intra-interval ordering.
names = ['fine', 'pad', 'core']
print(f"{'part':5s} {'gate':4s} {'seconds':>8s} {'carry':>10s} {'pass_edge':>10s} {'take_edge':>10s} {'total':>10s}  pass_lots take_lots")
tot = 0
for L in range(3):
    for g in (0, 1):
        m = (lab[:-1] == L) & (gated[:-1] == g)
        sec = m.sum() / 10
        if sec == 0:
            continue
        c = carry[:-1][m].sum()
        fm = (lab[k] == L) & (gated[k] == g)
        pe = edge_f[fm & ~take].sum()
        te = edge_f[fm & take].sum()
        tot += c + pe + te
        print(f"{names[L]:5s} {g:4d} {sec:8.0f} {c:10.0f} {pe:10.0f} {te:10.0f} {c + pe + te:10.0f}  "
              f"{qty[fm & ~take].sum():9.0f} {qty[fm & take].sum():9.0f}")
print('sum attributed', round(tot), ' final pnl (sim)', d['pnl'][-1, 1])
