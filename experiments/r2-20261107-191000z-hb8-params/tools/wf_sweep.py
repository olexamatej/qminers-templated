"""Walk-forward parameter sweep equivalent to `experiment.py run --fit fixed` for constructor-param candidates.

Reads the exact fold windows from a completed runner request.json, then replays every (config, fold) as a fresh
cold-start strategy/account with the runner's engine settings: SimulationConfig(public_depth=20, latency 5 ms,
max_position 100, max_potential_position 1000, penalty 10000/s), market-only prefix book replay via start_us.
Uses the already-built native engine (asserted); writes only JSON lines, so it needs no per-run native rebuild.
Parity against runner records must be checked before use (see README).

usage: wf_sweep.py <runner request.json> <strategy.py> <data.csv> <configs.json> <out.jsonl> [--workers N]
configs.json: list of {"name": str, "params": {constructor kwarg: value}}
"""
import argparse
import hashlib
import json
import random
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path


def run_fold(strategy_path, data_path, params, seed, window, setattr_mode=False):
    import numpy as np
    from simulator.main import load_strategy_from_file
    from simulator.simulator import ExchangeSimulator, SimulationConfig
    assert ExchangeSimulator.__module__ == 'simulator._engine_native', ExchangeSimulator.__module__
    random.seed(seed)
    np.random.seed(seed % 2**32)
    if setattr_mode:  # no-arg constructor, then override existing class constants on the instance
        strategy = load_strategy_from_file(strategy_path)
        for k, v in params.items():
            if not hasattr(type(strategy), k):
                raise KeyError(k)
            setattr(strategy, k, v)
    else:
        strategy = load_strategy_from_file(strategy_path, parameters=params)
    config = SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100,
                              max_potential_position=1000, position_breach_penalty_per_second=10000.)
    engine = ExchangeSimulator(strategy, config)
    result = engine.run(Path(data_path), start_us=window[0], end_us=window[1])
    peak = dd = 0.
    for _, pnl in engine.pnl_curve(result.pnl):
        peak = max(peak, pnl)
        dd = max(dd, peak - pnl)
    return {**result.model_dump(mode='json'), 'drawdown_sampled': dd}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('request')
    ap.add_argument('strategy')
    ap.add_argument('data')
    ap.add_argument('configs')
    ap.add_argument('out')
    ap.add_argument('--workers', type=int, default=16)
    ap.add_argument('--setattr', action='store_true', help='override class constants after a no-arg constructor')
    a = ap.parse_args()
    request = json.loads(Path(a.request).read_text())
    plan = request['evaluation']
    assert plan['protocol'] == 'expanding-walk-forward-v1' and plan['fit'] == 'fixed', plan['protocol']
    windows = [tuple(f['validation']) for f in plan['folds']]
    seed = request['candidate']['seed']
    cfgs = json.loads(Path(a.configs).read_text())
    outp = Path(a.out)
    done = set()
    if outp.exists():
        done = {json.loads(line)['name'] for line in outp.read_text().splitlines() if line.strip()}
    meta = {'override_mode': 'setattr' if a.setattr else 'constructor', 'plan_sha256': plan['plan_sha256'], 'plan_source_run': request['id'],
            'strategy_sha256': hashlib.sha256(Path(a.strategy).read_bytes()).hexdigest(), 'windows': windows}
    with ProcessPoolExecutor(max_workers=a.workers) as ex, outp.open('a') as f:
        futs = {}
        for c in cfgs:
            if c['name'] in done:
                continue
            for k, w in enumerate(windows):
                futs[ex.submit(run_fold, a.strategy, a.data, c['params'], seed, w, a.setattr)] = (c['name'], k)
        acc = {}
        for fu in as_completed(futs):
            name, k = futs[fu]
            try:
                acc.setdefault(name, {})[k] = fu.result()
            except Exception as e:  # keep failures recorded
                acc.setdefault(name, {})[k] = {'error': repr(e)}
            if len(acc[name]) == len(windows):
                folds = [acc[name][i] for i in range(len(windows))]
                c = next(x for x in cfgs if x['name'] == name)
                ok = all('error' not in r for r in folds)
                row = {'name': name, 'params': c['params'], **meta, 'folds': folds,
                       'total_pnl': sum(r['pnl'] for r in folds) if ok else None,
                       'positive_folds': sum(r['pnl'] > 0 for r in folds) if ok else None,
                       'total_penalty': sum(r['breach_penalty'] for r in folds) if ok else None}
                f.write(json.dumps(row) + '\n')
                f.flush()
                print(name, row['total_pnl'], [round(r.get('pnl', float('nan'))) for r in folds], flush=True)


if __name__ == '__main__':
    main()
