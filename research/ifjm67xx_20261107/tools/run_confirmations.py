"""Fresh native runner records and separate diagnostic replays of frozen finalists."""
import argparse,json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
R=Path(__file__).resolve().parents[3];C=R/'research/ifjm67xx_20261107'

def main():
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['central','diagnostics']);a=p.parse_args();jobs=[]
 if a.mode=='central':
  for track in ['6701','6702','6703']:
   jobs.append((f'central-{track}',[sys.executable,'experiment.py','run','--config',f'experiments/configs/IFJm{track}-selected.json'],C/f'central-{track}.json'))
 else:
  selected=json.loads((C/'selection.json').read_text())['selected'];plan=json.loads((C/'plan.json').read_text())
  # Plan-only output is the central evaluator's exact score boundaries.
  for name,source in [('baseline','research/ifjm67xx_20261107/baseline.py')]+[(f'IFJm{k}',r['final_source']) for k,r in selected.items()]:
   if name!='baseline':jobs.append((name+'-full',[sys.executable,str(C/'tools/diagnose.py'),source,str(C/'diagnostics'/f'{name}-full.json')],None))
   for fold in plan['folds']:
    i=fold['fold'];start,end=fold['validation'];out=C/'diagnostics'/f'{name}-fold{i}.json'
    jobs.append((f'{name}-fold{i}',[sys.executable,str(C/'tools/diagnose.py'),source,str(out),'--start',str(start),'--end',str(end)],None))
  for source in sorted((C/'fullfit').glob('*.py')):
   name=source.stem;out=C/'diagnostics'/f'{name}-full.json';jobs.append((name,[sys.executable,str(C/'tools/diagnose.py'),str(source),str(out)],None))
 env=os.environ.copy();env['PYTHONPATH']='/home/metju/qminers-templated';env['OPENBLAS_NUM_THREADS']='1';env['OMP_NUM_THREADS']='1'
 def run(job):
  name,cmd,out=job
  if out is None and Path(cmd[3]).exists():return name,'saved'
  res=subprocess.run(cmd,cwd=R,env=env,text=True,capture_output=True)
  if out:
   out.write_text(res.stdout)
   if res.stderr:(out.with_suffix('.stderr.txt')).write_text(res.stderr)
  if res.returncode:return name,'FAILED',res.stderr[-600:],res.stdout[-300:]
  return name,'completed',res.stdout[-100:].strip() if not out else ''
 with ThreadPoolExecutor(max_workers=3 if a.mode=='central' else 4) as ex:
  for f in as_completed([ex.submit(run,j) for j in jobs]):print(json.dumps(f.result()),flush=True)
if __name__=='__main__':main()
