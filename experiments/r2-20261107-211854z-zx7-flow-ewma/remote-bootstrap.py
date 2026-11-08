import json
from pathlib import Path
import subprocess
import sys
root=Path.cwd()
commands={'hb8': ['experiment.py', 'run', '--config', 'experiments/configs/r2-20261107-211854z-zx7-flow-ewma-Zx7-hb8.json', '--fit', 'fixed', '--folds', '5', '--initial-train-fraction', '0.375', '--observe-forecast', '--member', 'LufyCZ', '--model', 'gpt-6-astra', '--effort', 'xhigh', '--model-available-us', '67'], 'raw': ['experiment.py', 'run', '--config', 'experiments/configs/r2-20261107-211854z-zx7-flow-ewma-Zx7-raw.json', '--fit', 'hb8-ols-v1', '--folds', '5', '--initial-train-fraction', '0.375', '--observe-forecast', '--member', 'LufyCZ', '--model', 'gpt-6-astra', '--effort', 'xhigh'], 'normalized': ['experiment.py', 'run', '--config', 'experiments/configs/r2-20261107-211854z-zx7-flow-ewma-Zx7-normalized.json', '--fit', 'hb8-flow-ewma-v1', '--folds', '5', '--initial-train-fraction', '0.375', '--observe-forecast', '--member', 'LufyCZ', '--model', 'gpt-6-astra', '--effort', 'xhigh']}
subprocess.run([sys.executable,'build_native.py'],check=True)
from simulator.simulator import ExchangeSimulator
assert ExchangeSimulator.__module__=='simulator._engine_native'
subprocess.run([sys.executable,'experiment.py','doctor','--dataset','88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'],check=True)
(root/'responses').mkdir()
summary={}
for label,command in commands.items():
 response=root/'responses'/f'{label}.json'
 with response.open('w') as f:process=subprocess.run([sys.executable,*command],stdout=f)
 summary[label]={'exit_code':process.returncode,'response':str(response.relative_to(root))}
 if response.stat().st_size:
  result=json.loads(response.read_text());summary[label]['run']=result.get('run')
 print(label,summary[label],flush=True)
 (root/'responses/summary.json').write_text(json.dumps(summary,indent=2)+'\n')
