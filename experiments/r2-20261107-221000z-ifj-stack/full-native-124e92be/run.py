"""Reproduce four frozen sources on the full tape with the native CLI."""
from concurrent.futures import ThreadPoolExecutor,as_completed
from datetime import datetime,timezone
from pathlib import Path
import hashlib,json,os,subprocess,sys,time
R=Path(__file__).resolve().parents[3];HERE=Path(__file__).resolve().parent
DATA=Path('/home/metju/qminers-templated/data/snapshots/88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4.csv')
m=json.loads((HERE/'manifest.json').read_text());assert hashlib.sha256(DATA.read_bytes()).hexdigest()==m['dataset']
env=os.environ.copy();env['PYTHONPATH']='/home/metju/qminers-templated';env['OPENBLAS_NUM_THREADS']='1';env['OMP_NUM_THREADS']='1'

def run(row):
 source=R/row['frozen_source'];assert hashlib.sha256(source.read_bytes()).hexdigest()==row['sha256']
 out=HERE/'runs'/row['name'];out.mkdir(parents=True,exist_ok=False)
 cmd=[sys.executable,'-m','simulator.main','--strategy',str(source),'--backtest',str(DATA),'--log-dir',str(out),'--public-depth','20','--no-logs']
 req={'source_commit':m['commit'],'source_sha256':row['sha256'],'dataset':m['dataset'],'command':cmd,'attribution':m['attribution'],'fit':'none','account_resets':0,'protocol':'full-tape-native-confirmation','started_utc':datetime.now(timezone.utc).isoformat()}
 (out/'request.json').write_text(json.dumps(req,indent=2)+'\n');start=time.monotonic()
 p=subprocess.run(cmd,cwd=R,env=env,text=True,capture_output=True)
 (out/'stdout.txt').write_text(p.stdout);(out/'stderr.txt').write_text(p.stderr)
 result={'name':row['name'],'exit_code':p.returncode,'runtime_s':time.monotonic()-start,'source_sha256':row['sha256']}
 if p.returncode==0:result['metrics']=json.loads((out/'result.json').read_text())
 else:result['error']=p.stderr[-1000:]
 (out/'outcome.json').write_text(json.dumps(result,indent=2)+'\n')
 return result
rows=[]
with ThreadPoolExecutor(max_workers=4) as ex:
 for f in as_completed([ex.submit(run,row) for row in m['candidates']]):
  result=f.result();rows.append(result);print(json.dumps(result),flush=True)
(HERE/'results.json').write_text(json.dumps(rows,indent=2)+'\n')
assert len(rows)==4 and all(r['exit_code']==0 for r in rows)
