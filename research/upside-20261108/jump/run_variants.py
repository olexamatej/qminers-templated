from pathlib import Path
import json,subprocess,time,hashlib
P=Path('/tmp/r4-upside-jump-20261108');root=Path('/tmp/qminers-clean-round4')
a=json.loads((P/'baseline-run/result.json').read_text());b=json.loads((root/'results/synthesis-round4.json').read_text())['metrics'];assert a==b,(a,b)
print('BASELINE EXACT PARITY',a['pnl'],flush=True)
for name in ['directional_depth','bounded_refill']:
 start=time.time()
 with (P/(name+'.log')).open('w') as f:
  r=subprocess.run([str(root/'.venv/bin/python'),str(root/'evaluate.py'),str(P/(name+'.py')),str(root/'data/round4_public.csv'),'--output',str(P/(name+'-run'))],cwd=root,stdout=f,stderr=subprocess.STDOUT)
 (P/(name+'-receipt.json')).write_text(json.dumps({'variant':name,'exit':r.returncode,'wall_seconds':time.time()-start,'strategy_sha256':hashlib.sha256((P/(name+'.py')).read_bytes()).hexdigest(),'attribution':{'model':'gpt-6-astra','reasoning_effort':'high'},'scope':'full Round4 public TRAIN'},indent=2))
 assert r.returncode==0
 print(name,(P/(name+'-run/result.json')).read_text(),flush=True)
