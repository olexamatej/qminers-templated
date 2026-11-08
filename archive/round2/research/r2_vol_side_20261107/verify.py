"""Bounded VOL_SIDE verification; exactly one F2 replay, no WF search."""
import ast
import hashlib
import json
import sys
from pathlib import Path
from types import SimpleNamespace
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig

L = Path('/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first')
HERE = Path(__file__).resolve().parent
REL = Path('experiments/r2-20261107-193000z-information-first/variants/tsl0_vol21.py')
RUN = L / 'experiments/runs/20261107T200914760734Z-bfdb92a2692a'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
base = (L / REL).read_text()
assert (RUN / 'source' / REL).read_text() == base
request = json.loads((RUN / 'request.json').read_text())
assert request['candidate']['source_sha256'][str(REL)] == sha(L / REL)
assert sha(L / 'data/round2.csv') == '88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'
checks = []
for name, side in [('inc', 1), ('red', 2)]:
    source = (HERE / f'tsl0_vol21_{name}.py').read_text()
    # Execute the actual production widening block as a small side-selection function.
    tree = ast.parse(source)
    block = next(n for n in ast.walk(tree) if isinstance(n, ast.If) and ast.unparse(n.test) == 'self.vsum > self.VOL_HI + 1e-09')
    fn = ast.parse('def select(self):\n    eb = es = 0.0\n    return eb, es\n')
    fn.body[0].body[1:1] = [block]
    ns = {}
    exec(compile(ast.fix_missing_locations(fn), '<actual-vol-block>', 'exec'), ns)
    for mode in (0, 1, 2):
        for inv in (-100, -1, 0, 1, 100):
            for vol in (21., 22.):
                buy = mode == 0 or (mode == 1 and inv >= 0) or (mode == 2 and inv < 0)
                sell = mode == 0 or (mode == 1 and inv <= 0) or (mode == 2 and inv > 0)
                expected = (float(buy), float(sell)) if vol > 21 else (0., 0.)
                got = ns['select'](SimpleNamespace(VOL_SIDE=mode, inv=inv, vsum=vol, VOL_HI=21., VOL_EDGE=1.))
                assert got == expected, (name, mode, inv, vol, got, expected)
                checks.append([name, mode, inv, vol, list(got)])
    # Undo only the flag and conditional block, proving there are no other edits.
    restored = source.replace(f'    VOL_SIDE = {side}              # 0: both (baseline); 1: inventory-increasing; 2: inventory-reducing\n', '')
    start = restored.index('                if self.VOL_SIDE == 0')
    end = restored.index('        ub = us = 0.0', start)
    restored = restored[:start] + '                eb += self.VOL_EDGE\n                es += self.VOL_EDGE\n' + restored[end:]
    assert restored == base

assert ExchangeSimulator.__module__ == 'simulator._engine_native'
strategy = load_strategy_from_file(str(HERE / 'tsl0_vol21_inc.py'))
strategy.VOL_SIDE = 0
cfg = SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100,
                       max_potential_position=1000, position_breach_penalty_per_second=10000.)
prior = json.loads((RUN / 'outcome.json').read_text())
assert cfg.model_dump(mode='json') == prior['execution_config']
fold = prior['folds'][1]
assert fold['validation'] == [1800000032, 2250000024]
if '--check-saved-result' in sys.argv:
    result = json.loads((HERE / 'replay-result.json').read_text())
else:
    result = ExchangeSimulator(strategy, cfg).run(L / 'data/round2.csv', start_us=1800000032, end_us=2250000024).model_dump(mode='json')
    (HERE / 'replay-result.json').write_text(json.dumps(result, indent=2) + '\n')
assert result == {k: fold['metrics'][k] for k in result}, (result, fold['metrics'])
output = {'attribution': {'member': 'Dominik Huml', 'model': 'gpt-6.1-sol', 'effort': 'low'},
          'baseline_path': str(L / REL), 'baseline_sha256': sha(L / REL),
          'baseline_run': RUN.name, 'data_sha256': sha(L / 'data/round2.csv'),
          'variant_sha256': {name: sha(HERE / f'tsl0_vol21_{name}.py') for name in ('inc','red')},
          'backend': ExchangeSimulator.__module__, 'window_us': fold['validation'],
          'config': cfg.model_dump(mode='json'), 'replays': 1, 'vol_side_replayed': 0,
          'all_metrics_exact_parity': True, 'result': result,
          'synthetic_checks': len(checks), 'synthetic_results': checks,
          'diff_only_flag_and_condition': True}
(HERE / 'verification.json').write_text(json.dumps(output, indent=2) + '\n')
print(json.dumps({k: v for k,v in output.items() if k != 'synthetic_results'}, indent=2))
