"""Synthetic engineering checks only. Does not access competition data."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time

from finalization_tools.learn import ROOT, h, export, fit, runtime
from finalization_tools.compare import compare
from simulator.main import load_strategy_from_file


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('output'); a=p.parse_args()
    out=Path(a.output).resolve(); out.mkdir(parents=True,exist_ok=False)
    def check(name,cmd):
        begin=time.monotonic()
        with (out/(name+'.stdout')).open('w') as stdout,(out/(name+'.stderr')).open('w') as stderr:
            result=subprocess.run(cmd,cwd=ROOT,stdout=stdout,stderr=stderr)
        h.dump(out/(name+'.json'),dict(command=cmd,exit_code=result.returncode,runtime_s=time.monotonic()-begin))
        if result.returncode: raise RuntimeError(name+' failed; see retained stderr')
    check('learning-tests',[sys.executable,'-m','unittest','finalization_tools.test_learning','-v'])
    for name,file in [('qas-inventory-price','test_contract.py'),('qas-alpha-price','test_contract.py'),('glft-correctness-audit','test_audit.py')]:
        check(name,[sys.executable,str(ROOT/'experiments'/('r0-20261107-123500z-'+name)/file)])
    rows=['Time,Operation,OrderId,Side,Volume,Price,Lifespan\n']
    previous=[]
    for k in range(201):
        t=k/100
        for oid in previous: rows.append(f'{t:.6f},Cancel,{oid},,,,\n')
        bid=100+(k%20 if k%40<20 else 40-k%40)
        previous=[]
        for side,price in [('B',bid),('A',bid+3)]:
            for j in range(3):
                oid=f'{k}-{side}-{j}'; previous.append(oid)
                rows.append(f'{t:.6f},Insert,{oid},{side},{3+j},{price if j<2 else price+(-1 if side=="B" else 1)},G\n')
        if k%7==0:
            side='B' if k%2 else 'A'; price=bid+3 if side=='B' else bid
            rows.append(f'{t+.006:.6f},Insert,t{k},{side},9,{price},F\n')
    tape=out/'synthetic.csv'; tape.write_text(''.join(rows))
    plan=h.make_plan(h.manifest(tape,'deterministic generated engineering fixture; verify_finalization.py','playground'))
    plan['data']['access']='synthetic, fully known'; plan['trial_budget']={'alpha':1.0,'fits_per_family':1}
    planfile=out/'plan.json'; h.dump(planfile,plan)
    generated=[]
    for levels in (1,3):
        f=out/f'features{levels}.csv'; export(planfile,'train',levels,f)
        model=out/f'model{levels}.json'; fit(f,model)
        for mode in ('zero','qi','ridge'):
            output=out/f'learned{levels}-{mode}.py'
            runtime(model,ROOT/'experiments/r0-20261107-123500z-linear-l1-alpha/template.py',output,mode)
            load_strategy_from_file(output)
            generated.append(output)
        compare(planfile,'train',[out/f'learned{levels}-zero.py',out/f'learned{levels}-qi.py',out/f'learned{levels}-ridge.py'],out/f'learned{levels}-cli',True)
    specs=[('inventory','qas-inventory-price',['control.py','strategy.py']),('qas','qas-alpha-price',['control.py','strategy.py']),('glft','glft-passive-comparison',['simple.py','control.py','strategy.py']),('integration','integration-artifacts',['fallback.py','candidate.py'])]
    artifacts=[]
    for label,name,files in specs:
        d=ROOT/'experiments'/('r0-20261107-123500z-'+name)
        paths=[d/f for f in files]; artifacts+=paths
        compare(planfile,'train',paths,out/(label+'-cli'),True)
    for path in artifacts+generated:
        source=path.read_bytes(); compile(source,str(path),'exec')
        tree=ast.parse(source)
        classes=[n for n in ast.walk(tree) if isinstance(n,ast.ClassDef) and any(isinstance(b,ast.Name) and b.id=='BaseStrategy' for b in n.bases)]
        assert len(classes)==1 and len(source)<=1024*1024
        load_strategy_from_file(path)
    h.dump(out/'artifact-hashes.json',{str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p):h.sha(p) for p in artifacts+generated})
    h.dump(out/'summary.json',dict(scope='synthetic technical smoke only',status='PASS',economic_new_data='NOT RUN',production_resources='UNVERIFIED',server_sandbox='UNVERIFIED',settings=h.SETTINGS,source_commit=h.git('rev-parse','HEAD').strip(),lock_sha256=h.sha(ROOT/'uv.lock')))

if __name__=='__main__': main()
