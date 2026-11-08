"""Replay one walk-forward fold window [start, end) of R3 train with full logs (same engine settings as the runner).
usage: fold_replay.py <train.csv> <strategy.py> <start_us> <end_us> <log_dir> [json params]"""
import sys, json
from pathlib import Path
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig
csv, strat, s, e, out = sys.argv[1:6]
params = json.loads(sys.argv[6]) if len(sys.argv) > 6 else {}
out = Path(out); out.mkdir(parents=True, exist_ok=True)
cfg = SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100, max_potential_position=1000,
                       position_breach_penalty_per_second=10000., run_log_path=out / 'run.jsonl',
                       trade_log_path=out / 'trades.csv')
sim = ExchangeSimulator(load_strategy_from_file(strat, parameters=params), cfg)
res = sim.run(Path(csv), start_us=int(s), end_us=int(e))
d = res.model_dump() if hasattr(res, 'model_dump') else dict(res)
curve = sim.pnl_curve(d['pnl']) if hasattr(sim, 'pnl_curve') else []
(out / 'result.json').write_text(json.dumps(d, default=str, indent=1))
(out / 'pnl.json').write_text(json.dumps(curve))
print(out.name, d['pnl'], d.get('breach_penalty'))
