from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib,json,os,subprocess,time
p=Path('sprint/lane2')
grid=json.loads((p/'grid.json').read_text())['grid']
env=dict(os.environ,UV_CACHE_DIR='/tmp/qminers-lane2-uv')
def run(item):
    name=item['cfg']; strategy=p/f'{name}.py'
    command=['uv','run','exchange-simulator','--strategy',str(strategy),'--backtest','data/round3_train.csv','--log-dir',f'sprint/runs/lane2-{name}','--no-logs']
    start=time.time()
    with (p/f'{name}.log').open('w') as out:
        r=subprocess.run(command,stdout=out,stderr=subprocess.STDOUT,env=env)
    record={'cfg':name,'command':command,'source_sha256':hashlib.sha256(strategy.read_bytes()).hexdigest(),'elapsed_s':time.time()-start,'exit_code':r.returncode}
    (p/f'{name}.receipt.json').write_text(json.dumps(record,indent=2))
    print(json.dumps(record),flush=True)
    assert r.returncode==0,name
for offset in range(0,len(grid),3):
    subprocess.run(['uptime'],check=True)
    # A new batch starts only under the agreed load ceiling.
    start=time.time()
    while os.getloadavg()[0]>=12:
        if time.time()-start>300:
            raise RuntimeError('load >=12 for five minutes; batch not started')
        time.sleep(10)
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(run,grid[offset:offset+3]))
print('ALL EIGHT FINISHED',flush=True)
