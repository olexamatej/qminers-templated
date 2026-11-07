"""Paired CLI integration on a synthetic fixture; no economic evidence."""
from datetime import datetime,timezone
import hashlib,json,os,shlex,shutil,subprocess,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
TAPE='''Time,Operation,OrderId,Side,Volume,Price,Lifespan
0,Insert,b,B,1,100,G
0.001,Insert,a,A,1,102,G
0.010,Insert,s,A,2,100,F
0.020,Insert,b2,B,10,100,G
0.030,Insert,buy,B,2,102,F
0.040,Insert,a2,A,10,102,G
0.050,Cancel,absent,,,,
'''
for role in ('baseline','candidate'):
    run=HERE/'runs'/f'{sys.argv[1]}-{role}';run.mkdir(parents=True,exist_ok=False)
    source=(HERE/'strategy.py').read_text()
    if role=='baseline':
        for flag in ('participation_enabled','price_skew_enabled','risk_ioc_enabled'):
            source=source.replace('self.'+flag+' = True','self.'+flag+' = False')
    (run/'strategy.py').write_text(source);(run/'tape.csv').write_text(TAPE)
    log=ROOT/'logs'/HERE.name/run.name
    cmd=[sys.executable,'-m','simulator.main','--strategy',str(run/'strategy.py'),'--backtest',str(run/'tape.csv'),'--log-dir',str(log),'--public-depth','20','--no-logs']
    (run/'command.txt').write_text('PYTHONPATH='+str(ROOT)+' '+shlex.join(cmd)+'\n')
    provenance=dict(utc=datetime.now(timezone.utc).isoformat(),code_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),python=sys.version,
        hashes={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [run/'strategy.py',run/'tape.csv',ROOT/'uv.lock',*sorted((ROOT/'simulator').glob('*.py'))]},
        settings='5ms/20ticks/100/1000/10000; H90,q1; source flags are complete parameters',data='Synthetic integration only, tape.csv; no split/tuning/holdout',role=role,
        baseline_run=f'{sys.argv[1]}-baseline',origin='new deterministic fixture')
    start=time.monotonic()
    with (run/'stdout.txt').open('w') as out,(run/'stderr.txt').open('w') as err:
        result=subprocess.run(cmd,cwd=ROOT,env=dict(os.environ,PYTHONPATH=str(ROOT)),stdout=out,stderr=err)
    provenance.update(elapsed_seconds=time.monotonic()-start,exit_code=result.returncode)
    (run/'provenance.json').write_text(json.dumps(provenance,indent=2)+'\n');(run/'provenance.md').write_text('See provenance.json for exact source/data/engine/dependency hashes, parameters, role and timing. Synthetic integration only.\n')
    (run/'exit-code.txt').write_text(str(result.returncode)+'\n')
    if result.returncode:raise RuntimeError((run/'stderr.txt').read_text())
    for name in ('result.json','metadata.json','pnl.csv'):shutil.copy2(log/name,run/name)
    print(run.name,(run/'result.json').read_text())
