"""One sequential, immutable baseline + predeclared ablations batch; run from repo root."""
from pathlib import Path
import json, os, subprocess, sys, time
P=Path(__file__).resolve().parent
R=P.parents[1]
os.chdir(R)
os.environ.update(OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1')
from simulator.simulator import ExchangeSimulator
assert ExchangeSimulator.__module__ == 'simulator._engine_native'
commands=[]
def run(args, label):
    command=[sys.executable, str(R/'experiment.py'), *args]
    commands.append(command)
    (P/'commands.json').write_text(json.dumps(commands,indent=2)+'\n')
    start=time.monotonic()
    result=subprocess.run(command,text=True,capture_output=True)
    (P/(label+'.stdout')).write_text(result.stdout)
    (P/(label+'.stderr')).write_text(result.stderr)
    print(label, 'exit', result.returncode, 'seconds',round(time.monotonic()-start,2),flush=True)
    if result.returncode: print(result.stderr,flush=True)
    return result
run(['doctor','--dataset','88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'],'doctor')
for name in json.loads((P/'predeclared.json').read_text()):
    r=run(['candidate','--file',str(P/(name+'.json'))],'publish-'+name)
    if r.returncode: raise SystemExit(r.returncode)
    r=run(['run','--config',f'experiments/configs/ifj-gauntlet-ablations-{name}.json','--fit','fixed','--model-available-us','1350000000','--folds','5','--initial-train-fraction','0.375','--member','Dominik Huml','--model','gpt-6-astra','--effort','high'],'run-'+name)
    if r.returncode: raise SystemExit(r.returncode)
