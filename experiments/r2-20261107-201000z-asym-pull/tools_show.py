#!/usr/bin/env python
"""Print walk-forward totals and per-fold PnL from a wf_sweep out.jsonl."""
import json
import sys

for line in open(sys.argv[1]):
    r = json.loads(line)
    folds = r.get('folds', [])
    if 'error' in r or not folds:
        print(f"{r.get('name','?'):40s} ERROR {r.get('error', r)}")
        continue
    total = sum(f['pnl'] for f in folds)
    pen = sum(f.get('breach_penalty', 0.0) for f in folds)
    fl = ' '.join(f"{f['pnl']:9.1f}" for f in folds)
    print(f"{total:11.2f}  {r['name']:40s} folds[{fl}]  pen={pen:.0f}")
