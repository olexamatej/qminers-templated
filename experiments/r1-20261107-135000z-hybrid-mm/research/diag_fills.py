"""Run the hybrid strategy on a train window with fill diagnostics; save npz.

    .venv/bin/python .../diag_fills.py WINDOW OUT.npz '{"FAIR_K":0.3}'
"""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from harness import DATA, WINDOWS
from simulator import main as cli
from simulator.simulator import ExchangeSimulator, SimulationConfig

w, out, params = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
strat = cli.load_strategy_from_file(Path(__file__).resolve().parents[1] / 'strategy.py')
for k, v in params.items():
    assert hasattr(strat, k), k
    setattr(strat, k, v)
strat.TRACK_AHEAD = True
strat.diag = []
cfg = SimulationConfig(public_depth=20, max_position=100, max_potential_position=1000,
                       position_breach_penalty_per_second=10_000.0, order_accept_delay_ms=5)
sim = ExchangeSimulator(strategy=strat, config=cfg)
s, e = WINDOWS[w]
res = sim.run(DATA, start_us=s or None, end_us=e)
print(res.pnl, res.traded_volume)
np.savez_compressed(out, fills=np.array(strat.diag, dtype=float))
