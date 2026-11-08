"""Execute the frozen 92-case plan through experiment.py; resume only exact completed cases."""
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PLAN=json.loads((HERE/'plan.json').read_text())
LEDGER=HERE/'run_index.jsonl'
ENV=dict(os.environ,QMINERS_FOLD_JOBS='2',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')


def completed():
    found={}
    for line in LEDGER.read_text().splitlines() if LEDGER.exists() else []:
        record=json.loads(line)
        out=json.loads((ROOT/'experiments/runs'/record['run']/'outcome.json').read_text())
        if out['status']=='completed':
            found[record['candidate']]=record['run']
    return found


def run_one(candidate):
    if shutil.disk_usage(ROOT).free<150_000_000:
        raise RuntimeError('Insufficient free storage before new candidate; existing records retained')
    command=[sys.executable,str(ROOT/'experiment.py'),'run','--config',str(ROOT/'experiments/configs'/f'{candidate}.json'),
             '--fit','fixed','--model-available-us','1','--observe-execution']
    result=subprocess.run(command,cwd=ROOT,env=ENV,capture_output=True,text=True,timeout=920)
    try:
        receipt=json.loads(result.stdout)
    except ValueError:
        raise RuntimeError(f'{candidate}: CLI failed before receipt: {result.stderr[-2000:]}')
    record=dict(candidate=candidate,run=receipt['run'])
    return record,receipt['outcome']


def save(record):
    with LEDGER.open('a') as stream:
        stream.write(json.dumps(record,sort_keys=True)+'\n')
    print(json.dumps(record),flush=True)


def evaluate(candidates,workers=4):
    done=completed()
    todo=[c for c in candidates if c not in done]
    failures=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures={pool.submit(run_one,c):c for c in todo}
        for future in as_completed(futures):
            record,outcome=future.result()
            save(record)
            if outcome['status']!='completed':
                failures.append(record)
    if failures:
        raise RuntimeError('Frozen cases failed; retain records and investigate before resuming: '+json.dumps(failures))
    return completed()


def outcome(run):
    return json.loads((ROOT/'experiments/runs'/run/'outcome.json').read_text())


def parity(done):
    a,b=done['fs-parent'],done['fs-disabled']
    ao,bo=outcome(a),outcome(b)
    assert ao['metrics']==bo['metrics']
    for x,y in zip(ao['folds'],bo['folds']):
        assert x['metrics']==y['metrics'] and x['output_sha256']['pnl.csv']==y['output_sha256']['pnl.csv']
        streams=[json.loads((ROOT/'experiments/runs'/r/'folds'/str(x['fold'])/'execution.json').read_text()) for r in [a,b]]
        assert all(streams[0][key]==streams[1][key] for key in ['actions_sha256','private_sha256'])
    old=outcome(PLAN['pressure_parity_run']); new=outcome(done['fs-flow-center'])
    assert old['metrics']==new['metrics'],(old['metrics'],new['metrics'])
    for x,y in zip(old['folds'],new['folds']):
        assert x['metrics']==y['metrics'] and x['output_sha256']['pnl.csv']==y['output_sha256']['pnl.csv']
        streams=[json.loads((ROOT/'experiments/runs'/r/'folds'/str(x['fold'])/'execution.json').read_text()) for r in [PLAN['pressure_parity_run'],done['fs-flow-center']]]
        assert all(streams[0][key]==streams[1][key] for key in ['actions_sha256','private_sha256'])
    print(json.dumps({'parity':'passed','parent_pnl':ao['metrics']['pnl'],'flow_center_pnl':new['metrics']['pnl']}),flush=True)


def main():
    done=evaluate(['fs-parent','fs-disabled','fs-flow-center'],workers=3)
    parity(done)
    for family in PLAN['families']:
        print(json.dumps({'family_start':family['feature'],'cases':len(family['variants'])}),flush=True)
        done=evaluate([v['candidate'] for v in family['variants']])
        base=outcome(done['fs-parent'])['metrics']['pnl']
        rows=[(v['name'],outcome(done[v['candidate']])['metrics']['pnl']-base) for v in family['variants']]
        print(json.dumps({'family_complete':family['feature'],'deltas':rows}),flush=True)
    assert len(completed())==PLAN['budget']==92
    print(json.dumps({'completed':92,'folds':460}),flush=True)


if __name__=='__main__':
    main()
