"""Print wf_sweep totals from an out.jsonl: name, total pnl, per-fold pnl, penalty, take volume."""
import json
import sys

for line in sys.stdin:
    r = json.loads(line)
    folds = r.get('folds', [])
    if not folds:
        print(f"{r.get('name')}: ERROR {r.get('error')}")
        continue
    total = sum(f['pnl'] for f in folds)
    pen = sum(f.get('breach_penalty', 0.0) for f in folds)
    vol = sum(f.get('traded_volume', 0) for f in folds)
    pnl_s = ' '.join(f"{f['pnl']:.0f}" for f in folds)
    dd = max((f.get('drawdown_sampled', 0) for f in folds), default=0)
    print(f"{r.get('name'):>34}  total {total:>9.1f}  pen {pen:>5.0f}  dd {dd:>7.0f}  vol {vol:>8}  folds [{pnl_s}]")
