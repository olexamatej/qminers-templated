"""Run the two pre-registered Zx4 configurations through the existing evaluator."""
import json
from pathlib import Path
import subprocess
import sys

root=Path.cwd()
id='r2-20261107-205019z-zx4-forecast-scale'
subprocess.run([sys.executable,'build_native.py'],check=True)
from simulator.simulator import ExchangeSimulator
assert ExchangeSimulator.__module__=='simulator._engine_native'
subprocess.run([sys.executable,'experiment.py','doctor','--dataset','88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'],check=True)
(root/'responses').mkdir()
summary={}
for label in ['off','on']:
 command=[sys.executable,'experiment.py','run','--config',f'experiments/configs/{id}-Zx4-{label}.json',
          '--fit','fixed','--model-available-us','67','--folds','5','--initial-train-fraction','0.375',
          '--member','LufyCZ','--model','gpt-6-astra','--effort','xhigh']
 if label=='on':command.append('--observe-forecast')
 response=root/'responses'/f'{label}.json'
 with response.open('w') as f: process=subprocess.run(command,stdout=f)
 summary[label]={'exit_code':process.returncode,'response':str(response.relative_to(root))}
 if response.stat().st_size:
  result=json.loads(response.read_text());summary[label]['run']=result.get('run')
 print(label,summary[label],flush=True)
 (root/'responses/summary.json').write_text(json.dumps(summary,indent=2)+'\n')
