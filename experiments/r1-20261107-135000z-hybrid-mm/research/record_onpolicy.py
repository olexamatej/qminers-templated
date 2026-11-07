"""Record the features the strategy actually sees (on-policy book) on fold k, using LOFO coefficients.

    .venv/bin/python .../record_onpolicy.py K OUT.npz '{"FAIR_K":0.45,...}'
"""
import json, sys
from array import array
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from harness import DATA, WINDOWS
from simulator import main as cli
from simulator.simulator import ExchangeSimulator, SimulationConfig
k, out, params = int(sys.argv[1]), sys.argv[2], json.loads(sys.argv[3])
R = Path(__file__).resolve().parent
cv = json.load(open(R / 'cv' / f'coef_cv_f{k}.json'))
strat = cli.load_strategy_from_file(R.parent / 'strategy.py')
params.update(COEF=cv['coef'], INTERCEPT=cv['intercept'])
for key, v in params.items():
    assert hasattr(strat, key), key
    setattr(strat, key, v)
strat.rec = (array('q'), array('d'), array('q'), array('d'))
cfg = SimulationConfig(public_depth=20, max_position=100, max_potential_position=1000,
                       position_breach_penalty_per_second=10_000.0, order_accept_delay_ms=5)
sim = ExchangeSimulator(strategy=strat, config=cfg)
s, e = WINDOWS[f'f{k}']
res = sim.run(DATA, start_us=s or None, end_us=e)
rt, rm, ri, rx = strat.rec
np.savez_compressed(out, ts=np.frombuffer(rt, dtype=np.int64), mid=np.frombuffer(rm), idx=np.frombuffer(ri, dtype=np.int64),
                    x=np.frombuffer(rx).reshape(-1, 25))
print(k, res.pnl, len(rt), len(ri))
