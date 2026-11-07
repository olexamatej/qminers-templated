import json, sys
rows = []
for p in sys.argv[1].split(','):
    rows += [json.loads(l) for l in open(p)]
top = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
filt = sys.argv[3] if len(sys.argv) > 3 else ''
ok = [r for r in rows if r.get('total_pnl') is not None and filt in r['name']]
ok.sort(key=lambda r: -r['total_pnl'])
for r in ok[:top]:
    print(f"{r['name']:34s} {r['total_pnl']:9.0f} pos {r['positive_folds']} pen {r['total_penalty']:6.0f} ", [int(f['pnl']) for f in r['folds']])
bad = [(r['name'], r.get('status'), str(r.get('error'))[:120]) for r in rows if r.get('total_pnl') is None]
print('done', len(rows), 'completed', len(ok), 'failed', bad[:5])
