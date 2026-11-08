"""Replay one strategy on [start,end) s of data/round3.csv (warm book) and dump totals + 1 s PnL curve. Run from a checkout root."""
import json, sys
from pathlib import Path
from simulator.main import load_strategy_from_file, MAX_POSITION, MAX_POTENTIAL_POSITION, POSITION_BREACH_PENALTY_PER_SECOND, ORDER_ACCEPT_DELAY_MS
from simulator.simulator import ExchangeSimulator, SimulationConfig
assert ExchangeSimulator.__module__ == 'simulator._engine_native', ExchangeSimulator.__module__
path, a, b, out = sys.argv[1], int(float(sys.argv[2]) * 1e6), int(float(sys.argv[3]) * 1e6), sys.argv[4]
cfg = SimulationConfig(public_depth=20, max_position=MAX_POSITION, max_potential_position=MAX_POTENTIAL_POSITION,
                       position_breach_penalty_per_second=POSITION_BREACH_PENALTY_PER_SECOND,
                       order_accept_delay_ms=ORDER_ACCEPT_DELAY_MS, show_progress=False)
sim = ExchangeSimulator(strategy=load_strategy_from_file(path), config=cfg)
r = sim.run(Path('data/round3.csv'), start_us=a or None, end_us=b).model_dump(mode='json')
curve = sim.pnl_curve(r['pnl'])
Path(out).write_text(json.dumps({'strategy': path, 'start_s': a / 1e6, 'end_s': b / 1e6, 'result': r, 'curve': curve}))
print(path, a / 1e6, b / 1e6, r['pnl'], len(curve))
