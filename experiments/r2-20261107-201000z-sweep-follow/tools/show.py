"""Print sweep totals/folds from wf_sweep out.jsonl, sorted by total."""
import json
import sys

rows = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
rows.sort(key=lambda r: (r['total_pnl'] is not None, r['total_pnl']), reverse=True)
for r in rows:
    if r['total_pnl'] is None:
        errs = [f.get('error', '')[:60] for f in r['folds'] if 'error' in f]
        print(f"{r['name']:38s} ERROR {errs}")
        continue
    folds = ' '.join(f"{f['pnl']:9.1f}" for f in r['folds'])
    pen = r['total_penalty']
    vol = sum(f['traded_volume'] for f in r['folds'])
    print(f"{r['name']:38s} {r['total_pnl']:10.2f} | {folds} | pen {pen:7.1f} pos {r['positive_folds']} vol {vol}")
    if '--params' in sys.argv:
        print(' ' * 40, json.dumps(r['params']))
