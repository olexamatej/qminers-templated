import json
from pathlib import Path
import subprocess
import sys
root=Path.cwd()
commands={'off': ['experiment.py', 'run', '--config', 'experiments/configs/r2-20261107-212912z-zx8-winsor-target-Zx8-off.json', '--fit', 'fixed', '--folds', '5', '--initial-train-fraction', '0.375', '--observe-forecast', '--member', 'LufyCZ', '--model', 'gpt-6-astra', '--effort', 'xhigh', '--model-available-us', '67'], 'hb8': ['experiment.py', 'run', '--config', 'experiments/configs/r2-20261107-212912z-zx8-winsor-target-Zx8-hb8.json', '--fit', 'fixed', '--folds', '5', '--initial-train-fraction', '0.375', '--observe-forecast', '--member', 'LufyCZ', '--model', 'gpt-6-astra', '--effort', 'xhigh', '--model-available-us', '67', '--observe-execution'], 'raw': ['experiment.py', 'run', '--config', 'experiments/configs/r2-20261107-212912z-zx8-winsor-target-Zx8-raw.json', '--fit', 'hb8-ols-v1', '--folds', '5', '--initial-train-fraction', '0.375', '--observe-forecast', '--member', 'LufyCZ', '--model', 'gpt-6-astra', '--effort', 'xhigh', '--observe-execution'], 'winsor': ['experiment.py', 'run', '--config', 'experiments/configs/r2-20261107-212912z-zx8-winsor-target-Zx8-winsor.json', '--fit', 'hb8-winsor-v1', '--folds', '5', '--initial-train-fraction', '0.375', '--observe-forecast', '--member', 'LufyCZ', '--model', 'gpt-6-astra', '--effort', 'xhigh', '--observe-execution']}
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

# Frozen diagnostic on the already scored first window; full logs remain disposable.
from experiment_tools.forecast_observer import ForecastObserver
from experiment_tools.execution_observer import ExecutionObserver
from experiment_tools.store import digest
from simulator.main import load_strategy_from_file
from simulator.simulator import SimulationConfig
import random
run=summary['off']['run']
request=json.loads((root/'experiments/runs'/run/'request.json').read_text())
candidate=request['candidate']
for name, expected in candidate['source_sha256'].items():
    assert digest(root/name)==expected, name
fold=request['evaluation']['folds'][0]
assert fold['validation']==[1350000041,1800000032]
data=root/'data/snapshots'/(request['dataset']['id']+'.csv')
assert digest(data)==request['dataset']['id']
checks=[]
for enabled in (False,True):
    target=root/'logs/markout-log-parity'/('on' if enabled else 'off')
    target.mkdir(parents=True,exist_ok=False)
    random.seed(candidate['seed'])
    strategy=load_strategy_from_file(candidate['strategy'],parameters=candidate['params'])
    config=SimulationConfig(public_depth=20,order_accept_delay_ms=5,max_position=100,
        max_potential_position=1000,position_breach_penalty_per_second=10000,
        event_log_path=target/'orders.csv',trade_log_path=target/'trades.csv')
    engine=ExchangeSimulator(strategy,config)
    execution=ExecutionObserver(strategy) if enabled else None
    observer=ForecastObserver(strategy,fold['validation'])
    result=engine.run(data,start_us=fold['validation'][0],end_us=fold['validation'][1])
    expected=json.loads((root/'experiments/runs'/run/'folds/1/result.json').read_text())
    assert result.model_dump(mode='json')==expected
    checks.append({name:digest(target/name) for name in ['orders.csv','trades.csv']})
assert checks[0]==checks[1]
(root/'responses/log-parity.json').write_text(json.dumps({'run':run,'fold':1,
    'score_interval_us':fold['validation'],'source_sha256':candidate['source_sha256'],
    'dataset_sha256':request['dataset']['id'],'identical_order_trade_logs':True,
    'result_matches_frozen_fold':True,'log_sha256':checks[0]},indent=2)+'\n')
print('Frozen full-log parity passed',flush=True)
