"""Reuse the release screen's saved-run checks for the quote-support controls."""
from importlib import import_module
import json
import sys

prior = import_module('experiments.r3-20261108-012300z-inventory-release.summarize')
report = prior.main(sys.argv[1:], labels=('baseline', 'disabled', 'supported', 'never'))
baseline = report['policies']['baseline']
for name in ('supported','never'):
    row = report['policies'][name]
    row['risk_screen'] = (row['pnl_ratio'] >= .98 and row['dd_ratio'] <= .8
        and row['metrics']['breach_penalty'] <= baseline['metrics']['breach_penalty']
        and row['markout_floor_passed']
        and all(a >= .9*b for a,b in zip(row['folds'],baseline['folds'])))
print(json.dumps(report,indent=2,allow_nan=False))
