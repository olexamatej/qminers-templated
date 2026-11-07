"""Pre-declared robust selection for the joint IFJ grid (rule fixed before results, 2026-11-07 22:37 UTC).

usage: joint_select.py <joint_full.jsonl> <joint_runner.jsonl>
early = full-tape continuous PnL over [0, 3000) s (sum of first five 600 s blocks), late = remainder, wf = runner
expanding WF. Eligible: beats j_parity on all three. Pick max of min(gain_early, gain_late, gain_wf).
"""
import json
import sys

full = {}
for line in open(sys.argv[1]):
    r = json.loads(line)
    if 'blocks' in r:
        full[r['name']] = (sum(r['blocks'][:5]), r['pnl'] - sum(r['blocks'][:5]), r['pnl'], r.get('breach_penalty'))
wf = {}
for line in open(sys.argv[2]):
    r = json.loads(line)
    if r.get('total_pnl') is not None:
        wf[r['name']] = (r['total_pnl'], r['positive_folds'], r['total_penalty'])
base = 'j_parity'
if base not in full or base not in wf:
    sys.exit(f'parity missing: full={base in full} wf={base in wf}')
be, bl, bf, _ = full[base]
bw = wf[base][0]
rows = []
for n in sorted(set(full) & set(wf)):
    e, l, f, pen = full[n]
    w = wf[n][0]
    g = (e - be, l - bl, w - bw)
    rows.append((min(g), n, g, f, w, pen, wf[n][1]))
rows.sort(reverse=True)
print(f'parity: early {be:.0f} late {bl:.0f} full {bf:.0f} wf {bw:.0f}   ({len(full)} full, {len(wf)} wf done)')
for m, n, g, f, w, pen, pos in rows[:15]:
    ok = 'ELIGIBLE' if m > 0 else ''
    print(f'{n:28s} min {m:+7.0f}  dE {g[0]:+7.0f} dL {g[1]:+7.0f} dWF {g[2]:+6.0f}  full {f:9.0f} wf {w:7.0f} pos {pos} pen {pen} {ok}')
el = [r for r in rows if r[0] > 0]
print('SELECTED:', el[0][1] if el else 'none (parity kept)')
