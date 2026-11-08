"""Parallel parameter sweep over unchanged strategy source with class-constant overrides on a time window.

usage: sweep.py <strategy.py> <data.csv> <configs.json> <out.jsonl> --start-us N --end-us N [--workers N]

configs.json: list of {"name": str, "params": {CONST: value}}. One cold-start continuous account per config.
Output: one JSON line per config with SimulationResult fields, runtime and 600 s block PnLs (absolute-time blocks).
Run with the repository environment so the native engine is used (asserted).
"""
import argparse
import hashlib
import json
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

BLOCK_US = 600_000_000


def run_one(strat_path, data_path, cfg, start_us, end_us):
    from simulator.main import (MAX_POSITION, MAX_POTENTIAL_POSITION, ORDER_ACCEPT_DELAY_MS,
                                POSITION_BREACH_PENALTY_PER_SECOND, load_strategy_from_file)
    from simulator.simulator import ExchangeSimulator, SimulationConfig
    assert ExchangeSimulator.__module__ == 'simulator._engine_native', ExchangeSimulator.__module__
    s = load_strategy_from_file(strat_path)
    for k, v in cfg['params'].items():
        if not hasattr(type(s), k):
            raise KeyError(k)
        setattr(s, k, v)
    sim = ExchangeSimulator(strategy=s, config=SimulationConfig(
        public_depth=20, max_position=MAX_POSITION, max_potential_position=MAX_POTENTIAL_POSITION,
        position_breach_penalty_per_second=POSITION_BREACH_PENALTY_PER_SECOND,
        order_accept_delay_ms=ORDER_ACCEPT_DELAY_MS))
    t0 = time.time()
    res = sim.run(Path(data_path), start_us=start_us, end_us=end_us)
    pts = sim.pnl_curve(res.pnl)
    # block PnL on absolute 600 s boundaries; the last block ends with the final result (terminal valuation)
    lo = (start_us or 0) // BLOCK_US * BLOCK_US
    hi = end_us or pts[-1][0] + 1
    ends = list(range(lo + BLOCK_US, hi, BLOCK_US))
    cum = []
    j = 0
    for b in ends:
        while j < len(pts) and pts[j][0] < b:
            j += 1
        cum.append(pts[j - 1][1] if j else 0.0)
    cum.append(res.pnl)
    blocks = [round(c - p, 2) for p, c in zip([0.0] + cum[:-1], cum)]
    out = res.model_dump(mode='json')
    out.update(name=cfg['name'], params=cfg['params'], start_us=start_us, end_us=end_us,
               runtime_s=round(time.time() - t0, 1), blocks=blocks,
               stats=s.stats() if hasattr(s, 'stats') else None)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('strategy')
    ap.add_argument('data')
    ap.add_argument('configs')
    ap.add_argument('out')
    ap.add_argument('--start-us', type=int, default=None)
    ap.add_argument('--end-us', type=int, default=None)
    ap.add_argument('--workers', type=int, default=16)
    a = ap.parse_args()
    cfgs = json.loads(Path(a.configs).read_text())
    src_hash = hashlib.sha256(Path(a.strategy).read_bytes()).hexdigest()
    done = set()
    outp = Path(a.out)
    if outp.exists():
        done = {json.loads(line)['name'] for line in outp.read_text().splitlines() if line.strip()}
    todo = [c for c in cfgs if c['name'] not in done]
    with ProcessPoolExecutor(max_workers=a.workers) as ex, outp.open('a') as f:
        futs = {ex.submit(run_one, a.strategy, a.data, c, a.start_us, a.end_us): c for c in todo}
        for fu in as_completed(futs):
            c = futs[fu]
            try:
                r = fu.result()
            except Exception as e:  # keep failures recorded
                r = {'name': c['name'], 'params': c['params'], 'error': repr(e)}
            r['strategy_sha256'] = src_hash
            f.write(json.dumps(r) + '\n')
            f.flush()
            print(r['name'], r.get('pnl'), r.get('blocks'), flush=True)


if __name__ == '__main__':
    main()
