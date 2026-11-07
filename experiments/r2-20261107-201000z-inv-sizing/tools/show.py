"""Print totals/folds from a wf_sweep out.jsonl. usage: show.py out.jsonl [sort-by-total]"""
import json, sys
rows = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
if len(sys.argv) > 2:
    rows.sort(key=lambda r: r['total_pnl'] if r['total_pnl'] is not None else -1e18, reverse=True)
for r in rows:
    if r['total_pnl'] is None:
        print(f"{r['name']:40s} ERROR {[f.get('error') for f in r['folds'] if 'error' in f][:1]}")
        continue
    folds = [f['pnl'] for f in r['folds']]
    pen = r['total_penalty']
    fills = sum(f['fills'] for f in r['folds'])
    inv = [f['inventory'] for f in r['folds']]
    print(f"{r['name']:40s} tot {r['total_pnl']:10.2f} pos {r['positive_folds']}/5 pen {pen:7.1f} fills {fills:5d} " +
          " ".join(f"{p:9.1f}" for p in folds) + f"  inv{inv}")
