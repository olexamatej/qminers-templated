"""Run the frozen Yx queue through experiment.py inside the existing remote sandbox.

This is orchestration only: the shared evaluator owns plans, fits, replay and records.
"""
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT=Path.cwd()
sys.path.insert(0, str(ROOT))
CAMPAIGN=ROOT/'research/yx_20261107'
ATTR=['--member','LufyCZ','--model','gpt-6-astra','--effort','xhigh']


def evaluate(row):
    config=json.loads((ROOT/row['config']).read_text())
    label=config['candidate']
    logs=ROOT/'logs/yx2'; logs.mkdir(parents=True,exist_ok=True)
    command=[sys.executable,'experiment.py','run','--config',row['config'],'--fit',row['fit'],*ATTR]
    if row['fit'] in ('fixed','yx-policy-v1'): command+=['--model-available-us','67']
    if row['observe']: command+=['--observe-execution']
    command+=['--folds',str(20 if row['stage']=='crash' else 5),
              '--initial-train-fraction',str(.05 if row['stage']=='crash' else .375)]
    started=time.monotonic()
    with (logs/(label+'.json')).open('x') as stdout, (logs/(label+'.stderr')).open('x') as stderr:
        result=subprocess.run(command,stdout=stdout,stderr=stderr)
    raw=(logs/(label+'.json')).read_text()
    response=json.loads(raw) if raw.strip() else {}
    receipt={**row,'command':command[1:], 'run':response.get('run'),'exit_code':result.returncode,
             'wall_seconds':time.monotonic()-started}
    if receipt['run'] is None:receipt['error']=response.get('error', 'No runner ID; inspect retained stderr')
    return receipt


def parity(records):
    controls={r['label']:r['run'] for r in records if r['stage']=='controls'}
    for left,right in [('hb5-strict','policy'),('ladder','ladder-copy')]:
        for fold in range(1,6):
            a=ROOT/f'experiments/runs/{controls[left]}/folds/{fold}'
            b=ROOT/f'experiments/runs/{controls[right]}/folds/{fold}'
            assert (a/'result.json').read_bytes()==(b/'result.json').read_bytes(),(left,right,fold)
            assert (a/'pnl.csv').read_bytes()==(b/'pnl.csv').read_bytes(),(left,right,fold)
            ea=json.loads((a/'execution.json').read_text()); eb=json.loads((b/'execution.json').read_text())
            assert (ea['actions_sha256'],ea['private_sha256'])==(eb['actions_sha256'],eb['private_sha256'])
    (CAMPAIGN/'tranche2-control-parity.json').write_text(json.dumps(dict(result_and_curve_equal=True,
        copy_action_private_digests_equal=True,controls=controls),indent=2)+'\n')


def main():
    records_path=CAMPAIGN/'tranche2-launch-records.jsonl'
    if records_path.exists():raise RuntimeError('Use a new registered queue for retries; do not replay an existing launch')
    subprocess.run([sys.executable,'build_native.py'],check=True)
    from simulator.simulator import ExchangeSimulator
    assert ExchangeSimulator.__module__=='simulator._engine_native'
    subprocess.run([sys.executable,'experiment.py','doctor','--dataset',
        '88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'],check=True)
    os.environ['PYTHONPATH'] = str(ROOT/'tests') + ':' + str(ROOT)
    subprocess.run([sys.executable,'-m','unittest','tests.test_yx_campaign','tests.test_yx_policy','tests.test_execution_observer',
                    'tests.test_generate_snapshots','tests.test_generate_event_tapes','tests.test_time_splits'],check=True)
    queue=json.loads((CAMPAIGN/'tranche2-queue.json').read_text())
    assert len(queue)==85 and sum(r['stage']=='main' for r in queue)==76
    records=[]
    for stage in ('controls','main'):
        rows=[r for r in queue if r['stage']==stage]
        with ThreadPoolExecutor(max_workers=4) as pool:
            for future in as_completed([pool.submit(evaluate,row) for row in rows]):
                record=future.result(); records.append(record)
                with records_path.open('a') as output:output.write(json.dumps(record)+'\n')
                print(json.dumps(record),flush=True)
        failures=[r for r in records if r['exit_code']]
        if stage=='controls':
            if failures:raise RuntimeError('Control failure; no economic screen is interpretable')
            parity(records)
    print('Yx queue complete; all outcomes remain in central experiment records',flush=True)


if __name__=='__main__':main()
