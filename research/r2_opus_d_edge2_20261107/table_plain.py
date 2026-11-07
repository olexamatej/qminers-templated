import json, sys
rows = [json.loads(l) for f in sys.argv[1:] for l in open(f) if l.strip()]
d = {}
for r in rows: d.setdefault(r['strategy'], {})[r['fold']] = r['pnl']
base = d.get('d_b0')
print(f'{"variant":12s} {"sum":>9s} ' + ' '.join(f'{"f"+str(k):>8s}' for k in range(1,6)) + '   dSum   d per fold vs d_b0')
for v, p in sorted(d.items(), key=lambda x: -sum(x[1].values())):
    s = sum(p.values())
    line = f'{v:12s} {s:9.0f} ' + ' '.join(f'{p.get(k, float("nan")):8.0f}' for k in range(1,6))
    if base and len(p) == 5:
        line += f' {s - sum(base.values()):7.0f}  ' + ' '.join(f'{p[k]-base[k]:7.0f}' for k in range(1,6))
    print(line)
