"""Print wf_sweep totals from out.jsonl, sorted by total PnL. usage: summ.py <out.jsonl> [min_total]"""
import json
import sys

rows = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
min_t = float(sys.argv[2]) if len(sys.argv) > 2 else -1e18
rows.sort(key=lambda r: r['total_pnl'] if r['total_pnl'] is not None else -1e18, reverse=True)
for r in rows:
    if r['total_pnl'] is None or r['total_pnl'] < min_t:
        continue
    folds = [round(f.get('pnl', float('nan')), 1) for f in r['folds']]
    fills = sum(f.get('fills', 0) for f in r['folds'])
    print(f"{r['total_pnl']:10.2f} folds={folds} pen={r['total_penalty']:7.1f} pos={r['positive_folds']} fills={fills} {r['name']}")
