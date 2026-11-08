"""Apply the preregistered quote-role screen to saved train-only runs."""
from importlib import import_module
import json
import sys

prior=import_module('experiments.r3-20261108-012300z-inventory-release.summarize')
r=prior.main(sys.argv[1:],labels=('baseline','disabled','enabled','never'))
b=r['policies']['baseline']
for name in ('enabled','never'):
    p=r['policies'][name]
    p['risk_screen']=(p['pnl_ratio']>=.98 and p['dd_ratio']<=.8
        and p['metrics']['breach_penalty']<=b['metrics']['breach_penalty']
        and p['markout_floor_passed']
        and all(x>=.9*y for x,y in zip(p['folds'],b['folds'])))
print(json.dumps(r,indent=2,allow_nan=False))
