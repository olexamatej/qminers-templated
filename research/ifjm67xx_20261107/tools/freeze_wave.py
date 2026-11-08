"""Freeze the initial search before any economic measurement."""
from pathlib import Path
import hashlib,json,re
ROOT=Path(__file__).resolve().parents[3];C=ROOT/'research/ifjm67xx_20261107'
ids=json.loads((C/'runtime.json').read_text())['experiment_ids']
fit=json.loads((C/'fits/prefix.json').read_text())

def generate(src,params):
    for k,v in params.items():
        pat=rf'^    {k} = .*$'
        assert len(re.findall(pat,src,re.M))==1,k
        src=re.sub(pat,lambda m:f'    {k} = {v!r}',src,count=1,flags=re.M)
    return src

rows=[]
def add(name,track,params,base=None,role='candidate'):
    src=(ROOT/base).read_text() if base else (ROOT/'experiments'/ids[track]/'strategy.py').read_text()
    src=generate(src,params)
    p=C/'uploads'/f'{name}.py';p.parent.mkdir(exist_ok=True);p.write_text(src)
    rows.append({'name':name,'track':track,'role':role,'params':params,'source':str(p.relative_to(ROOT)),
                 'sha256':hashlib.sha256(src.encode()).hexdigest(),'hypothesis':ids.get(track,ids['6701'])})
base='research/ifjm67xx_20261107/baseline.py'
add('IFJ-baseline','6701',{},base,'baseline')
add('IFJm6701-disabled','6701',{'TARGET_SKEW':0.0,'IOC_RESERVE':0},role='disabled')
for k in [0.5,1.0,2.0]:
 for skew in [0.0015,0.003,0.006]:add(f'IFJm6701-k{k}-s{skew}','6701',{'TARGET_K':k,'TARGET_SKEW':skew})
for reserve in [20,40,60]:add(f'IFJm6701-reserve{reserve}','6701',{'IOC_RESERVE':reserve})
add('IFJm6702-disabled','6702',{'TOX_MODE':0},role='disabled')
for strength in [0.25,0.5,1.0]:
 for margin in [0.0,0.1]:add(f'IFJm6702-rule-s{strength}-m{margin}','6702',{'TOX_MODE':1,'TOX_STRENGTH':strength,'TOX_MARGIN':margin})
for lr in [0.01,0.03]:
 for margin in [0.0,0.1]:add(f'IFJm6702-online-lr{lr}-m{margin}','6702',{'TOX_MODE':2,'TOX_LR':lr,'TOX_MARGIN':margin})
add('IFJm6703-disabled','6703',{'MOMENTUM_GAIN':0.0,'MOMENTUM_GATE':0.0},role='disabled')
# New fits use true post-activation labels. Control is needed to isolate the momentum overlay.
pars={'COEF':tuple(fit['coef']),'INTERCEPT':fit['intercept']}
add('IFJ-prefix-latency-control','6703',pars,base,'latency-control')
for gain in [0.0,0.25,0.5]:
 for gate in [0.0,0.25,0.5]:
  if not gain and not gate:continue
  add(f'IFJm6703-g{gain}-gate{gate}','6703',{**pars,'MOMENTUM_GAIN':gain,'MOMENTUM_GATE':gate})
# Original-weight counterpart isolates overlay without a refit as well.
add('IFJm6703-original-weights','6703',{'MOMENTUM_GAIN':0.25,'MOMENTUM_GATE':0.25})
(C/'manifest.json').write_text(json.dumps({'wave':1,'selection':'WF only','budget_total':64,'attribution':{'member':'olexamatej','model':'gpt-6.1-sol','reasoning_effort':'medium'},'candidates':rows},indent=2)+'\n')
print('frozen',len(rows),'uploads')
