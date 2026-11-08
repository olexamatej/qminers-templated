import json, os, subprocess, time, hashlib
from pathlib import Path
from datetime import datetime, timezone
root=Path.cwd()
config=json.loads(Path('sprint/lane3/grid.txt').read_text())
queue=[c for c in config['configs'] if c!='baseline']
active={}
def count_replays():
    p=subprocess.run(['ps','-eo','args='],text=True,capture_output=True,check=True)
    return sum(any(arg.endswith('/exchange-simulator') or arg=='exchange-simulator' for arg in line.split()[:2]) and '--backtest' in line for line in p.stdout.splitlines())
while queue or active:
    for name,(p,f,t,receipt) in list(active.items()):
        status=p.poll()
        if status is not None:
            f.close(); receipt.update(exit_code=status,elapsed_s=time.monotonic()-t,finished_at=datetime.now(timezone.utc).isoformat())
            Path(f'sprint/runs/lane3-{name}/receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
            print(f'DONE {name} exit={status} elapsed={receipt["elapsed_s"]:.1f}s',flush=True)
            del active[name]
            if status: raise SystemExit(f'Failed {name}; inspect console.log')
    if queue and count_replays()<3 and os.getloadavg()[0]<12:
        name=queue.pop(0); out=Path(f'sprint/runs/lane3-{name}'); out.mkdir(exist_ok=False)
        source=Path(f'sprint/lane3/{name}.py')
        cmd=['uv','run','exchange-simulator','--strategy',str(source),'--backtest','data/round3_train.csv','--log-dir',str(out),'--no-logs']
        receipt={'command':cmd,'started_at':datetime.now(timezone.utc).isoformat(),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'attribution':config['attribution']}
        Path(out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
        subprocess.run(['uptime'],check=True)
        f=(out/'console.log').open('w');env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1')
        p=subprocess.Popen(cmd,stdout=f,stderr=subprocess.STDOUT,env=env)
        active[name]=(p,f,time.monotonic(),receipt)
        print(f'START {name} pid={p.pid}',flush=True)
    time.sleep(1)
print('GRID COMPLETE',flush=True)
