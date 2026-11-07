"""Run one window with the queue-value strategy and print result + strategy counters. usage: one.py <strategy.py> <data.csv> <start> <end> [k=v ...]"""
import json
import sys
from pathlib import Path

from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig

assert ExchangeSimulator.__module__ == 'simulator._engine_native'
sp, data, start, end = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
st = load_strategy_from_file(sp)
for kv in sys.argv[5:]:
    k, v = kv.split('=', 1)
    setattr(st, k, type(getattr(type(st), k).__get__(None, object) if False else getattr(st, k).__class__(v) if False else float(v)) if '.' in v else int(v) if v.lstrip('-').isdigit() else float(v))
cfg = SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100,
                       max_potential_position=1000, position_breach_penalty_per_second=10000.)
eng = ExchangeSimulator(st, cfg)
res = eng.run(Path(data), start_us=start, end_us=end)
print(json.dumps(res.model_dump(mode='json')))
print(json.dumps(st.stats()))
