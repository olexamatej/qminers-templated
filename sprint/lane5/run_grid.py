from pathlib import Path
import subprocess
import os
import time
import json
import csv
import hashlib
P = Path('sprint/lane5')
configs = ['off','w025','w075','reg025','reg050','reg075','h025','h200','smooth-short','smooth-long']
active = []
completed = []
start = time.time()
env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1')
while configs or active:
    for cfg, proc, log, begun in active[:]:
        code = proc.poll()
        if code is not None:
            log.close()
            active.remove((cfg,proc,log,begun))
            completed.append({'cfg':cfg,'exit_code':code,'seconds':round(time.time()-begun,2)})
            print('DONE',completed[-1],flush=True)
            (P/'execution.json').write_text(json.dumps(completed, indent=2))
    if configs and len(active)<2:
        cfg = configs[0]
        if (P/f'{cfg}.py').exists():
            # Leave at least two replay slots for the other lane. Load gate is global.
            processes = subprocess.check_output(['ps','-eo','args'], text=True).splitlines()
            replays = sum(1 for line in processes if line.lstrip().startswith(('.venv/bin/python .venv/bin/exchange-simulator', '/home/dev/.t3/worktrees/qminers-templated/r3-sprint/.venv/bin/python')) and '--backtest' in line)
            if os.getloadavg()[0] < 12 and replays < 4:
                configs.pop(0)
                run = Path(f'sprint/runs/lane5-{cfg}')
                run.mkdir(exist_ok=False)
                source = P/f'{cfg}.py'
                cmd = ['.venv/bin/exchange-simulator','--strategy',str(source),'--backtest','data/round3_train.csv','--log-dir',str(run),'--no-logs']
                (run/'command.json').write_text(json.dumps({'command':cmd,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'attribution':'Dominik Huml · gpt-6.1-sol · high'},indent=2))
                log = (run/'stdout.log').open('w')
                proc = subprocess.Popen(cmd, stdout=log,stderr=subprocess.STDOUT,env=env)
                active.append((cfg,proc,log,time.time()))
                print('START',cfg, 'load',os.getloadavg()[0],flush=True)
    if time.time()-start > 900:
        print('TIME LIMIT', flush=True)
        for cfg, proc, log, begun in active:
            proc.terminate()
        break
    time.sleep(1)
print('FINISHED',time.time()-start,flush=True)
