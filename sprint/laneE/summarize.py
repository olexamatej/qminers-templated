from pathlib import Path
import csv,json,hashlib
root=Path('sprint/laneE')
def read(name):
    d=Path('sprint/runs')/name
    result=json.loads((d/'result.json').read_text())
    p={int(float(r['elapsed_s'])):float(r['pnl']) for r in csv.DictReader((d/'pnl.csv').open())}
    def at(t):
        while t not in p and t>0: t-=1
        return p.get(t,0.)
    windows=[at(min(t+25,3599))-at(t) for t in range(0,3599,25)]
    return dict(pnl=result['pnl'],h1=p[1800],h2=p[3599]-p[1800],penalty=result['breach_penalty'],negative_windows=sum(v<0 for v in windows),windows=windows,fills=result['fills'],volume=result['traded_volume'])
baseline=read('lane2-both-w0.5-f1')
rows=[]
for c in json.loads((root/'manifest.json').read_text())['variants']:
    if not (Path('sprint/runs')/f"laneE-{c['cfg']}"/'result.json').exists(): continue
    r=read(f"laneE-{c['cfg']}")
    r['cfg']=c['cfg'];r['delta']=r['pnl']-baseline['pnl'];r['dh1']=r['h1']-baseline['h1'];r['dh2']=r['h2']-baseline['h2']
    r['accepted']=r['dh1']>0 and r['dh2']>0 and r['penalty']<=baseline['penalty']+1e-9
    r['losing_vs_c003_windows']=sum(x<y for x,y in zip(r['windows'],baseline['windows']))
    r['sha256_matches']=hashlib.sha256((root/f"{c['cfg']}.py").read_bytes()).hexdigest()==c['sha256']
    rows.append(r)
headers='| cfg | PnL | Δ | ΔH1 | ΔH2 | penalty | ztrátová okna /144 |\n|---|---:|---:|---:|---:|---:|---:|'
lines=[headers]
for r in rows:
    lines.append(f"| {r['cfg']} | {r['pnl']:,.2f} | {r['delta']:+,.2f} | {r['dh1']:+,.2f} | {r['dh2']:+,.2f} | {r['penalty']:,.2f} | {r['negative_windows']} |")
(root/'results.json').write_text(json.dumps(dict(baseline=baseline,results=rows),indent=2))
(root/'table.md').write_text('\n'.join(lines)+'\n')
print('\n'.join(lines))
print('Baseline H1/H2:',baseline['h1'],baseline['h2'])
print('Accepted:',[r['cfg'] for r in rows if r['accepted']])
