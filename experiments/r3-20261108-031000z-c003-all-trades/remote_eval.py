"""Four frozen evaluations through the documented HTTP runner; never print its URL.
A saved acceptance is resumed rather than uploaded again after interruption.
"""
from concurrent.futures import ThreadPoolExecutor
import argparse,hashlib,json,sys,time,urllib.request,urllib.error
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]

def save(p,obj):
 p.write_text(json.dumps(obj,indent=2)+'\n')

def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--retry-corrected', action='store_true', help='After adapter deployment, save a distinct corrected retry without overwriting failures')
 args=parser.parse_args()
 base=next(l.split('=',1)[1].strip().strip('\"\'') for l in (ROOT/'.env').read_text().splitlines() if l.startswith('RUNNER_URL=')).rstrip('/')
 def request(route,data=None,headers=None):
  try:
   with urllib.request.urlopen(urllib.request.Request(base+route,data=data,headers=headers or {}),timeout=45) as r:return json.load(r)
  except urllib.error.HTTPError as e:raise RuntimeError(f'HTTP {e.code}') from None
  except Exception as e:raise RuntimeError(type(e).__name__) from None
 health=request('/health');save(Path(__file__).parent/'remote-health.json',health)
 assert health['folds']==5 and health['initial_train_fraction']==.375
 print('remote health: five expanding folds, fraction .375',flush=True)
 def run(pair):
  d,label=pair; source=d/('baseline.py' if label=='baseline' else 'strategy.py');plan=json.loads((d/'plan.json').read_text());sha=hashlib.sha256(source.read_bytes()).hexdigest();assert sha==plan['sources'][source.name]
  receipt=d/(label+'-upload.json');target=d/(label+'-result.json')
  if target.exists():return
  if receipt.exists():job=json.loads(receipt.read_text())['job']
  else:
   headers={'Content-Type':'text/x-python','X-Member':'olexamatej','X-Model':'gpt-6.1-sol','X-Reasoning-Effort':'medium','X-Evaluation-Mode':'walk-forward','X-Hypothesis':d.name+': '+label+'; ingest all trades with execution timestamps before checking book'}
   accepted=request('/jobs',source.read_bytes(),headers);job=accepted['job'];save(receipt,dict(job=job,sha256=sha,headers=headers,transport='documented HTTP runner',created_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())))
  print(d.name,label,'accepted',job,flush=True)
  deadline=time.monotonic()+1920
  while time.monotonic()<deadline:
   try:r=request('/jobs/'+job)
   except RuntimeError as e:print(label,'poll',e,flush=True);time.sleep(5);continue
   if r.get('status') in ('completed','failed') or (r.get('outcome',{}).get('status')=='failed'):
    save(target,r);print(d.name,label,r.get('status'),r.get('outcome',{}).get('metrics',{}).get('pnl'),flush=True);return
   time.sleep(5)
  raise RuntimeError('Polling deadline; acceptance retained, do not resubmit')
 dirs=[ROOT/'experiments'/s for s in ['r3-20261108-031000z-c003-all-trades','r3-20261108-031001z-c006-all-trades']]
 with ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(run,[(d,l) for d in dirs for l in (('on-adapter-v2',) if args.retry_corrected else ('baseline','on'))]))
if __name__=='__main__':main()
