from pathlib import Path
import hashlib,json,os,subprocess,time
p=Path('sprint/betA')
grid=json.loads((p/'grid.json').read_text())['grid']
env=dict(os.environ,UV_CACHE_DIR='/tmp/qminers-betA-uv',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
active=[];todo=list(grid);start=time.time();blocked=None
while todo or active:
    for item,proc,opened,t0,command in active[:]:
        if proc.poll() is not None:
            opened.close()
            strategy=p/f"{item['cfg']}.py"
            receipt=dict(cfg=item['cfg'],command=command,exit_code=proc.returncode,elapsed_s=time.time()-t0,source_sha256=hashlib.sha256(strategy.read_bytes()).hexdigest())
            (p/f"{item['cfg']}.receipt.json").write_text(json.dumps(receipt,indent=2))
            print(json.dumps(receipt),flush=True)
            active.remove((item,proc,opened,t0,command))
            if proc.returncode:raise RuntimeError(item['cfg'])
    processes=subprocess.check_output(['ps','-eo','args'],text=True).splitlines()
    total=sum(('exchange-simulator --strategy' in line and ('/.venv/bin/python ' in line or line.startswith('python '))) for line in processes)
    total+=sum(('python sprint/' in line and ('research.py' in line or 'fit.py' in line)) for line in processes)
    load=os.getloadavg()[0]
    if todo and len(active)<2 and total<4 and load<12:
        item=todo.pop(0);cfg=item['cfg'];strategy=p/f'{cfg}.py'
        command=['uv','run','exchange-simulator','--strategy',str(strategy),'--backtest','data/round3_train.csv','--log-dir',f'sprint/runs/betA-{cfg}','--no-logs']
        opened=(p/f'{cfg}.log').open('w');t0=time.time()
        proc=subprocess.Popen(command,stdout=opened,stderr=subprocess.STDOUT,env=env)
        active.append((item,proc,opened,t0,command));blocked=None
        print(json.dumps(dict(started=cfg,host_replays_before=total,load=load)),flush=True)
    elif todo and not active:
        if blocked is None:blocked=time.time()
        if time.time()-blocked>600:raise RuntimeError('Host concurrency/load slot blocked for ten minutes')
    if todo or active:time.sleep(3)
print('ALL CONFIGURATIONS FINISHED',flush=True)
