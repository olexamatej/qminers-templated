"""Verify the fixed online-learning recipe and paired native outcomes."""
from importlib import import_module
import json
import math
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2]
prior=import_module('experiments.r3-20261108-012300z-inventory-release.summarize')
r=prior.main(sys.argv[1:],labels=('baseline','disabled','learn','close'))
b=r['policies']['baseline']
for label,p in r['policies'].items():
    p.pop('risk_screen',None)
    p.pop('markout_floor_passed',None)
    rows=[]
    for fold in range(1,6):
        directory=ROOT/'experiments/runs'/p['run']/'folds'/str(fold)
        outcome=json.loads((directory/'outcome.json').read_text())
        d=json.loads((directory/'execution.json').read_text())
        q=d.get('strategy_stats',{}).get('opening_quality')
        if q is None:continue
        start,end=outcome['validation']
        assert q['first_feature_us'] is None or start<=q['first_feature_us']<end
        assert q['last_label_endpoint_us'] is None or start<q['last_label_endpoint_us']<end
        assert all(math.isfinite(x) for x in q['beta'])
        rows.append(dict(fold=fold,**q))
    total={k:sum(d[k] for d in rows) for k in ('matured_matches','matured_lots','missing_mid_matches',
        'unmatured_matches','unmatured_lots','raw_net_tick_lots','take_checks','gated_checks',
        'prequential_matches','model_sse','prior_sse')}
    n=total['prequential_matches']
    total['prequential_model_mse']=total['model_sse']/n if n else None
    total['prequential_prior_mse']=total['prior_sse']/n if n else None
    p['online']={'folds':rows,'total':total}
    if label in ('learn','close'):
        p['economic_screen']=(p['pnl_ratio']>=1.02 and sum(x>0 for x in p['delta'])>=3
            and p['dd_ratio']<=1 and p['metrics']['breach_penalty']<=b['metrics']['breach_penalty'])
learn=r['policies']['learn']
t=learn['online']['total']
r['predictive_screen']=bool(t['prequential_matches'] and t['model_sse']<t['prior_sse'])
r['full_screen']=bool(learn['economic_screen'] and r['predictive_screen']
    and learn['metrics']['pnl']>r['policies']['close']['metrics']['pnl'])
print(json.dumps(r,indent=2,allow_nan=False))
