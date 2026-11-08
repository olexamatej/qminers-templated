"""Supplementary frozen-finalist tests; never reads Round-2 beyond train.

Manual immutable records complement the primary central walk-forward records.
All methods keep native FIFO and engine risk/scoring unchanged.
"""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import resource
import shutil
import sys
import time

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from experiment_tools.store import digest, json_bytes, publish, utc_now
from experiment_tools.runner import environment, git_state
from experiment_tools.execution_metrics import ExecutionObserver
from experiment_tools.time_splits import make_folds
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig


def flow_tape(original, output):
    """Time-compress train prefix 2x; preserve every row and equal-time order."""
    if output.exists(): return
    with original.open(newline='') as source, output.open('x',newline='') as target:
        reader=csv.DictReader(source);writer=csv.DictWriter(target,fieldnames=reader.fieldnames);writer.writeheader()
        for row in reader:
            us=round(float(row['Time'])*1000000)
            if us >= 3600000000:break
            # integer floor preserves order; one-microsecond collisions are intentional
            row['Time']=f'{us//2/1000000:.6f}'
            writer.writerow(row)


def run(config_path, mode):
    config=json.loads(config_path.read_text())
    name=config['candidate']
    original=ROOT/config['strategy']
    assert digest(original)==config['source_sha256'][config['strategy']]
    directory=ROOT/'experiments'/ 'r2-20261107-200000z-hb8-execution'/'stress-runs'/(mode+'-'+name)
    directory.mkdir(parents=True,exist_ok=False)
    publish(directory/'strategy.py',original.read_bytes())
    params=dict(config['params']);latency=10 if mode=='latency10' else 5
    if mode.startswith('forecast'):
        params['forecast_scale']=float(mode.replace('forecast',''))
    data=ROOT/'data/snapshots/88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4.csv'
    if mode=='old':
        data=ROOT/'data/snapshots/dd4e00e281abe50c9a19e16c147ccbc0b5b69835fee567f00136402ef1e01d08.csv'
        intervals=[(27441,5749896406)]
    else:
        folds=make_folds('expanding',start_us=67,end_us=3600000000,count=5,initial_train_fraction=.375)
        intervals=[f.validation for f in folds]
        if mode=='flow2':
            transformed=ROOT/'data/hb8-flow2-train.csv';flow_tape(data,transformed);data=transformed
            intervals=[(lo//2,hi//2) for lo,hi in intervals]
    request=dict(created_utc=utc_now(),mode=mode,candidate=name,config_sha256=digest(config_path),
        source_sha256=digest(original),data=str(data),data_sha256=digest(data),params=params,intervals=intervals,
        environment=environment(),git=git_state(ROOT),backend=ExchangeSimulator.__module__,
        attribution=dict(member='olexamatej',model='gpt-6.1-sol',reasoning_effort='medium'),
        command=sys.argv,protocol='supplementary-frozen-finalist-v1',timeout_seconds=900)
    publish(directory/'request.json',json_bytes(request))
    assert ExchangeSimulator.__module__=='simulator._engine_native'
    execution=SimulationConfig(public_depth=20,order_accept_delay_ms=latency,max_position=100,
        max_potential_position=1000,position_breach_penalty_per_second=10000.)
    rows=[];start=time.monotonic()
    try:
        for fold,(lo,hi) in enumerate(intervals,1):
            strategy=load_strategy_from_file(directory/'strategy.py',parameters=params)
            observer=ExecutionObserver(strategy);engine=ExchangeSimulator(strategy,execution)
            began=time.monotonic();result=engine.run(data,start_us=lo,end_us=hi)
            diag=observer.finish(engine,result);diag['runtime_seconds']=time.monotonic()-began
            rows.append(dict(fold=fold,interval=[lo,hi],metrics=result.model_dump(mode='json'),execution=diag))
            publish(directory/f'fold-{fold}.json',json_bytes(rows[-1]))
        assert digest(data)==request['data_sha256']
        outcome=dict(status='completed',rows=rows,execution_config=execution.model_dump(mode='json'),
            runtime_seconds=time.monotonic()-start,peak_rss_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,
            pnl=sum(r['metrics']['pnl'] for r in rows),penalty=sum(r['metrics']['breach_penalty'] for r in rows))
    except Exception as error:
        outcome=dict(status='failed',error=repr(error),runtime_seconds=time.monotonic()-start)
        publish(directory/'outcome.json',json_bytes(outcome));raise
    publish(directory/'outcome.json',json_bytes(outcome))
    print(mode,name,outcome['pnl'],flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--config',type=Path,required=True)
    parser.add_argument('--mode',choices=['old','forecast1.3','forecast1.6','latency10','flow2'],required=True)
    args=parser.parse_args();run(args.config,args.mode)
