"""Print totals and per-fold PnL from wf_sweep out.jsonl. usage: show.py <out.jsonl> [sort_by_total]"""
import json
import sys

rows = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
key = (lambda r: -(r['total_pnl'] or -1e18)) if len(sys.argv) > 2 else (lambda r: r['name'])
for r in sorted(rows, key=key):
    if r.get('total_pnl') is None:
        print(f"{r['name']:40s} ERROR {[f.get('error') for f in r['folds'] if 'error' in f][:1]}")
        continue
    folds = [round(f['pnl'], 1) for f in r['folds']]
    pen = round(r['total_penalty'], 1)
    vol = sum(f['traded_volume'] for f in r['folds'])
    fills = sum(f['fills'] for f in r['folds'])
    print(f"{r['name']:40s} tot {r['total_pnl']:10.2f}  pos {r['positive_folds']}/5  pen {pen:7.1f}  "
          f"folds {folds}  vol {vol} fills {fills}")
