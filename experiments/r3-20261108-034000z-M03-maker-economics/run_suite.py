"""Frozen four-policy native economic suite; no holdout, no parameter sweep."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import argparse,json,os,subprocess
ROOT=Path(__file__).resolve().parents[2];HERE=Path(__file__).resolve().parent
ART='experiments/r3-20261108-033000z-M01-maker-value/dataset.npz'

def main():
 parser=argparse.ArgumentParser();parser.add_argument("--correct-queue",action="store_true");args=parser.parse_args()
 py=str(ROOT/'.venv/bin/python')
 def cli(args):
  p=subprocess.run([py,'experiment.py',*args],cwd=ROOT,capture_output=True,text=True)
  if p.returncode:raise RuntimeError(p.stderr+p.stdout)
  return json.loads(p.stdout)
 if not (ROOT/'experiments/hypotheses'/HERE.name/'r1.json').exists():cli(['hypothesis','--file',str(HERE/'hypothesis.json')])
 variants=[('parent','baseline.py',{}),('M00','strategy.py',{'MAKER_MODE':0}),('M01','M01_selector.py',{'MAKER_MODE':1}),('M02','strategy.py',{'MAKER_MODE':-1})]
 if args.correct_queue:variants=[('M01-v2','M01_selector.py',{'MAKER_MODE':1}),('M02-v2','strategy.py',{'MAKER_MODE':-1})]
 manifest=[]
 for label,source,params in variants:
  candidate=dict(candidate=HERE.name+'-'+label,hypothesis_revision=HERE.name+'-r1',dataset='1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15',strategy=str((HERE/source).relative_to(ROOT)),params=params,artifacts=[ART],seed=0)
  config=HERE/(label+'.json');config.write_text(json.dumps(candidate,indent=2)+'\n')
  if not (ROOT/'experiments/configs'/(candidate['candidate']+'.json')).exists():registered=cli(['candidate','--file',str(config)])
  manifest.append(dict(label=label,config=str(ROOT/'experiments/configs'/(candidate['candidate']+'.json'))))
 (HERE/('manifest-v2.json' if args.correct_queue else 'manifest.json')).write_text(json.dumps(manifest,indent=2)+'\n')
 def run(entry):
  label=entry['label'];out=HERE/(label+'-result.json');err=HERE/(label+'-stderr.txt')
  if out.exists() and out.stat().st_size and json.loads(out.read_text())['outcome']['status']=='completed':return
  print('start',label,flush=True)
  with out.open('w') as stdout,err.open('w') as stderr:
   p=subprocess.run([py,'experiment.py','run','--config',entry['config'],'--fit','maker-value-v1','--model-available-us','1350000000'],cwd=ROOT,env={**os.environ,'QMINERS_FOLD_JOBS':'2','QMINERS_NATIVE_CACHE':'/tmp/qminers-M03-native-cache'},stdout=stdout,stderr=stderr)
  record=json.loads(out.read_text());print('finish',label,record['run'],record['outcome']['status'],record['outcome'].get('metrics',{}).get('pnl'),flush=True)
  if p.returncode:raise RuntimeError(err.read_text())
 with ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(run,manifest))
if __name__=='__main__':main()
