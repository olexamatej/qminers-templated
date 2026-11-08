"""Quick local continuous replay of a base.py variant on a train window (native engine).

usage: uv run python experiments/r3-20261108-025000z-over-band/local_run.py '<params json>' [start_s end_s] [--base FILE]
Prints one JSON line: pnl, breach_penalty, fills, traded_volume and the strategy's stats() counters.
Development screen only; the benchmark is the runner's 5-fold expanding WF.
"""
import json
import re
import sys
import tempfile
from pathlib import Path

from simulator.main import (MAX_POSITION, MAX_POTENTIAL_POSITION, ORDER_ACCEPT_DELAY_MS,
                            POSITION_BREACH_PENALTY_PER_SECOND, load_strategy_from_file)
from simulator.simulator import ExchangeSimulator, SimulationConfig

assert ExchangeSimulator.__module__ == 'simulator._engine_native', 'native engine missing; rebuild'
args = sys.argv[1:]
base = Path(__file__).with_name('base.py')
if '--base' in args:
    i = args.index('--base')
    base = Path(args[i + 1])
    del args[i:i + 2]
params = json.loads(args[0]) if args else {}
a, b = (float(args[1]), float(args[2])) if len(args) >= 3 else (0.0, 3600.0)
src = base.read_text()
for k, v in params.items():
    pat = re.compile(rf'^    {k} = .*$', re.M)
    assert len(pat.findall(src)) == 1, f'constant {k} not found exactly once'
    src = pat.sub(f'    {k} = {v!r}', src, count=1)
with tempfile.NamedTemporaryFile('w', suffix='.py', delete=False) as f:
    f.write(src)
strat = load_strategy_from_file(f.name)
cfg = SimulationConfig(max_position=MAX_POSITION, max_potential_position=MAX_POTENTIAL_POSITION,
                       position_breach_penalty_per_second=POSITION_BREACH_PENALTY_PER_SECOND,
                       order_accept_delay_ms=ORDER_ACCEPT_DELAY_MS)
r = ExchangeSimulator(strategy=strat, config=cfg).run(Path('data/round3.csv'), start_us=int(a * 1e6) or None,
                                                       end_us=int(b * 1e6)).model_dump(mode='json')
out = {'params': params, 'window': [a, b], 'pnl': r['pnl'], 'penalty': round(r['breach_penalty'], 1),
       'fills': r['fills'], 'volume': r['traded_volume'], 'stats': strat.stats()}
print(json.dumps(out))
