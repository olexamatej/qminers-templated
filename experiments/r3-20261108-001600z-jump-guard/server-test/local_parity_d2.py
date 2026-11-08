import sys, json
from pathlib import Path
from simulator.main import (load_strategy_from_file, MAX_POSITION, MAX_POTENTIAL_POSITION,
                            POSITION_BREACH_PENALTY_PER_SECOND, ORDER_ACCEPT_DELAY_MS)
from simulator.simulator import ExchangeSimulator, SimulationConfig

SNAP = ('/home/lufy/hackathons/qminers/qminers-templated/experiments/runs/20261108T001856039618Z-d4f7113c7bdf/'
        'source/experiments/r3-20261108-001500z-id-gap-jump/strategy.py')
which = sys.argv[1]
if which == 'baked':
    s = load_strategy_from_file('/tmp/arena-d2/joint6_gap_guard_d2.py')
else:
    s = load_strategy_from_file(SNAP, parameters={'GAP_ON': 1, 'GP_HOLD_US': 100000, 'GP_MIN': 1, 'GP_WIN_US': 30000})
cfg = SimulationConfig(public_depth=20, max_position=MAX_POSITION, max_potential_position=MAX_POTENTIAL_POSITION,
                       position_breach_penalty_per_second=POSITION_BREACH_PENALTY_PER_SECOND,
                       order_accept_delay_ms=ORDER_ACCEPT_DELAY_MS)
r = ExchangeSimulator(strategy=s, config=cfg).run(Path('/tmp/arena-parity/r3_train.csv'))
d = r.model_dump() if hasattr(r, 'model_dump') else vars(r)
print(which, ExchangeSimulator.__module__, json.dumps({k: d[k] for k in d if not isinstance(d[k], (list, dict))}, default=str))
