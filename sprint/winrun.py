"""Replay one strategy on a [start,end) window of data/round3.csv with a warm book. Usage: winrun.py <strategy.py> <start_s> <end_s>"""
import json, sys
from pathlib import Path
from simulator.main import load_strategy_from_file, MAX_POSITION, MAX_POTENTIAL_POSITION, POSITION_BREACH_PENALTY_PER_SECOND, ORDER_ACCEPT_DELAY_MS
from simulator.simulator import ExchangeSimulator, SimulationConfig
assert ExchangeSimulator.__module__ == 'simulator._engine_native'
path, a, b = sys.argv[1], int(float(sys.argv[2]) * 1e6), int(float(sys.argv[3]) * 1e6)
cfg = SimulationConfig(max_position=MAX_POSITION, max_potential_position=MAX_POTENTIAL_POSITION,
                       position_breach_penalty_per_second=POSITION_BREACH_PENALTY_PER_SECOND,
                       order_accept_delay_ms=ORDER_ACCEPT_DELAY_MS)
sim = ExchangeSimulator(strategy=load_strategy_from_file(path), config=cfg)
r = sim.run(Path('data/round3.csv'), start_us=a or None, end_us=b).model_dump(mode='json')
print(json.dumps({'strategy': path, 'start_s': a / 1e6, 'end_s': b / 1e6, 'result': r}))
