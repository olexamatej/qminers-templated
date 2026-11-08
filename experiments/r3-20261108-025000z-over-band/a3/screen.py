"""a3 local screen: run a list of param dicts through the native simulator, one process.

usage: uv run python experiments/r3-20261108-025000z-over-band/a3/screen.py <configs.json> [start_s end_s] [--base FILE] [--out file.jsonl]
configs.json = JSON list of {"name": ..., "params": {...}}
Prints one compact line per config and appends full records to --out.
"""
import json
import re
import sys
import tempfile
import time
from pathlib import Path

from simulator.main import (MAX_POSITION, MAX_POTENTIAL_POSITION, ORDER_ACCEPT_DELAY_MS,
                            POSITION_BREACH_PENALTY_PER_SECOND, load_strategy_from_file)
from simulator.simulator import ExchangeSimulator, SimulationConfig

assert ExchangeSimulator.__module__ == 'simulator._engine_native', 'native engine missing; rebuild'

args = sys.argv[1:]
root = Path('experiments/r3-20261108-025000z-over-band')
base = root / 'base.py'
if '--base' in args:
    i = args.index('--base')
    base = Path(args[i + 1])
    del args[i:i + 2]
out = None
if '--out' in args:
    i = args.index('--out')
    out = Path(args[i + 1])
    del args[i:i + 2]
cfgs = json.loads(Path(args[0]).read_text())
a, b = (float(args[1]), float(args[2])) if len(args) >= 3 else (0.0, 3600.0)
src0 = base.read_text()
sim = SimulationConfig(max_position=MAX_POSITION, max_potential_position=MAX_POTENTIAL_POSITION,
                       position_breach_penalty_per_second=POSITION_BREACH_PENALTY_PER_SECOND,
                       order_accept_delay_ms=ORDER_ACCEPT_DELAY_MS)
records = []
for c in cfgs:
    src = src0
    for k, v in c['params'].items():
        pat = re.compile(rf'^    {k} = .*$', re.M)
        assert len(pat.findall(src)) == 1, f"constant {k} not found exactly once"
        src = pat.sub(f'    {k} = {v!r}', src, count=1)
    with tempfile.NamedTemporaryFile('w', suffix='.py', delete=False) as f:
        f.write(src)
        path = f.name
    strat = load_strategy_from_file(path)
    t0 = time.time()
    r = ExchangeSimulator(strategy=strat, config=sim).run(Path('data/round3.csv'), start_us=int(a * 1e6) or None,
                                                          end_us=int(b * 1e6)).model_dump(mode='json')
    st = strat.stats()
    rec = {'name': c.get('name', ''), 'params': c['params'], 'window': [a, b], 'pnl': r['pnl'],
           'penalty': round(r['breach_penalty'], 1), 'fills': r['fills'], 'volume': r['traded_volume'],
           'secs': round(time.time() - t0, 1), 'stats': st}
    records.append(rec)
    print(f"{c.get('name',''):24s} pnl {r['pnl']:>12.1f} pen {rec['penalty']:>9.1f} "
          f"fills {r['fills']:>6} ovr {st['over_episodes']:>5} unw {st['unwinds']:>5} "
          f"inv {st['inventory']:>5} sent {st['sent']:>6} {json.dumps(c['params'])}", flush=True)
    if out:
        with out.open('a') as fh:
            fh.write(json.dumps(rec) + '\n')
