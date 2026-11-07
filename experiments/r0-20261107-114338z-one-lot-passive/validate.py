"""Frozen two-block validation. No parameter fitting and no final access."""
from pathlib import Path
import sys
from harness import run
from observe import observe
p=Path(__file__).resolve().parent
skew=Path('/tmp/qminers-r0-20261107-114338z-passive-inventory-skew/experiments/r0-20261107-114338z-passive-inventory-skew')
window=sys.argv[1]
assert window in ('validation1','validation2')
base=run(p/'split-plan.json',window,p/'no_trade.py',p/'runs')
observe(base);print('no_trade',base,flush=True)
maker=run(p/'split-plan.json',window,p/'strategy.py',p/'runs',baseline=str(base))
observe(maker);print('maker',maker,flush=True)
candidate=run(skew/'split-plan.json',window,skew/'strategy.py',skew/'runs',baseline=str(maker))
observe(candidate);print('skew',candidate,flush=True)
