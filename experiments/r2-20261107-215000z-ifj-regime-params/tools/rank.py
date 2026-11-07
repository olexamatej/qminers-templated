"""Rank sweep results for r2-20261107-215000z-ifj-regime-params.

BASE = 173027, folds (31808, 52505, 40641, 23242, 24831). Prints configs above the baseline,
sorted by total, with per-fold deltas and the number of folds beating the baseline fold.
"""

import json
import sys

BASE = 173027.0
FOLDS = (31808.0, 52505.0, 40641.0, 23242.0, 24831.0)

rows = []
for path in sys.argv[1:]:
    for line in open(path):
        r = json.loads(line)
        if r.get('status') != 'completed':
            print('FAILED', r.get('name'), r.get('error'))
            continue
        fp = [f['pnl'] for f in r['folds']]
        wins = sum(1 for a, b in zip(fp, FOLDS) if a > b)
        rows.append((r['total_pnl'], wins, r.get('positive_folds'), r.get('total_penalty'),
                     r['name'], json.dumps(r['params']), fp, r.get('run_id')))

rows.sort(reverse=True)
print(f"{'total':>9} {'d':>7} {'w':>2} {'pen':>5}  {'folds':<44} {'name':<32} params")
for total, wins, pf, pen, name, params, fp, rid in rows:
    fs = ' '.join(f'{x / 1000:6.1f}' for x in fp)
    print(f'{total:9.0f} {total - BASE:+7.0f} {wins:2d} {pen:5.0f}  {fs}  {name:<32} {params}')
