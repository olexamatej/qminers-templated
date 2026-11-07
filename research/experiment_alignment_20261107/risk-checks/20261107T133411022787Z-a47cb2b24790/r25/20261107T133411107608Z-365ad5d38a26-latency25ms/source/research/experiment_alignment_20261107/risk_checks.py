"""Append-only R25 latency stress and retrospective R32 component comparisons."""
from concurrent.futures import ThreadPoolExecutor
import argparse
import csv
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
CAMPAIGN = Path('research/experiment_alignment_20261107')
DATASET = '362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940'
START, END = 8661, 7200000000
LATENCIES = (10, 20, 25, 50)
TREATMENTS = {
    8: ('control', 'T18 market-only touch quotes, lot1 cap20 refresh100ms'),
    9: ('quote_offset', 'one tick outward on both sides instead of zero'),
    10: ('inventory_skew', 'outward skew one tick per five lots of same-side inventory'),
    11: ('touch_filter', 'market-only touch imbalance zero-threshold side gate'),
    12: ('event_ofi', 'causal one-second event OFI sign side gate; snapshot gaps handled by EventOFI'),
    2: ('refresh', 'refresh500ms instead of100ms; same lot1 cap20'),
    3: ('quantity', 'lot2 instead of1; cap20; explicit size intervention'),
    4: ('cap', 'cap10 instead of20; lot1; explicit risk intervention'),
}


def config_for(latency, logs):
    from simulator.simulator import SimulationConfig
    if latency not in (5, *LATENCIES):
        raise ValueError('Only preregistered latency values are supported')
    return SimulationConfig(public_depth=20, order_accept_delay_ms=latency, max_position=100,
        max_potential_position=1000, position_breach_penalty_per_second=10000,
        run_log_path=logs / 'run.jsonl', book_delta_log_path=logs / 'book_deltas.csv',
        event_log_path=logs / 'events.csv', trade_log_path=logs / 'trades.csv')


def verify_sources(root, hashes):
    from experiment_tools.store import digest, relative_file
    for name, expected in hashes.items():
        if digest(relative_file(root, name)) != expected:
            raise ValueError(f'Source changed: {name}')


def worker(request_path, data, logs):
    from experiment_tools.runner import environment, fill_ledger
    from experiment_tools.store import digest, json_bytes, publish, read_json
    from simulator.main import load_strategy_from_file
    from simulator.simulator import ExchangeSimulator
    request = read_json(request_path)
    if request['dataset'] != DATASET or request['interval_us'] != [START, END]:
        raise ValueError('R25 only permits locked Round1 train')
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    assert environment() == request['environment']
    assert digest(data) == DATASET
    verify_sources(ROOT, request['source_sha256'])
    strategy = load_strategy_from_file(ROOT / request['strategy'], parameters=request['params'])
    config = config_for(request['latency_ms'], logs)
    engine = ExchangeSimulator(strategy, config)
    result = engine.run(data, start_us=START, end_us=END)
    points = engine.pnl_curve(result.pnl)
    with (logs / 'pnl.csv').open('x', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['timestamp_us', 'elapsed_s', 'pnl'])
        writer.writerows((ts, (ts - START) / 1e6, pnl) for ts, pnl in points)
    ledger = fill_ledger(logs)
    assert ledger['cash'] == result.cash and ledger['inventory'] == result.inventory
    peak = drawdown = 0
    for _, pnl in points:
        peak = max(peak, pnl)
        drawdown = max(drawdown, peak - pnl)
    assert engine.measured_events == 2646627 and engine.last_event_us < END
    assert digest(data) == DATASET
    verify_sources(ROOT, request['source_sha256'])
    metrics = {**result.model_dump(mode='json'), **ledger, 'drawdown_sampled': drawdown,
               'terminal_markout': result.pnl - result.cash + result.breach_penalty}
    publish(logs / 'result.json', json_bytes(result.model_dump(mode='json')))
    publish(logs / 'metadata.json', json_bytes({'dataset': DATASET, 'interval_us': [START, END],
        'backend': ExchangeSimulator.__module__, 'config': config.model_dump(mode='json'),
        'environment': environment(), 'account_mode': request['account_mode']}))
    publish(logs / 'worker_result.json', json_bytes({'metrics': metrics,
        'backend': ExchangeSimulator.__module__, 'execution_config': config.model_dump(mode='json'),
        'measured_events': engine.measured_events, 'last_market_event_us': engine.last_event_us,
        'actual_end_us': engine.current_ts_us}))


def execute(root, plan, latency, directory):
    from experiment_tools.store import digest, json_bytes, new_id, publish, read_json, utc_now
    attempt = directory / 'r25' / f'{new_id()}-latency{latency}ms'
    source = attempt / 'source'
    baseline_source = root / 'experiments/runs' / plan['baseline']['run'] / 'source'
    hashes = plan['baseline']['source_sha256']
    verify_sources(root, hashes)
    for name, expected in hashes.items():
        if digest(baseline_source / name) != expected:
            raise ValueError(f'Frozen baseline source mismatch: {name}')
        publish(source / name, (baseline_source / name).read_bytes())
    script = CAMPAIGN / 'risk_checks.py'
    publish(source / script, (root / script).read_bytes())
    all_hashes = {**hashes, script.as_posix(): digest(source / script)}
    logs = root / 'logs/experiment-risk-alignment' / attempt.name
    logs.mkdir(parents=True, exist_ok=False)
    data = root / 'data/snapshots' / (DATASET + '.csv')
    request_path = attempt / 'request.json'
    command = [sys.executable, str(source / script), 'worker', '--request', str(request_path),
               '--data', str(data), '--logs', str(logs)]
    request = {'id': attempt.name, 'created_utc': utc_now(), 'experiment': 'r1-20261107-121500z-r25',
        'manual_attempt': True, 'dataset': DATASET, 'split': 'train', 'final': False,
        'interval_us': [START, END], 'latency_ms': latency, 'environment': plan['environment'],
        'account_mode': plan['account_mode'], 'strategy': plan['baseline']['strategy'],
        'params': plan['baseline']['params'], 'seed': 0, 'source_sha256': all_hashes,
        'execution_config': config_for(latency, logs).model_dump(mode='json'),
        'plan_sha256': digest(directory / 'plan.json'), 'worker_command': command,
        'baseline_run': plan['baseline']['run'], 'comparison_scope': 'latency treatment; excluded from common 5ms cohort'}
    publish(request_path, json_bytes(request))
    started = time.monotonic()
    env = dict(os.environ, QMINERS_PYTHON='0', PYTHONHASHSEED='0', OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1')
    exit_code = None
    try:
        with (logs / 'stdout.txt').open('x') as stdout, (logs / 'stderr.txt').open('x') as stderr:
            process = subprocess.run(command, cwd=source, env=env, stdout=stdout, stderr=stderr, timeout=900)
        exit_code = process.returncode
        if exit_code:
            raise RuntimeError((logs / 'stderr.txt').read_text()[-8192:])
        measured = read_json(logs / 'worker_result.json')
        for name in ('result.json', 'metadata.json'):
            publish(attempt / name, (logs / name).read_bytes())
        outcome = {'status': 'completed', **measured,
                   'output_sha256': {p.name: digest(p) for p in logs.iterdir() if p.is_file()}}
    except Exception as error:
        outcome = {'status': 'failed', 'error': {'type': type(error).__name__, 'message': str(error)}}
    outcome.update(exit_code=exit_code, runtime_seconds=time.monotonic() - started, finished_utc=utc_now())
    publish(attempt / 'outcome.json', json_bytes(outcome))
    return {'run': attempt.relative_to(root).as_posix(), 'latency_ms': latency, **outcome}


def run(root):
    from experiment_tools.runner import ACCOUNT_MODE, environment
    from experiment_tools.store import digest, json_bytes, new_id, publish, read_json, utc_now
    from experiment_tools.workflow import compare
    base = root / CAMPAIGN
    alignment = read_json(base / 'plan.json')
    results = read_json(base / 'results.json')
    candidates = {int(c['candidate'].rsplit('A', 1)[1]): c for c in alignment['candidates']}
    rows = {r['candidate']: r for r in results['results']}
    control = candidates[8]
    baseline = rows[control['candidate']]
    if baseline['status'] != 'completed' or alignment['environment'] != environment():
        raise ValueError('Completed baseline and identical environment required')
    verify_sources(root, control['source_sha256'])
    directory = base / 'risk-checks' / new_id()
    directory.mkdir(parents=True)
    plan = {'created_utc': utc_now(), 'dataset': DATASET, 'split': 'train', 'interval_us': [START, END],
        'account_mode': ACCOUNT_MODE, 'environment': environment(), 'script_sha256': digest(__file__),
        'baseline': {'run': baseline['run'], **{k: control[k] for k in ('candidate', 'strategy', 'params', 'source_sha256')}},
        'r25': {'latencies_ms': [5, *LATENCIES], 'baseline_reused': True,
            'original_hypothesis': 'r1-20261107-121500z-r25-r1',
            'claim': 'T18 remains positive and penalty-free at 10/20ms;25/50ms are descriptive stress extensions.',
            'success_criterion': 'PnL>0 and penalty=0 at each original10/20ms latency; report every stress delta versus5ms, no tuning/promotion.',
            'explicit_limit': 'Only latency differs; not strict-comparable to common5ms cohort. Baseline train already observed.'},
        'r32': {'retrospective': True, 'already_observed_train': True,
            'variants': {str(k): {'candidate': candidates[k]['candidate'], 'treatment': v[0], 'mechanism': v[1]} for k, v in TREATMENTS.items()},
            'criterion': 'Descriptive delta PnL versus T18, penalty=0; risk/quantity differences explicit; no fresh hypothesis test or causal/statistical significance.',
            'limit': 'One-component variants against control, not a factorial decomposition of a combined strategy; all variants listed without winner selection.'}}
    publish(directory / 'plan.json', json_bytes(plan))
    print('preregistered', directory, flush=True)
    from experiment_tools.store import Store
    comparison = compare(Store(root), [rows[candidates[k]['candidate']]['run'] for k in TREATMENTS], baseline['run'])
    ablations = []
    for k, (treatment, mechanism) in TREATMENTS.items():
        candidate = candidates[k]
        row = rows[candidate['candidate']]
        volume = row['outcome']['metrics']['traded_volume']
        ablations.append({'candidate': candidate['candidate'], 'run': row['run'], 'treatment': treatment,
            'mechanism': mechanism, 'params': candidate['params'], 'metrics': row['outcome']['metrics'],
            'delta_pnl': row['outcome']['metrics']['pnl'] - baseline['outcome']['metrics']['pnl'],
            'pnl_per_traded_lot': row['outcome']['metrics']['pnl'] / volume if volume else None})
    publish(directory / 'r32.json', json_bytes({'status': 'completed', 'retrospective': True,
        'plan_sha256': digest(directory / 'plan.json'), 'rows': ablations, 'comparison': comparison,
        'conclusion': 'All one-component variants are reported; no combined-strategy contribution or unseen edge established.'}))
    with ThreadPoolExecutor(max_workers=4) as pool:
        stresses = list(pool.map(lambda delay: execute(root, plan, delay, directory), LATENCIES))
    pnl = baseline['outcome']['metrics']['pnl']
    for stress in stresses:
        if stress['status'] == 'completed':
            stress['delta_pnl_vs_5ms'] = stress['metrics']['pnl'] - pnl
            volume = stress['metrics']['traded_volume']
            stress['pnl_per_traded_lot'] = stress['metrics']['pnl'] / volume if volume else None
    output = {'baseline': {'latency_ms': 5, 'run': baseline['run'], 'metrics': baseline['outcome']['metrics']},
        'stresses': stresses, 'status': 'completed' if all(s['status']=='completed' for s in stresses) else 'failed',
        'original_hypothesis_supported_on_train': all(s['status']=='completed' and s['metrics']['pnl']>0 and s['metrics']['breach_penalty']==0 for s in stresses if s['latency_ms'] in (10,20)),
        'plan_sha256': digest(directory / 'plan.json'), 'comparison_scope': 'Explicit latency treatment, outside common5ms cohort; reused observed train; no unseen robustness claim.'}
    publish(directory / 'r25.json', json_bytes(output))
    print(directory, output['status'], flush=True)
    if output['status'] != 'completed':
        raise SystemExit(1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('run')
    child = commands.add_parser('worker')
    for option in ('request', 'data', 'logs'):
        child.add_argument('--' + option, type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(ROOT))
    if args.command == 'worker':
        worker(args.request, args.data, args.logs)
    else:
        run(ROOT)


if __name__ == '__main__':
    main()
