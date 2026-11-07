"""Count shock-guard activations per walk-forward fold on the Round 2 train folds (diagnostic only).

usage: shock_count.py <strategy.py> <data.csv> <request.json> [SG_K=V ...]  # params via class-constant override
"""
import json
import sys
from pathlib import Path

from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig

assert ExchangeSimulator.__module__ == 'simulator._engine_native'
strat, data, request = sys.argv[1:4]
params = {}
for kv in sys.argv[4:]:
    k, v = kv.split('=', 1)
    params[k] = float(v) if ('.' in v or 'e' in v.lower()) else int(v)
plan = json.loads(open(request).read())['evaluation']['folds']
for f in plan:
    s = load_strategy_from_file(strat)
    for k, v in params.items():
        setattr(s, k, v)
    sim = ExchangeSimulator(s, SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100,
                                                max_potential_position=1000, position_breach_penalty_per_second=10000.))
    r = sim.run(Path(data), start_us=f['validation'][0], end_us=f['validation'][1]).model_dump(mode='json')
    st = s.stats()
    span = (f['validation'][1] - f['validation'][0]) / 1e6
    print(f"fold {f['fold']}: pnl={r['pnl']:.0f} span={span:.0f}s shocks={st['shocks']} "
          f"(mid={st['shock_mid']} sweep={st['shock_sweep']}) per_min={st['shocks']/span*60:.1f} "
          f"gate_activations={st.get('gate_activations')} fills={r['fills']} inv={r['inventory']} pen={r['breach_penalty']:.0f}")
