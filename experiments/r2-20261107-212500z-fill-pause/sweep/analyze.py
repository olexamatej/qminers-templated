#!/usr/bin/env python3
"""Summarize fill-pause remote sweep results vs the EDGE2 1.0 reference (103573)."""
import json
import sys

REF_TOTAL = 103573.0
REF_FOLDS = [29510.0, 24763.0, 13214.0, 17586.0, 18500.0]
MAX_PENALTY = 2400.0

def rows(files):
    out = []
    for f in files:
        for line in open(f):
            r = json.loads(line)
            if r.get('status') != 'completed':
                print('NONCOMPLETED', r.get('name'), r.get('status'), file=sys.stderr)
                continue
            folds = [x['pnl'] for x in r['folds']]
            wins = sum(1 for p, q in zip(folds, REF_FOLDS) if p > q)
            out.append((r['name'], r.get('total_pnl'), wins, r.get('total_penalty'), folds, r.get('params') or {}, r.get('run_id')))
    return out

if __name__ == '__main__':
    files = sys.argv[1:] or ['stage1_remote.jsonl']
    rs = sorted(rows(files), key=lambda t: -(t[1] or 0))
    print(f"{'name':<22}{'total':>10}{'vs103k':>9}{'foldWins':>9}{'pen':>7}  folds")
    for name, tot, wins, pen, folds, params, rid in rs:
        star = ' *' if tot > REF_TOTAL and wins >= 4 and pen <= MAX_PENALTY else ''
        print(f"{name:<22}{tot:>10.0f}{tot-REF_TOTAL:>9.0f}{wins:>9}{pen:>7.0f}  "
              + ' '.join(f'{p:7.0f}' for p in folds) + star)
