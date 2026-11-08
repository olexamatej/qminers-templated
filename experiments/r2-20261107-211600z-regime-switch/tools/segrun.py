"""Run strategy configurations over a segment suite (one cold-start account per segment, market prefix replay).

usage: segrun.py <strategy.py> <data.csv> <segments.json> <configs.json> <out.jsonl>
                 [--kinds volatile,fine] [--workers N] [--full]

configs.json: list of {"name": str, "params": {CONST: value}} (class-constant overrides) — or a single dict.
--full additionally runs each config as one continuous account over the whole tape (segment name 'FULL').
One JSON line per (config, segment); a per-config summary (sum over each kind) is printed at the end.
Standard CLI risk settings; native engine asserted unless QMINERS_PYTHON=1 (explicit reference parity run).
"""
import argparse
import hashlib
import json
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path


def run_one(strat_path, data_path, cfg, seg):
    from simulator.main import (MAX_POSITION, MAX_POTENTIAL_POSITION, ORDER_ACCEPT_DELAY_MS,
                                POSITION_BREACH_PENALTY_PER_SECOND, load_strategy_from_file)
    from simulator.simulator import ExchangeSimulator, SimulationConfig
    import os
    if os.environ.get('QMINERS_PYTHON') != '1':  # reference parity runs set QMINERS_PYTHON=1 explicitly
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
    res = sim.run(Path(data_path), start_us=seg.get('start_us'), end_us=seg.get('end_us'))
    r = res.model_dump(mode='json')
    keep = {k: r.get(k) for k in ('pnl', 'breach_penalty', 'fills', 'traded_volume', 'final_inventory', 'max_drawdown',
                                  'cash', 'inventory', 'events') if k in r}
    keep.update(config=cfg['name'], params=cfg['params'], segment=seg['name'], kind=seg['kind'],
                start_us=seg.get('start_us'), end_us=seg.get('end_us'), runtime_s=round(time.time() - t0, 2),
                stats=s.stats() if hasattr(s, 'stats') else None)
    return keep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('strategy')
    ap.add_argument('data')
    ap.add_argument('segments')
    ap.add_argument('configs')
    ap.add_argument('out')
    ap.add_argument('--kinds', default='volatile,fine')
    ap.add_argument('--workers', type=int, default=18)
    ap.add_argument('--full', action='store_true')
    a = ap.parse_args()
    kinds = set(a.kinds.split(',')) if a.kinds else set()
    segs = [s for s in json.loads(Path(a.segments).read_text())['segments'] if s['kind'] in kinds]
    if a.full:
        segs.append({'name': 'FULL', 'kind': 'full', 'start_us': None, 'end_us': None})
    cfgs = json.loads(Path(a.configs).read_text())
    if isinstance(cfgs, dict):
        cfgs = [cfgs]
    src_hash = hashlib.sha256(Path(a.strategy).read_bytes()).hexdigest()
    outp = Path(a.out)
    done = set()
    if outp.exists():
        for line in outp.read_text().splitlines():
            if line.strip():
                j = json.loads(line)
                if 'error' not in j:
                    done.add((j['config'], j['segment']))
    tasks = [(c, s) for c in cfgs for s in segs if (c['name'], s['name']) not in done]
    # longest first: FULL runs and late segments (long prefix replay) dominate
    tasks.sort(key=lambda cs: (cs[1]['kind'] != 'full', -(cs[1]['start_us'] or 0)))
    with ProcessPoolExecutor(max_workers=a.workers) as ex, outp.open('a') as f:
        futs = {ex.submit(run_one, a.strategy, a.data, c, s): (c, s) for c, s in tasks}
        for fu in as_completed(futs):
            c, s = futs[fu]
            try:
                r = fu.result()
            except Exception as e:  # failures stay recorded
                r = {'config': c['name'], 'params': c['params'], 'segment': s['name'], 'kind': s['kind'],
                     'error': repr(e)}
            r['strategy_sha256'] = src_hash
            f.write(json.dumps(r) + '\n')
            f.flush()
    summarize(outp, [c['name'] for c in cfgs])


def summarize(outp, names=None):
    agg = defaultdict(lambda: defaultdict(float))
    cnt = defaultdict(lambda: defaultdict(int))
    for line in Path(outp).read_text().splitlines():
        j = json.loads(line)
        if names and j['config'] not in names:
            continue
        if 'error' in j:
            cnt[j['config']]['errors'] += 1
            continue
        agg[j['config']][j['kind']] += j['pnl']
        agg[j['config']][j['kind'] + '_pen'] += j.get('breach_penalty') or 0
        cnt[j['config']][j['kind']] += 1
    for name in (names or sorted(agg)):
        g = agg[name]
        print(f"{name:40s} vol {g.get('volatile', 0):10.0f} ({cnt[name]['volatile']})  "
              f"fine {g.get('fine', 0):10.0f} ({cnt[name]['fine']})  "
              f"sum {g.get('volatile', 0) + g.get('fine', 0):10.0f}  full {g.get('full', float('nan')):10.0f}  "
              f"pen {g.get('volatile_pen', 0) + g.get('fine_pen', 0):6.0f}  err {cnt[name]['errors']}")


if __name__ == '__main__':
    main()
