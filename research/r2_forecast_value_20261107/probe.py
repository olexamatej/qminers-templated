"""Probe exact frozen strategy snapshots using the independently built runtime."""
import json
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE/'runtime'))
from simulator.simulator import ExchangeSimulator
from simulator.strategy import BaseStrategy
assert ExchangeSimulator.__module__ == 'simulator._engine_native'
lead = Path('/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/experiments/runs')
ids = ['20261107T193230405380Z-56e89ae94031', '20261107T195721509522Z-23b03c962304',
       '20261107T195721517284Z-aca7ee7d5ea0']
rows = []
for name, identifier in zip(['hb5','zero','noskew'], ids):
    directory = lead/identifier
    request = json.loads((directory/'request.json').read_text())
    path = directory/'source'/request['candidate']['strategy']
    ns = runpy.run_path(str(path))
    cls = next(v for v in ns.values() if isinstance(v, type) and v is not BaseStrategy
               and issubclass(v, BaseStrategy))
    strategy = cls()
    values = [strategy._features(1000000+i*100000, 100+i, 101+i, 100+i*20, 80,
                                300, 150, 3, 4, [])[0] for i in range(10)]
    rows.append({'variant': name, 'run': identifier, 'predictions': values,
                 'fair_k': strategy.FAIR_K, 'fair_k_s2': strategy.FAIR_K_S2,
                 'take_th': strategy.TAKE_TH, 'entry_u': strategy.ENTRY_U})
assert rows[1]['predictions'] == [0.0]*10
assert rows[0]['predictions'] == rows[2]['predictions']
assert all(v != 0 for v in rows[0]['predictions'])
assert rows[2]['fair_k'] == rows[2]['fair_k_s2'] == 0
assert all(row['take_th'] == .85 and row['entry_u'] == -.2 for row in rows)
(HERE/'frozen_probe.json').write_text(json.dumps(rows, indent=2)+'\n')
print('PASS: native; zero 10/10; matched noskew forecasts 10/10; TAKE/ENTRY unchanged')
