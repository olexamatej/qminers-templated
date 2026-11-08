"""Fixed 10-replay train screen; owned outputs only. Dominik Huml / gpt-6.1-sol / high."""
from pathlib import Path
import subprocess, json, time, os, hashlib, datetime
root=Path('sprint/betD')
grid=json.loads((root/'grid.json').read_text())
source=Path('sprint/lane2/both-w0.5-f1.py')
provenance={'attribution':'Dominik Huml · gpt-6.1-sol · high','started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'head':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'parent_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'data_sha256':hashlib.sha256(Path('data/round3_train.csv').read_bytes()).hexdigest(),'settings':{'latency_ms':5,'public_depth':20,'position_limit':100,'max_potential_position':1000,'penalty_per_second':10000,'backend':'simulator._engine_native'},'validation':'continuous R3 train screen only; lead owns WF'}
(root/'provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
records=[]
def start(cfg):
    path=Path('sprint/runs/betD-'+cfg['cfg']);path.mkdir(exist_ok=False)
    assert hashlib.sha256(Path(cfg['strategy']).read_bytes()).hexdigest()==cfg['sha256']
    cmd=['uv','run','exchange-simulator','--strategy',cfg['strategy'],'--backtest','data/round3_train.csv','--log-dir',str(path),'--no-logs']
    (path/'command.json').write_text(json.dumps(cmd,indent=2)+'\n')
    (path/'source.sha256').write_text(cfg['sha256']+'\n')
    log=(path/'stdout.log').open('w')
    p=subprocess.Popen(cmd,stdout=log,stderr=subprocess.STDOUT)
    print('START',cfg['cfg'],'pid',p.pid,'load',os.getloadavg()[0],flush=True)
    return cfg,path,p,log,time.monotonic()
def finish(item):
    cfg,path,p,log,t=item
    log.close()
    record={'cfg':cfg['cfg'],'exit_code':p.returncode,'elapsed_s':round(time.monotonic()-t,3),'sha256':cfg['sha256']}
    if p.returncode==0:
        result=json.loads((path/'result.json').read_text())
        record.update(pnl=result['pnl'],penalty=result['breach_penalty'])
    records.append(record)
    (path/'execution.json').write_text(json.dumps(record,indent=2)+'\n')
    (root/'execution.json').write_text(json.dumps(records,indent=2)+'\n')
    print('DONE',json.dumps(record),flush=True)
    if p.returncode: raise RuntimeError('Replay failed: '+cfg['cfg'])
# Disabled parity is a mandatory gate, not a candidate selected after seeing results.
item=start(grid[0]);item[2].wait();finish(item)
old=json.loads(Path('sprint/runs/lane2-both-w0.5-f1/result.json').read_text())
new=json.loads((item[1]/'result.json').read_text())
assert old==new, {'baseline':old,'disabled':new}
assert Path('sprint/runs/lane2-both-w0.5-f1/pnl.csv').read_bytes()==(item[1]/'pnl.csv').read_bytes(),'disabled curve differs'
print('OFF EXACT RESULT AND CURVE PARITY OK',flush=True)
queue=list(grid[1:]);active=[]
while queue or active:
    for item in active[:]:
        if item[2].poll() is not None:
            finish(item);active.remove(item)
    while queue and len(active)<3 and os.getloadavg()[0]<11.5:
        active.append(start(queue.pop(0)))
    if queue or active: time.sleep(1)
print('GRID COMPLETE',flush=True)
