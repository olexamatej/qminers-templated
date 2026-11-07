import json
from pathlib import Path
import subprocess
import sys
root=Path.cwd()
ID='r2-20261107-211218z-zx6-hb8-refit'
subprocess.run([sys.executable,'build_native.py'],check=True)
from simulator.simulator import ExchangeSimulator
assert ExchangeSimulator.__module__=='simulator._engine_native'
subprocess.run([sys.executable,'experiment.py','doctor','--dataset','88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'],check=True)
(root/'responses').mkdir()
summary={}
for label in ['hb8','hb5','refit']:
 command=[sys.executable,'experiment.py','run','--config',f'experiments/configs/{ID}-Zx6-{label}.json','--folds','5','--initial-train-fraction','0.375','--member','LufyCZ','--model','gpt-6-astra','--effort','xhigh']
 command+=['--fit','hb8-ols-v1'] if label=='refit' else ['--fit','fixed','--model-available-us','67']
 if label!='hb5':command+=['--observe-forecast']
 response=root/'responses'/f'{label}.json'
 with response.open('w') as f:process=subprocess.run(command,stdout=f)
 summary[label]={'exit_code':process.returncode,'response':str(response.relative_to(root))}
 if response.stat().st_size:
  result=json.loads(response.read_text());summary[label]['run']=result.get('run')
 print(label,summary[label],flush=True)
 (root/'responses/summary.json').write_text(json.dumps(summary,indent=2)+'\n')
