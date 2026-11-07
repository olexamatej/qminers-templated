"""Print wf_sweep out.jsonl rows sorted by total PnL: total, per-fold, penalty, fills. usage: show.py <out.jsonl> [top]"""
import json
import sys
from pathlib import Path

rows = [json.loads(l) for l in Path(sys.argv[1]).read_text().splitlines() if l.strip()]
top = int(sys.argv[2]) if len(sys.argv) > 2 else 100
out = []
for r in rows:
    if r.get('total_pnl') is None:
        out.append((float('-inf'), r['name'], 'ERROR ' + json.dumps([f.get('error') for f in r['folds']][:1])))
        continue
    out.append((r['total_pnl'], r['name'], 'folds ' + ' '.join(f"{f['pnl']:9.1f}" for f in r['folds'])
                + f"  pen {r['total_penalty']:7.1f} fills {sum(f['fills'] for f in r['folds']):5d}"
                + f" vol {sum(f['traded_volume'] for f in r['folds']):7d} |inv| " +
                  ' '.join(str(f['inventory']) for f in r['folds'])
                + f" dd {max(f['drawdown_sampled'] for f in r['folds']):7.0f}"))
out.sort(key=lambda x: -x[0])
for t, n, s in out[:top]:
    print(f"{t if t != float('-inf') else 0:10.2f}  {n:34s} {s}")
