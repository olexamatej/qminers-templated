from pathlib import Path
import csv,json
import numpy as np
p=Path('sprint/lane2')
grid=json.loads((p/'grid.json').read_text())['grid']
def read(name):
    root=Path('sprint/runs')/name
    result=json.loads((root/'result.json').read_text())
    points={int(float(r['elapsed_s'])):float(r['pnl']) for r in csv.DictReader((root/'pnl.csv').open())}
    def at(t):
        while t not in points and t>0:
            t-=1
        return points.get(t,0.)
    tmax=max(points)
    windows=np.array([at(min(t+25,tmax))-at(t) for t in range(0,tmax,25)])
    return dict(pnl=result['pnl'],penalty=result['breach_penalty'],h1=at(1800),h2=at(3599)-at(1800),neg25=int(sum(windows<0)))
b=read('base-r2regime')
rows=[]
print('| cfg | PnL | Δ | ΔH1 | ΔH2 | penalty | ztrátová 25s okna |')
print('|---|---:|---:|---:|---:|---:|---:|')
print(f"| baseline / off | {b['pnl']:.2f} | 0 | 0 | 0 | {b['penalty']:.2f} | {b['neg25']} |")
for item in grid:
    cfg=item['cfg']
    if not (Path('sprint/runs')/f'lane2-{cfg}'/'result.json').exists():
        continue
    r=read(f'lane2-{cfg}')
    r.update(cfg=cfg,delta=r['pnl']-b['pnl'],delta_h1=r['h1']-b['h1'],delta_h2=r['h2']-b['h2'])
    r['accepted']=r['delta_h1']>0 and r['delta_h2']>0 and r['penalty']<=b['penalty']
    rows.append(r)
    print(f"| {cfg} | {r['pnl']:.2f} | {r['delta']:+.2f} | {r['delta_h1']:+.2f} | {r['delta_h2']:+.2f} | {r['penalty']:.2f} | {r['neg25']} |")
(p/'results.json').write_text(json.dumps({'baseline':b,'rows':rows},indent=2))
if rows:
    accepted=[r for r in rows if r['accepted']]
    best=max(accepted or rows,key=lambda r:r['pnl'])
    print('VERDICT', 'ANO' if accepted else 'NE', 'best',best['cfg'],'accepted',len(accepted),'/',len(rows))
