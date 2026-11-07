"""Diagnostic refit replay without logs: PnL of <strategy.py> on WF fold <k> with hb25-ols-v1 refit coefficients."""
import json, sys
from pathlib import Path
LEAD = Path('/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first')
sys.path.insert(0, str(LEAD / 'research/r2_information_first_20261107'))
from instrument import config, FOLDS, TRAIN_END
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator

path, k = sys.argv[1], int(sys.argv[2])
assert ExchangeSimulator.__module__ == 'simulator._engine_native'
fit = json.loads((LEAD / 'experiments/runs/20261107T183344112005Z-a7af836057c5/folds' / str(k) / 'fit.json').read_text())
lo, hi = FOLDS[k - 1]; assert hi <= TRAIN_END
s = load_strategy_from_file(path); s.COEF = tuple(fit['coef']); s.INTERCEPT = fit['intercept']
r = ExchangeSimulator(s, config()).run(LEAD / 'data/round2.csv', start_us=lo, end_us=hi)
print(json.dumps({'strategy': Path(path).stem, 'fold': k, 'pnl': r.model_dump()['pnl'] if 'pnl' in r.model_dump() else r.model_dump()}))
