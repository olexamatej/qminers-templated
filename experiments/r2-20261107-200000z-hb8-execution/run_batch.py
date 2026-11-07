"""Publish isolated variants, then run train-only through the central CLI."""
import json
from pathlib import Path
import subprocess
import sys

BASE='r2-20261107-200000z-hb8-'
ROOT=Path(__file__).resolve().parents[2]
DATA='88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'
VARIANTS = [
 ('execution','hb8',{},'strategies/hybrid_mm_hb8.py'),
 ('execution','parity',{},None),
 ('execution','safe',{'safe_reserve':True},None),
 ('execution','cap50',{'safe_reserve':True,'take_cap':50},None),
 ('execution','cap100',{'safe_reserve':True,'take_cap':100},None),
 ('execution','edge',{'safe_reserve':True,'take_size':'edge'},None),
 ('execution','invsize',{'safe_reserve':True,'take_size':'inventory'},None),
 ('execution','liquidity',{'safe_reserve':True,'take_size':'liquidity'},None),
 ('queue','front0',{'safe_reserve':True,'queue_ahead':0},None),
 ('queue','front50',{'safe_reserve':True,'queue_ahead':50},None),
 ('queue','front100',{'safe_reserve':True,'queue_ahead':100},None),
 ('queue','flow50',{'safe_reserve':True,'queue_ahead':50,'queue_flow':True},None),
 ('inventory','band50',{'soft_band':50},None),
 ('inventory','band70',{'soft_band':70},None),
 ('inventory','replenish',{'replenish':0.5},None),
 ('inventory','aligned',{'soft_band':70,'aligned_band':True},None),
 ('wide','favorable',{'wide_policy':'favorable'},None),
 ('wide','reduce',{'wide_policy':'reduce'},None),
 ('wide','fair0',{'wide_fk':0.0},None),
 ('wide','fair06',{'wide_fk':0.6},None),
 ('timing','cool100',{'cooldown_us':100000},None),
 ('timing','cool400',{'cooldown_us':400000},None),
 ('timing','fresh150',{'freshness_us':150000},None),
 ('timing','conditional',{'conditional_timing':True},None),
 ('timing','terminal',{'terminal_end_us':3600000000},None),
]

def cli(*args):
 p=subprocess.run([sys.executable,'experiment.py',*args],cwd=ROOT,text=True,capture_output=True)
 if p.returncode:
  print(p.stdout,p.stderr,flush=True);raise RuntimeError(args)
 return p.stdout

if __name__=='__main__':
 mode=sys.argv[1]
 selected=set(sys.argv[2:])
 if mode=='publish':
  for stream in ('execution','queue','inventory','wide','timing'):
   cli('hypothesis','--file',f'experiments/{BASE+stream}/hypothesis.json')
  for stream,name,params,path in VARIANTS:
   spec=dict(candidate=BASE+stream+'-'+name,hypothesis_revision=BASE+stream+'-r1',dataset=DATA,
     strategy=path or f'experiments/{BASE}execution/strategy.py',params=params,seed=0,
     artifacts=['experiment_tools/execution_metrics.py'])
   draft=ROOT/'experiments'/f'{BASE}execution'/f'candidate-{name}.json'
   draft.write_text(json.dumps(spec,indent=2)+'\n')
   cli('candidate','--file',str(draft))
   print('published',name,flush=True)
 elif mode=='run':
  ledger=ROOT/'experiments'/f'{BASE}execution'/'batch.jsonl'
  for stream,name,params,path in VARIANTS:
   if selected and name not in selected:continue
   existing=[json.loads(x) for x in ledger.read_text().splitlines()] if ledger.exists() else []
   if any(x['name']==name for x in existing):continue
   result=json.loads(cli('run','--config',f'experiments/configs/{BASE+stream}-{name}.json','--fit','fixed','--model-available-us','1'))
   with ledger.open('a') as f:f.write(json.dumps({'name':name,'stream':stream,**result})+'\n')
   print(name,json.dumps(result),flush=True)
