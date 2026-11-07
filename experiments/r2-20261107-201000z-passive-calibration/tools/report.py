"""Print walk-forward totals and per-fold PnL from wf_sweep jsonl output.

usage: report.py <out.jsonl> [more.jsonl ...]
Sorted by total (descending). Baseline reference: 32702.87 / folds 10965 -6103 3049 10992 13800 / penalty 0.
"""
import json
import sys

BASE = 32702.87

rows = []
for path in sys.argv[1:]:
    for line in open(path):
        line = line.strip()
        if not line:
            continue
        r = json.loads(line)
        rows.append(r)

rows.sort(key=lambda r: (r['total_pnl'] is None, -(r['total_pnl'] or 0)))
print(f"{'name':<34}{'total':>10}{'d':>9}  {'folds':>34}  {'pen':>6} {'fills':>7} {'vol':>8} {'|inv|':>6} {'dd':>8}  params")
for r in rows:
    if r['total_pnl'] is None:
        print(f"{r['name']:<34}  ERROR {[f.get('error') for f in r['folds']][:1]}")
        continue
    folds = r['folds']
    fstr = ' '.join(f"{f['pnl']:>8.0f}" for f in folds)
    inv = sum(abs(f['inventory']) for f in folds) / len(folds)
    fills = sum(f['fills'] for f in folds)
    vol = sum(f['traded_volume'] for f in folds)
    dd = max(f['drawdown_sampled'] for f in folds)
    pen = r['total_penalty']
    d = r['total_pnl'] - BASE
    params = {k: v for k, v in r['params'].items() if k not in ('CAL2_MODE',)}
    print(f"{r['name']:<34}{r['total_pnl']:>10.2f}{d:>+9.0f}  {fstr}  {pen:>6.0f} {fills:>7} {vol:>8} {inv:>6.0f} {dd:>8.0f}  {params}")
