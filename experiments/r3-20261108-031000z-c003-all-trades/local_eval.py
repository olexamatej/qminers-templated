"""Matched local native expanding train evaluations, two concurrent jobs."""
from concurrent.futures import ThreadPoolExecutor
import json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]

def main():
 def run(pair):
  d,label=pair; out=d/('local-'+label+'.json');err=d/('local-'+label+'.stderr')
  if out.exists() and json.loads(out.read_text()).get('outcome',{}).get('status')=='completed':return
  config=ROOT/'experiments/configs'/(d.name+('-baseline' if label=='baseline' else '-C001')+'.json')
  command=[str(ROOT/'.venv/bin/python'),'experiment.py','run','--config',str(config),'--fit','hb25-ols-v1' if label=='baseline' else 'hb25-all-trades-ols-v1']
  print('start',d.name,label,flush=True)
  with out.open('w') as stdout,err.open('w') as stderr:
   result=subprocess.run(command,cwd=ROOT,env={**os.environ,'QMINERS_FOLD_JOBS':'2'},stdout=stdout,stderr=stderr)
  record=json.loads(out.read_text());print('finish',d.name,label,record.get('run'),record.get('outcome',{}).get('status'),record.get('outcome',{}).get('metrics',{}).get('pnl'),flush=True)
  if result.returncode:raise RuntimeError(f'{d.name} {label}: see {err}')
 dirs=[ROOT/'experiments'/name for name in ('r3-20261108-031000z-c003-all-trades','r3-20261108-031001z-c006-all-trades')]
 with ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(run,[(d,l) for l in ('baseline','on') for d in dirs]))
if __name__=='__main__':main()
