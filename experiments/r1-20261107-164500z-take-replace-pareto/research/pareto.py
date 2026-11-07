"""Pareto sweep for take-replace G: in-process native backtests, no logs, resumable JSONL.

usage:
  python pareto.py --cfgs CFGS.json --scen r1c,old_check [--workers 2] [--out results.jsonl] [--dry]

CFGS.json: {"label": {"strategy": "gstress"|"g"|"hb2f", "params": {...}}, ...}
Scenarios (cold start per window; book rebuilt from the tape prefix without callbacks):
  r1a/r1b/r1c        Round 1 362e8208 train [0,2400) [2400,4800) [4800,7200) s
  old_train/old_val/old_check   dd4e00 registered splits
  pm13_X / pm16_X    take decision uses pred x1.3 / x1.6 (TAKE_PRED_MULT), Round 1 window X
  lat10_X            10 ms order latency, Round 1 window X
  flow2_X            flow sums x2 before tanh (FLOW_MULT 2), Round 1 window X
Settings: public_depth 20, latency 5 ms unless lat10, max_position 100, max_potential 1000,
penalty 10 000/s, no fees (engine has none).
Each finished job is appended to --out immediately; jobs whose key already exists are skipped.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from multiprocessing import get_context
from pathlib import Path

os.environ.setdefault('OMP_NUM_THREADS', '1')
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))

S = 1_000_000
R1 = '362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940'
OLD = 'dd4e00e281abe50c9a19e16c147ccbc0b5b69835fee567f00136402ef1e01d08'
STRATS = {
    'gstress': HERE / 'gstress.py',
    'g': ROOT / 'experiments/r1-20261107-151500z-take-replace/strategy.py',
    'hb2f': ROOT / 'experiments/r1-20261107-151500z-take-replace/baseline_hb2_fairk.py',
    'gcalm': HERE.parent / 'strategy_gcalm.py',
}
R1W = {'a': (0, 2400 * S), 'b': (2400 * S, 4800 * S), 'c': (4800 * S, 7200 * S)}
OLDW = {'old_train': (0, 2874961923), 'old_val': (2874961923, 4312429164),
        'old_check': (4312429164, 5749896406)}


def scenario(name: str):
    """-> (dataset hash, start_us, end_us, latency_ms, extra params)"""
    if name in OLDW:
        s, e = OLDW[name]
        return OLD, s, e, 5.0, {}
    if name.startswith('r1'):
        s, e = R1W[name[2:]]
        return R1, s, e, 5.0, {}
    kind, w = name.split('_')
    s, e = R1W[w]
    if kind == 'pm13':
        return R1, s, e, 5.0, {'TAKE_PRED_MULT': 1.3}
    if kind == 'pm16':
        return R1, s, e, 5.0, {'TAKE_PRED_MULT': 1.6}
    if kind == 'lat10':
        return R1, s, e, 10.0, {}
    if kind == 'flow2':
        return R1, s, e, 5.0, {'FLOW_MULT': 2.0}
    raise KeyError(name)


def job_key(strategy: str, params: dict, scen: str) -> str:
    return json.dumps([strategy, dict(sorted(params.items())), scen], sort_keys=True)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_job(job: dict) -> dict:
    from simulator import main as cli
    from simulator.simulator import ExchangeSimulator, SimulationConfig

    t0 = time.time()
    out = dict(job)
    try:
        ds, start_us, end_us, lat, extra = scenario(job['scen'])
        path = STRATS[job['strategy']]
        strat = cli.load_strategy_from_file(path)
        params = dict(job['params'])
        params.update(extra)
        for k, v in params.items():
            if not hasattr(strat, k):
                raise AttributeError(f'unknown parameter {k}')
            setattr(strat, k, v)
        cfg = SimulationConfig(
            public_depth=20,
            max_position=cli.MAX_POSITION,
            max_potential_position=cli.MAX_POTENTIAL_POSITION,
            position_breach_penalty_per_second=cli.POSITION_BREACH_PENALTY_PER_SECOND,
            order_accept_delay_ms=lat,
        )
        sim = ExchangeSimulator(strategy=strat, config=cfg)
        out['engine'] = type(sim).__module__
        if out['engine'] != 'simulator._engine_native':
            raise RuntimeError(f"python fallback engine {out['engine']}")
        res = sim.run(ROOT / 'data' / 'snapshots' / f'{ds}.csv',
                      start_us=start_us if start_us > 0 else None, end_us=end_us)
        r = res.model_dump(mode='json')
        st = strat.stats() if hasattr(strat, 'stats') else {}
        out.update({
            'dataset': ds, 'start_us': start_us, 'end_us': end_us, 'latency_ms': lat,
            'effective_params': params, 'strategy_sha256': sha(path),
            'pnl': r['pnl'], 'cash': r['cash'], 'inventory': r['inventory'],
            'breach_penalty': r['breach_penalty'], 'fills': r['fills'],
            'traded_volume': r['traded_volume'],
            'abs_inventory_q95': r.get('abs_inventory_q95'),
            'takes': st.get('takes', 0), 'take_vol': st.get('take_vol', 0),
            'unwinds': st.get('unwinds', 0),
            'sim_settings': {'public_depth': 20, 'latency_ms': lat, 'max_position': cli.MAX_POSITION,
                             'max_potential_position': cli.MAX_POTENTIAL_POSITION,
                             'penalty_per_s': cli.POSITION_BREACH_PENALTY_PER_SECOND, 'fees': 0},
        })
    except Exception as exc:  # never raise from a worker
        import traceback
        out['error'] = f'{type(exc).__name__}: {exc}\n{traceback.format_exc()[-1500:]}'
    out['runtime_s'] = round(time.time() - t0, 1)
    out['finished_utc'] = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--cfgs', required=True)
    ap.add_argument('--scen', required=True)
    ap.add_argument('--workers', type=int, default=2)
    ap.add_argument('--out', default=str(HERE / 'results.jsonl'))
    ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()
    cfgs = json.loads(Path(a.cfgs).read_text()) if Path(a.cfgs).exists() else json.loads(a.cfgs)
    done = set()
    if Path(a.out).exists():
        for line in open(a.out):
            r = json.loads(line)
            if 'error' not in r:
                done.add(job_key(r['strategy'], r['params'], r['scen']))
    jobs = []
    for sc in a.scen.split(','):  # scenario-major: cheap scenarios listed first finish first
        for label, c in cfgs.items():
            j = {'label': label, 'strategy': c.get('strategy', 'gstress'), 'params': c.get('params', {}),
                 'scen': sc}
            if job_key(j['strategy'], j['params'], sc) not in done:
                jobs.append(j)
    print(f'{len(jobs)} jobs to run, workers={a.workers}', flush=True)
    if a.dry or not jobs:
        for j in jobs:
            print(' ', j['label'], j['scen'])
        return
    t0 = time.time()
    ctx = get_context('fork')
    with ctx.Pool(processes=max(1, min(a.workers, len(jobs)))) as pool, open(a.out, 'a') as fh:
        for r in pool.imap_unordered(run_job, jobs):
            fh.write(json.dumps(r) + '\n')
            fh.flush()
            if 'error' in r:
                print('ERROR', r['label'], r['scen'], r['error'][:400], flush=True)
            else:
                share = r['take_vol'] / r['traded_volume'] if r['traded_volume'] else 0.0
                print(f"{r['label']:<22} {r['scen']:<10} pnl={r['pnl']:>10.2f} pen={r['breach_penalty']:>7.1f} "
                      f"takes={r['takes']:>5} tvol={r['take_vol']:>7} share={share:.3f} vol={r['traded_volume']:>7} "
                      f"t={r['runtime_s']}s", flush=True)
    print('elapsed', round(time.time() - t0), 's', flush=True)


if __name__ == '__main__':
    main()
