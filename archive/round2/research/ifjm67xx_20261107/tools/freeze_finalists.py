"""Freeze policies using train WF only; then create separate full-tape fitted artifacts."""
import hashlib,importlib.util,json,re,shutil
from pathlib import Path
from experiment_tools.store import Store
R=Path(__file__).resolve().parents[3];C=R/'research/ifjm67xx_20261107'
spec=importlib.util.spec_from_file_location('summary',C/'tools/summarize.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
rows=m.rank();assert len(rows)==48 and all(x['status']=='completed' for x in rows)
attr=json.loads((C/'manifest.json').read_text())['attribution'];ids=json.loads((C/'runtime.json').read_text())['experiment_ids'];selection={};uploads=[]
fit=json.loads((C/'fits/full.json').read_text());store=Store(R)

def params(src,values):
 for k,v in values.items():src=re.sub(rf'^    {k} = .*$',lambda z:f'    {k} = {v!r}',src,count=1,flags=re.M)
 return src

def add_upload(name,source,track,role):
 uploads.append({'name':name,'source':str(source.relative_to(R)),'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'track':track,'role':role,'hypothesis':ids[track],'params':{}})

base=C/'baseline.py';add_upload('IFJ-baseline-repeat',base,'6701','exact-repeat')
full=C/'fullfit';full.mkdir(exist_ok=True)
for track in ['6701','6702','6703']:
 rs=[r for r in rows if r['track']==track and r['role']=='candidate']
 selected=max(rs,key=lambda r:(r['metrics']['pnl'],-len(r['params'])))
 # Best experimental variant is retained even if the preregistered promotion criterion fails.
 target=R/'experiments'/ids[track]/'final'/f'IFJm{track}.py';target.parent.mkdir(exist_ok=True);shutil.copyfile(R/selected['source'],target)
 selection[track]={**selected,'final_source':str(target.relative_to(R)),'decision':'promote' if selected['qualifies'] else 'archive-as-experimental-variant'}
 add_upload(f'IFJm{track}-repeat',target,track,'exact-repeat')
 store.add_candidate({'candidate':f'IFJm{track}-selected','hypothesis_revision':ids[track]+'-r1','dataset':'88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4','strategy':str(target.relative_to(R)),'params':{},'seed':0,'artifacts':[]})
 for name,source in [(f'IFJm{track}',target)]:
  text=params(source.read_text(),{'COEF':tuple(fit['coef']),'INTERCEPT':fit['intercept']})
  out=full/f'{name}_fullfit.py';out.write_text('# FULL-TAPE FIT: evaluation overlaps training; IN-SAMPLE, not forward evidence.\n'+text)
  add_upload(f'{name}-fullfit',out,track,'full-fit-in-sample')
text=params(base.read_text(),{'COEF':tuple(fit['coef']),'INTERCEPT':fit['intercept']})
p=full/'IFJ_baseline_fullfit.py';p.write_text('# FULL-TAPE FIT: evaluation overlaps training; IN-SAMPLE, not forward evidence.\n'+text);add_upload('IFJ-baseline-fullfit',p,'6701','full-fit-in-sample')
(C/'selection.json').write_text(json.dumps({'rule':'maximum train WF per independent track; promote only when full preregistered criterion passes','selected':selection,'no_full_track_replay_used':True},indent=2)+'\n')
(C/'manifest-final.json').write_text(json.dumps({'wave':'confirmation-and-in-sample','attribution':attr,'candidates':uploads},indent=2)+'\n')
print({t:(r['name'],r['metrics']['pnl'],r['decision']) for t,r in selection.items()})
