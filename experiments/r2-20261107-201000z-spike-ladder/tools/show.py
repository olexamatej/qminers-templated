"""Print wf_sweep jsonl rows sorted by total: name, total, per-fold pnl, penalty, fills."""
import json
import sys

rows = []
for path in sys.argv[1:]:
    for line in open(path):
        if line.strip():
            rows.append(json.loads(line))
rows.sort(key=lambda r: (r['total_pnl'] is None, -(r['total_pnl'] or 0)))
for r in rows:
    if r['total_pnl'] is None:
        print(f"{r['name']:<42} ERROR {[f.get('error','')[:60] for f in r['folds']]}")
        continue
    folds = ' '.join(f"{f['pnl']:>9.1f}" for f in r['folds'])
    pen = r['total_penalty']
    fills = sum(f['fills'] for f in r['folds'])
    vol = sum(f['traded_volume'] for f in r['folds'])
    print(f"{r['name']:<42} tot {r['total_pnl']:>10.2f} pos{r['positive_folds']} pen {pen:>7.1f} fills {fills:>5} vol {vol:>7} | {folds}")
