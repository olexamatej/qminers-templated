from pathlib import Path
import concurrent.futures, subprocess, time, json, os, hashlib
root=Path('sprint/laneE')
manifest=json.loads((root/'manifest.json').read_text())
manifest['head']=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
manifest['data_sha256']=hashlib.sha256(Path('data/round3_train.csv').read_bytes()).hexdigest()
manifest['lock_sha256']=hashlib.sha256(Path('uv.lock').read_bytes()).hexdigest()
(root/'manifest.json').write_text(json.dumps(manifest,indent=2))
def run(cfg):
    name=cfg['cfg']
    out=Path('sprint/runs')/f'laneE-{name}'
    assert not out.exists(),out
    env=os.environ.copy()
    env.update(PYTHONDONTWRITEBYTECODE='1',UV_NO_CACHE='1',UV_PYTHON_DOWNLOADS='never')
    cmd=['uv','run','--no-sync','exchange-simulator','--strategy',str(root/f'{name}.py'),'--backtest','data/round3_train.csv','--log-dir',str(out),'--no-logs']
    start=time.time()
    print('START',name,flush=True)
    with (root/f'{name}.log').open('w') as log:
        result=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,env=env)
    receipt=dict(cfg=name,cmd=cmd,exit_code=result.returncode,elapsed_s=time.time()-start,source_sha256=cfg['sha256'],data_sha256=manifest['data_sha256'])
    if (out/'result.json').exists(): receipt['result']=json.loads((out/'result.json').read_text())
    (root/f'{name}.receipt.json').write_text(json.dumps(receipt,indent=2))
    print('DONE',name,json.dumps(receipt),flush=True)
    return receipt
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    results=list(pool.map(run,manifest['variants']))
(root/'receipts.json').write_text(json.dumps(results,indent=2))
