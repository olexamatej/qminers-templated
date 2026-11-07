"""Run frozen campaign harness; two workers maximum; each worker chooses DATA before import."""
import concurrent.futures as cf
import importlib.util
import json
import os
from pathlib import Path
import sys
import time
OUT=Path('/tmp/push1m/BB')
AC=Path('/tmp/push1m/AC')
os.environ['PYTHONDONTWRITEBYTECODE']='1'
sys.dont_write_bytecode=True
sys.path.insert(0,str(AC/'runtime'))

def worker(job):
    if job.get('data'):os.environ['PUSH1M_DATA']=job['data']
    else:os.environ['PUSH1M_DATA']=str(Path('/tmp/push1m/H/train.csv'))
    from simulator.simulator import ExchangeSimulator
    assert ExchangeSimulator.__module__=='simulator._engine_native',ExchangeSimulator.__module__
    name='campaign_harness_ac'
    spec=importlib.util.spec_from_file_location(name,AC/'harness_original.py');h=importlib.util.module_from_spec(spec);sys.modules[name]=h;spec.loader.exec_module(h)
    # All inputs are non-R1 synthetic/old or PHYSICAL train prefix, avoiding harness count-pass suffix access.
    captured=[]
    if job.get('record'):
        from simulator import main as cli
        original=cli.load_strategy_from_file
        def load(path):
            strategy=original(path);strategy.diag=[];captured.append(strategy);return strategy
        cli.load_strategy_from_file=load
    result=h.run_job(job)
    if job.get('record') and captured:
        import numpy as np
        np.savez_compressed(OUT/'observations'/job['tag'],obs=np.asarray(captured[0].bb_records),fills=np.asarray(captured[0].diag))
        cli.load_strategy_from_file=original
    result['data']=str(h.DATA);result['scenario']=job.get('scenario','');result['name']=job.get('name','');result['seed']=job.get('seed',6101)
    result['strategy_sha256']=__import__('hashlib').sha256(Path(job['strategy']).read_bytes()).hexdigest()
    return result

def main():
    jobs=json.loads(Path(sys.argv[1]).read_text());out=Path(sys.argv[2]);seen=set()
    if out.exists():
        for line in out.read_text().splitlines():
            r=json.loads(line);seen.add(r['tag'])
    jobs=[j for j in jobs if j['tag'] not in seen]
    print('RUNNING',len(jobs),'jobs',flush=True)
    with cf.ProcessPoolExecutor(max_workers=max(1,min(2,int(sys.argv[3]))) if len(sys.argv)>3 else 2) as pool:
        future={pool.submit(worker,j):j for j in jobs}
        for f in cf.as_completed(future):
            j=future[f]
            try:r=f.result()
            except BaseException as exc:r={'tag':j['tag'],'error':repr(exc)}
            with out.open('a') as fh:fh.write(json.dumps(r)+'\n')
            print(r.get('tag'),r.get('pnl',r.get('error')),r.get('breach_penalty'),r.get('runtime_s'),{k:v for k,v in r.get('stats',{}).items() if not k.startswith('ac_')},flush=True)
if __name__=='__main__':main()
