"""Print wf_sweep jsonl rows sorted by total: name, total, folds, penalty, fills, dd."""
import json, sys
rows = []
for p in sys.argv[1:]:
    for line in open(p):
        if line.strip():
            r = json.loads(line)
            rows.append(r)
rows.sort(key=lambda r: (r['total_pnl'] is None, -(r['total_pnl'] or 0)))
for r in rows:
    if r.get('total_pnl') is None:
        errs = [f.get('error', '')[:80] for f in r.get('folds', []) if 'error' in f]
        print(f"{r['name']:>40}  ERROR  {errs[:1]}")
        continue
    folds = [round(f['pnl'], 1) for f in r['folds']]
    fills = sum(f['fills'] for f in r['folds'])
    vol = sum(f['traded_volume'] for f in r['folds'])
    dd = max(f['drawdown_sampled'] for f in r['folds'])
    print(f"{r['name']:>40} tot {r['total_pnl']:>10.1f}  pos {r['positive_folds']}/5  pen {r['total_penalty']:>6.0f}  "
          f"folds {folds}  fills {fills:>5} vol {vol:>7} dd {dd:>8.0f}  {json.dumps(r['params'])}")
