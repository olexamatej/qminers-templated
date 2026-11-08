"""All fixed-grid outcomes, with the same 25s windows as sprint/windows.py."""
from pathlib import Path
import ast, csv, json, hashlib, subprocess
import numpy as np
root=Path('sprint/betD')
grid=json.loads((root/'grid.json').read_text())
market={int(float(r['t_s'])):float(r['mid']) for r in csv.DictReader(open('research/market_grid_20261107/round-3-public-20261108/grid_1s.csv')) if r['mid']}
banned={'os','sys','open','getattr','eval','exec','type','__import__','compile','globals','locals','setattr','delattr','input','breakpoint'}
def validate(path):
    code=path.read_text();tree=ast.parse(code)
    assert len(code.encode())<=1024*1024
    assert sum(isinstance(n,ast.ClassDef) for n in ast.walk(tree))==1
    imports=[]
    for n in ast.walk(tree):
        if isinstance(n,ast.Import):
            imports.extend(a.name for a in n.names)
        elif isinstance(n,ast.ImportFrom):imports.append(n.module)
        elif isinstance(n,ast.Name):assert n.id not in banned, (path,n.id)
        elif isinstance(n,ast.Attribute):assert n.attr == '__init__' or not n.attr.startswith('__'),(path,n.attr)
    assert set(imports)<={'math','numpy','pandas','scipy','sklearn','simulator.models','simulator.strategy'},imports
    compile(code,str(path),'exec')
    return {'bytes':len(code.encode()),'imports':imports,'static_submission_check':'passed'}
def measure(cfg):
    run=Path('sprint/runs/betD-'+cfg['cfg'])
    result=json.loads((run/'result.json').read_text())
    curve={int(float(r['elapsed_s'])):float(r['pnl']) for r in csv.DictReader((run/'pnl.csv').open())}
    end=max(curve)
    def at(t):
        while t not in curve and t>0:t-=1
        return curve.get(t,0.0)
    wins=np.array([at(min(t+25,end))-at(t) for t in range(0,end,25)])
    rv=[]
    for t in range(0,end,25):
        mids=[market.get(s) for s in range(max(t,1),min(t+25,end)+1) if market.get(s)]
        rv.append(np.abs(np.diff(mids)).sum() if len(mids)>1 else 0)
    rv=np.array(rv);calm=rv<np.quantile(rv,0.6)
    assert abs(float(wins.sum())-result['pnl'])<1e-6
    path=Path(cfg['strategy']);assert hashlib.sha256(path.read_bytes()).hexdigest()==cfg['sha256']
    return {'cfg':cfg['cfg'],'pnl':result['pnl'],'h1':curve[1800],'h2':curve[3599]-curve[1800],'calm':float(wins[calm].sum()),'vol':float(wins[~calm].sum()),'penalty':result['breach_penalty'],'losing_windows':int((wins<0).sum()),'window_count':len(wins),'fills':result['fills'],'traded_volume':result['traded_volume'],'abs_inventory_q50':result['abs_inventory_q50'],'source':cfg['strategy'],'sha256':cfg['sha256'],'submission':validate(path)}
rows=[measure(c) for c in grid]
base=rows[0]
for row in rows:
    row.update(delta=row['pnl']-base['pnl'],delta_h1=row['h1']-base['h1'],delta_h2=row['h2']-base['h2'])
    row['accepted']=row['delta_h1']>0 and row['delta_h2']>0 and row['penalty']<=base['penalty']+1e-6
accepted=[r for r in rows if r['accepted']]
best=max(accepted,key=lambda r:r['pnl']) if accepted else base
out={'attribution':'Dominik Huml · gpt-6.1-sol · high','baseline':'C003','rows':rows,'best_accepted':best['cfg'] if accepted else None,'candidate':best['source'],'scope':'R3 train continuous screening only; WF left to lead'}
(root/'results.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
text='| cfg | PnL | Δ | ΔH1 | ΔH2 | calm | vol | penalty | ztrátová okna |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|\n'
for r in rows:
    text+='| '+r['cfg']+' | '+' | '.join(f"{r[k]:,.2f}" for k in ['pnl','delta','delta_h1','delta_h2','calm','vol','penalty'])+f" | {r['losing_windows']}/{r['window_count']} |\n"
(root/'table.md').write_text(text)
cmd=['.venv/bin/python','-I','sprint/windows.py']+['betD-'+c['cfg'] for c in grid]+['base-r2regime']
p=subprocess.run(cmd,capture_output=True,text=True,check=True)
(root/'windows.txt').write_text(p.stdout)
print(text)
print('Best accepted:',out['best_accepted'],'candidate:',out['candidate'])
