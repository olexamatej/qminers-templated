"""Continuous R3 train replay of a lane-H strategy, dumping alarms, alarm-driven takes and the 1 s PnL path.

uv run python research/ah150_investigation_20261108/train_log.py <strategy.py> <out.json>
"""
import json, sys
from pathlib import Path
from simulator.main import load_strategy_from_file, MAX_POSITION, MAX_POTENTIAL_POSITION, \
    POSITION_BREACH_PENALTY_PER_SECOND, ORDER_ACCEPT_DELAY_MS
from simulator.simulator import ExchangeSimulator, SimulationConfig
assert ExchangeSimulator.__module__ == 'simulator._engine_native'
params = {}
strat = load_strategy_from_file(sys.argv[1])
cfg = SimulationConfig(max_position=MAX_POSITION, max_potential_position=MAX_POTENTIAL_POSITION,
                       position_breach_penalty_per_second=POSITION_BREACH_PENALTY_PER_SECOND,
                       order_accept_delay_ms=ORDER_ACCEPT_DELAY_MS, show_progress=False)
r = ExchangeSimulator(strategy=strat, config=cfg).run(Path('data/round3_train.csv')).model_dump(mode='json')
Path(sys.argv[2]).write_text(json.dumps({'params': params, 'pnl': r['pnl'], 'penalty': r['breach_penalty'],
    'alarms': getattr(strat, 'hi_log', []), 'takes': getattr(strat, 'hi_takes', [])}))
print(sys.argv[1], params, r['pnl'], r['breach_penalty'], len(getattr(strat, 'hi_log', [])), 'alarms', len(getattr(strat, 'hi_takes', [])), 'takes')
