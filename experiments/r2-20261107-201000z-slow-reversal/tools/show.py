#!/usr/bin/env python3
"""Print qminers-remote-sweep jsonl rows sorted by total_pnl: name, total, folds, penalty, positive folds."""
import json
import sys

rows = []
for path in sys.argv[1:]:
    for line in open(path):
        if not line.strip():
            continue
        r = json.loads(line)
        if r.get('total_pnl') is not None:
            rows.append(r)
        else:
            print(f"{r['name']:32s} {r.get('status')} {str(r.get('error'))[:120]}")
rows.sort(key=lambda r: -r['total_pnl'])
for r in rows:
    folds = ','.join(f"{f['pnl']:.0f}" for f in r['folds'])
    print(f"{r['total_pnl']:9.1f}  {r['name']:32s} pos={r['positive_folds']} pen={r['total_penalty']:.0f} [{folds}]  {json.dumps(r['params'])}")
