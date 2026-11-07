"""Print walk-forward totals and per-fold PnL from a wf_sweep out.jsonl. usage: report.py <out.jsonl> [sortby]"""
import json
import sys

rows = [json.loads(line) for line in open(sys.argv[1]) if line.strip()]
key = sys.argv[2] if len(sys.argv) > 2 else 'total_pnl'
rows.sort(key=lambda r: (r.get(key) is None, -(r.get(key) or 0)) if key == 'total_pnl' else r.get(key))
print(f"{'name':<34}{'total':>11}{'pen':>7}  folds")
for r in rows:
    if r.get('total_pnl') is None:
        print(f"{r['name']:<34}{'ERR':>11}")
        continue
    folds = ' '.join(f"{round(f['pnl']):>7}" for f in r['folds'])
    print(f"{r['name']:<34}{r['total_pnl']:>11.2f}{r['total_penalty']:>7.0f}  {folds}")
