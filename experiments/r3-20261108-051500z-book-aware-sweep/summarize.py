"""Verify controls and reconcile native train results with mechanism diagnostics."""
import json
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUNS = {'parent':'20261108T043535009620Z-774ef3edce7c',
        'off':'20261108T051504937669Z-1752c9ae4352',
        'book':'20261108T051504929290Z-6f429737e378',
        'budget':'20261108T051504961625Z-6c10a36e9e31',
        'one':'20261108T051504928066Z-edb5b0411225'}
outcomes = {name:json.loads((ROOT/f'experiments/runs/{run}/outcome.json').read_text())
            for name,run in RUNS.items()}
assert outcomes['parent']['metrics'] == outcomes['off']['metrics']
summary = {'runs':RUNS, 'control_metrics_equal':True, 'control_curves_equal':True,
           'book_budget_curves_equal':True, 'variants':{}, 'important_blocks':{}}
for name,run in RUNS.items():
    blocks = []
    for fold in range(1,6):
        p=ROOT/f'experiments/runs/{run}/folds/{fold}/pnl.csv'
        if name in ('off','budget'):
            other=RUNS['parent' if name=='off' else 'book']
            assert p.read_bytes() == (ROOT/f'experiments/runs/{other}/folds/{fold}/pnl.csv').read_bytes()
        curve=pd.read_csv(p)
        assert curve.timestamp_us.max() <= 3_600_000_000
        curve['delta']=curve.pnl.diff().fillna(0)
        curve['block']=curve.timestamp_us//30_000_000*30
        blocks.extend({'fold':fold,'start_s':int(k),'pnl':float(v)}
                      for k,v in curve.groupby('block').delta.sum().items())
    summary['variants'][name]={'metrics':outcomes[name]['metrics'],
        'fold_pnl':[f['metrics']['pnl'] for f in outcomes[name]['folds']]}
    summary['important_blocks'][name]=[r for r in blocks if r['start_s'] in (2310,2370,2430,2610,2730,3060)]
for name in ('book','one'):
    d=json.loads((HERE/f'explain-{name}.json').read_text())
    summary['variants'][name]['decomposition']=d['diff']['decomposition']
    summary['variants'][name]['take_delta']=d['diff']['tags']['_take']
(HERE/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary['important_blocks'],indent=2))
