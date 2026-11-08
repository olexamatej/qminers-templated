"""Run lane-H strategy (sprint/laneH/hi_P.py) on the R3 train prefix and dump its alarm log.

uv run python research/r3_peaks_20261108/scripts/hi_alarms.py <train.csv> <strategy.py> <out.json>
"""
import json, sys
from pathlib import Path
from simulator.main import load_strategy_from_file, MAX_POSITION, MAX_POTENTIAL_POSITION, \
    POSITION_BREACH_PENALTY_PER_SECOND, ORDER_ACCEPT_DELAY_MS
from simulator.simulator import ExchangeSimulator, SimulationConfig

assert ExchangeSimulator.__module__ == 'simulator._engine_native'
strat = load_strategy_from_file(sys.argv[2])
cfg = SimulationConfig(max_position=MAX_POSITION, max_potential_position=MAX_POTENTIAL_POSITION,
                       position_breach_penalty_per_second=POSITION_BREACH_PENALTY_PER_SECOND,
                       order_accept_delay_ms=ORDER_ACCEPT_DELAY_MS)
r = ExchangeSimulator(strategy=strat, config=cfg).run(Path(sys.argv[1])).model_dump(mode='json')
Path(sys.argv[3]).write_text(json.dumps({'pnl': r['pnl'], 'alarms': strat.hi_log}))
print(r['pnl'], len(strat.hi_log), 'alarms')
