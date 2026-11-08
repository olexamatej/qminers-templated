from pathlib import Path
import ast
import csv
import hashlib
import json
P = Path('sprint/lane5')
configs = ['off','w025','w075','reg025','reg050','reg075','h025','h200','smooth-short','smooth-long']
def metrics(run):
    path = Path('sprint/runs')/run
    result = json.loads((path/'result.json').read_text())
    points = {int(float(r['elapsed_s'])):float(r['pnl']) for r in csv.DictReader((path/'pnl.csv').open())}
    end = max(points)
    def at(t):
        while t not in points and t>0:
            t-=1
        return points.get(t,0.)
    neg = sum(at(min(t+25,end))-at(t)<0 for t in range(0,end,25))
    return {'pnl':result['pnl'],'penalty':result['breach_penalty'],'h1':points[1800],'h2':points[3599]-points[1800],'neg25':neg}
baseline = metrics('lane2-both-w0.5-f1')
assert baseline['pnl'] == 330084.76
allowed = {'numpy','pandas','scipy','sklearn','simulator.models','simulator.strategy'}
banned = {'open','eval','exec','getattr','setattr','hasattr','type','globals','locals','vars','__import__','compile','input','breakpoint'}
rows=[]
for cfg in configs:
    source = P/f'{cfg}.py'
    tree = ast.parse(source.read_text())
    for node in ast.walk(tree):
        if isinstance(node,ast.Import):
            assert all(n.name in allowed for n in node.names), (cfg,ast.dump(node))
        if isinstance(node,ast.ImportFrom):
            assert node.module in allowed, (cfg,ast.dump(node))
        if isinstance(node,ast.Name):
            assert node.id not in banned, (cfg,node.id)
        if isinstance(node,ast.Attribute):
            assert not node.attr.startswith('__') or node.attr == '__init__', (cfg,node.attr)
    assert source.stat().st_size <= 1048576
    r=metrics(f'lane5-{cfg}')
    r.update(cfg=cfg, delta=r['pnl']-baseline['pnl'],delta_h1=r['h1']-baseline['h1'],delta_h2=r['h2']-baseline['h2'])
    r['accepted']=r['delta_h1']>0 and r['delta_h2']>0 and r['penalty']<=baseline['penalty']+1e-8
    r['source_sha256']=hashlib.sha256(source.read_bytes()).hexdigest()
    command=json.loads((Path(f'sprint/runs/lane5-{cfg}')/'command.json').read_text())
    assert r['source_sha256']==command['source_sha256'], cfg
    rows.append(r)
off=rows[0]
assert all(off[k]==baseline[k] for k in ('pnl','penalty','h1','h2','neg25')), (off,baseline)
assert Path('sprint/runs/lane5-off/pnl.csv').read_bytes()==Path('sprint/runs/lane2-both-w0.5-f1/pnl.csv').read_bytes(), 'off curve mismatch'
fits=json.loads((P/'fit.json').read_text())
assert all(f['last_label_us']<1350000000 for f in fits['fits'].values())
(P/'results.json').write_text(json.dumps({'attribution':'Dominik Huml · gpt-6.1-sol · high','baseline':baseline,'off_entire_curve_byte_equal':True,'standalone_ast_checks':True,'fit_labels_inside_prefix':True,'rows':rows},indent=2))
print('| cfg | PnL | Δ vs C003 | ΔH1 | ΔH2 | penalty | ztrátová 25s okna |')
print('|---|---:|---:|---:|---:|---:|---:|')
for r in rows:
    print(f"| {r['cfg']} | {r['pnl']:,.2f} | {r['delta']:+,.2f} | {r['delta_h1']:+,.2f} | {r['delta_h2']:+,.2f} | {r['penalty']:,.2f} | {r['neg25']}/144 |")
accepted=[r for r in rows if r['accepted']]
print('ACCEPTED', [r['cfg'] for r in accepted])
if accepted:
    print('BEST ACCEPTED', max(accepted,key=lambda r:r['pnl'])['cfg'])
print('BEST PNL', max(rows,key=lambda r:r['pnl'])['cfg'])
print('OFF EXACT FULL CURVE; AST PASS; SOURCE HASHES MATCH; LABELS <1350s')
