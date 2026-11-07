from pathlib import Path
import subprocess,os,time,json,hashlib,datetime,shutil,sys
id=sys.argv[1];d=Path('/tmp/qminers-'+id)/'experiments'/id;run=d/'signal-runs'/'validation-01';run.mkdir(parents=True)
sel=json.loads((d/'selection.json').read_text());py='/home/metju/qminers-templated/.venv/bin/python';cmd=[py,str(d/'research.py'),'signals','--tau',str(sel['tau'])];env=dict(os.environ,PYTHONPATH=str(d.parents[1]))
(run/'command.txt').write_text('PYTHONPATH='+str(d.parents[1])+' '+' '.join(cmd)+'\n')
for f in ['research.py','features.py','split-plan.json','selection.json','fit.json']:shutil.copy(d/f,run/f)
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
prov=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),code_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=d,text=True).strip(),source_sha256={f:sha(d/f) for f in ['research.py','features.py','harness.py','parent.py']},data=json.loads((d/'split-plan.json').read_text())['data'],settings=dict(latency_ms=5,depth_ticks=20,max_position=100,max_potential=1000,penalty=10000),python=sys.version,lock_sha256=sha(d.parents[1]/'uv.lock'),role='frozen selectedtau signal diagnostics; no trades; no final',labels='mid(t+55ms)-mid(t+5ms),last-public<=target,55ms end purge',sample='first valid callback at least5ms after previous selected; elapsed5s warmup',fit='OLS coefficient,thresholds,bucketedges fromtrain; block slope descriptive only')
(run/'provenance.json').write_text(json.dumps(prov,indent=2));(run/'provenance.md').write_text('See provenance.json; signal-only validation selectedtau; final forbidden.\n')
t=time.monotonic()
with (run/'stdout.txt').open('w') as out,(run/'stderr.txt').open('w') as err:r=subprocess.run(cmd,cwd=d.parents[1],env=env,stdout=out,stderr=err)
(run/'status.json').write_text(json.dumps(dict(exit_code=r.returncode,elapsed_s=time.monotonic()-t)));(run/'exit-code.txt').write_text(str(r.returncode)+'\n')
if r.returncode==0:shutil.copy(d/'signal-validation.json',run/'signal-validation.json')
print(id,r.returncode,time.monotonic()-t,flush=True)
