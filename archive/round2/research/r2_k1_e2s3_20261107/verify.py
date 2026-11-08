"""Bounded F2 reproduction and edge-selection checks; never runs walk-forward."""
import ast
import difflib
import hashlib
import json
import time
from pathlib import Path

from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig

LEAD = Path('/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first')
OUT = Path(__file__).resolve().parent
BASE = LEAD / 'experiments/r2-20261107-193000z-information-first/variants/tsl0_noimp_noflip.py'
CANDIDATE = OUT / 'k1_e2s3.py'
FIT = LEAD / 'experiments/runs/20261107T183344112005Z-a7af836057c5/folds/2/fit.json'
DATA = LEAD / 'data/round2.csv'

def sha(path):
    return hashlib.file_digest(path.open('rb'), 'sha256').hexdigest()

assert ExchangeSimulator.__module__ == 'simulator._engine_native'
assert sha(DATA) == '88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'
source = CANDIDATE.read_text()
original = BASE.read_text()
expected = original.replace('    EDGE2 = 0.5\n', '    EDGE2 = 0.5\n    EDGE2_S3 = 1.5            # spread >= 3 edge override (None/0 = off)\n', 1).replace('        edge = self.EDGE if spread == 1 else self.EDGE2', '        edge = self.EDGE if spread == 1 else (self.EDGE2_S3 if spread >= 3 and self.EDGE2_S3 else self.EDGE2)', 1)
assert source == expected
(OUT / 'strategy.diff').write_text(''.join(difflib.unified_diff(original.splitlines(True), source.splitlines(True), fromfile='tsl0_noimp_noflip.py', tofile='k1_e2s3.py')))
# Execute the actual edge assignment extracted from the strategy, with its real constants.
assignment = next(n for n in ast.walk(ast.parse(source)) if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'edge' for t in n.targets))
code = compile(ast.Expression(assignment.value), str(CANDIDATE), 'eval')
s = load_strategy_from_file(CANDIDATE)
unit = []
for flag in (None, 0, 1.5, 2.0):
    s.EDGE2_S3 = flag
    for spread in (1, 2, 3, 5):
        value = eval(code, {'self': s, 'spread': spread})
        assert value == (s.EDGE if spread == 1 else (flag if flag and spread >= 3 else 0.5))
        unit.append({'flag': flag, 'spread': spread, 'edge': value})
fit = json.loads(FIT.read_text())
results = {}
for name, path, flag in [('baseline', BASE, None), ('disabled_none', CANDIDATE, None), ('disabled_zero', CANDIDATE, 0)]:
    strategy = load_strategy_from_file(path)
    strategy.COEF = tuple(fit['coef'])
    strategy.INTERCEPT = fit['intercept']
    if name != 'baseline':
        strategy.EDGE2_S3 = flag
    cfg = SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100, max_potential_position=1000, position_breach_penalty_per_second=10000.)
    start = time.monotonic()
    result = ExchangeSimulator(strategy, cfg).run(DATA, start_us=1800000032, end_us=2250000024).model_dump(mode='json')
    results[name] = result
    print(json.dumps({'name': name, 'seconds': time.monotonic() - start, 'result': result}), flush=True)
historical_path = LEAD / 'experiments/runs/20261107T203857195521Z-9384d1d9921f/folds/2/result.json'
historical = json.loads(historical_path.read_text())
assert results['baseline'] == historical, (results, historical)
for name in ('disabled_none', 'disabled_zero'):
    assert results[name] == results['baseline'], (name, results)
evidence = {'attribution': {'member': 'Dominik Huml', 'model': 'gpt-6.1-sol', 'effort': 'low'}, 'backend': ExchangeSimulator.__module__, 'window_us': [1800000032,2250000024], 'hashes': {str(p): sha(p) for p in (BASE,CANDIDATE,FIT,DATA)}, 'unit_checks': unit, 'results': results, 'exact_result_parity': True, 'walk_forward_run': False, 'requested_reference_pnl': 662.0, 'observed_reference_pnl': results['baseline']['pnl'], 'historical_reference': str(historical_path), 'historical_reference_sha256': sha(historical_path)}
(OUT / 'verification.json').write_text(json.dumps(evidence, indent=2) + '\n')
print('PASS: 16 edge checks, exact full-result parity for None and 0, baseline PnL 661.79 (matches historical result; requested 662.00 differs by 0.21)', flush=True)
