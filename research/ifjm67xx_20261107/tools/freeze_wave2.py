"""One predeclared adaptive wave, <=12 configs; train WF evidence only."""
import importlib.util,json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[3];C=R/'research/ifjm67xx_20261107'
spec=importlib.util.spec_from_file_location('freeze',C/'tools/freeze_wave.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
first=json.loads((C/'manifest.json').read_text());ids=json.loads((C/'runtime.json').read_text())['experiment_ids'];rows=[]

def add(name,track,params):
 s=mod.generate((R/'experiments'/ids[track]/'strategy.py').read_text(),params)
 p=C/'uploads'/f'{name}.py';p.write_text(s)
 rows.append({'name':name,'track':track,'role':'candidate','params':params,'source':str(p.relative_to(R)),'sha256':hashlib.sha256(s.encode()).hexdigest(),'hypothesis':ids[track]})
for k,skew in [(1.0,.0005),(1.0,.001),(2.0,.0005)]:add(f'IFJm6701-w2-k{k}-s{skew}','6701',{'TARGET_K':k,'TARGET_SKEW':skew})
for st in [.5,1.0]:
 for margin in [.2,.3]:add(f'IFJm6702-w2-s{st}-m{margin}','6702',{'TOX_MODE':1,'TOX_STRENGTH':st,'TOX_MARGIN':margin})
for gain in [.1,.25,.5]:add(f'IFJm6703-w2-original-g{gain}','6703',{'MOMENTUM_GAIN':gain,'MOMENTUM_GATE':0.0})
f=json.loads((C/'fits/prefix.json').read_text())
for gain in [.1,.2]:add(f'IFJm6703-w2-latency-g{gain}','6703',{'MOMENTUM_GAIN':gain,'MOMENTUM_GATE':0.0,'COEF':tuple(f['coef']),'INTERCEPT':f['intercept']})
assert len(rows)==12
out={'wave':2,'attribution':first['attribution'],'rationale':'Wave1 inventory/reserve mostly lower PnL; reduce skew. Rule toxicity near-flat; test modest margins. Hard reversal veto costly; test soft momentum only. No full-tape track results consulted.','candidates':rows,'based_on_receipts':[str(p.relative_to(R)) for p in sorted((C/'remote').glob('*.json'))]}
(C/'manifest-wave2.json').write_text(json.dumps(out,indent=2)+'\n')
print('frozen adaptive wave',len(rows))
