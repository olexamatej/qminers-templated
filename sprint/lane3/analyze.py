import csv, json
from pathlib import Path
from bisect import bisect_right
BASE=Path('sprint/runs/base-r2regime')
def metrics(path):
    result=json.loads((path/'result.json').read_text())
    p={int(float(r['elapsed_s'])):float(r['pnl']) for r in csv.DictReader((path/'pnl.csv').open())}
    ts=sorted(p); T=ts[-1]
    def at(t):
        i=bisect_right(ts,t)-1
        return p[ts[i]] if i>=0 else 0.0
    changes=[at(min(t+25,T))-at(t) for t in range(0,T,25)]
    return {'pnl':result['pnl'],'h1':at(1800),'h2':at(3599)-at(1800),'penalty':result['breach_penalty'],'neg25':sum(x<0 for x in changes),'windows':len(changes),'last_s':T,'terminal_curve_gap':result['pnl']-at(T)}
b=metrics(BASE)
rows=[]
for path in sorted(Path('sprint/runs').glob('lane3-*')):
    if not (path/'result.json').exists(): continue
    row={'cfg':path.name.removeprefix('lane3-'),**metrics(path)}
    row.update(delta=row['pnl']-b['pnl'],dh1=row['h1']-b['h1'],dh2=row['h2']-b['h2'])
    rows.append(row)
print('cfg | PnL | Δ | ΔH1 | ΔH2 | penalty | ztrátová 25s okna')
print('--- | ---: | ---: | ---: | ---: | ---: | ---:')
for r in rows:
    print(f"{r['cfg']} | {r['pnl']:.2f} | {r['delta']:+.2f} | {r['dh1']:+.2f} | {r['dh2']:+.2f} | {r['penalty']:.2f} | {r['neg25']}/{r['windows']}")
Path('sprint/lane3/results.json').write_text(json.dumps({'baseline':b,'rows':rows},indent=2)+'\n')
with Path('sprint/lane3/results.csv').open('w') as f:
    if rows:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
