"""Evaluate the preserved hindsight policy and flat-ending relaxation per split."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import csv
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
HERE = Path(__file__).resolve().parent
DATASET = '362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940'
DATA = ROOT / 'data/snapshots' / (DATASET + '.csv')
SPLITS = {'train': (8661, 7200000000), 'eval': (7200000000, 9600000000)}


def load(name):
    spec = importlib.util.spec_from_file_location('preserved_' + name, HERE / 'oracle_sources' / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x') as stream:
        json.dump(data, stream, indent=2, allow_nan=False)
        stream.write('\n')


def static_inputs(start, end):
    from simulator.simulator import ExchangeSimulator, SimulationConfig
    from simulator.strategy import BaseStrategy
    bids, asks = Counter(), Counter()
    prefix_orders = 0
    if start > 8661:
        prefix = ExchangeSimulator(BaseStrategy(), SimulationConfig(
            public_depth=20, order_accept_delay_ms=5, max_position=100,
            max_potential_position=1000, position_breach_penalty_per_second=10000))
        prefix.run(DATA, start_us=8661, end_us=start)
        for order in prefix.book._orders.values():
            if order.owner == 'market':
                (bids if order.side.value == 'B' else asks)[order.price] += order.remaining_quantity
                prefix_orders += 1
    events = inserts = 0
    with DATA.open() as stream:
        reader = csv.DictReader(stream)
        for row in reader:
            stamp = round(float(row['Time']) * 1000000)
            if stamp >= end:
                break
            if stamp < start:
                continue
            events += 1
            if row['Operation'] == 'Insert':
                (bids if row['Side'] == 'B' else asks)[int(row['Price'])] += int(row['Volume'])
                inserts += 1
    return bids, asks, {'prefix_live_orders': prefix_orders, 'measured_events': events, 'inserts': inserts}


def evaluate(split):
    from experiment_tools.runner import environment, fill_ledger
    from experiment_tools.store import digest
    from simulator.simulator import ExchangeSimulator, SimulationConfig
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    start, end = SPLITS[split]
    out = HERE / 'oracles' / split
    logs = ROOT / 'logs/train-eval-20261107/oracles' / split
    logs.mkdir(parents=True, exist_ok=False)
    began = time.monotonic()
    oracle = load('hindsight_pnl')
    bound = load('pnl_upper_bound')
    reference = oracle.QuoteTape()
    reference_engine = ExchangeSimulator(reference, SimulationConfig(**oracle.CONFIG))
    baseline = reference_engine.run(DATA, start_us=start, end_us=end)
    policy = oracle.HindsightIOC(reference, horizon_us=1000000, position=100)
    config = SimulationConfig(**oracle.CONFIG, trade_log_path=logs / 'trades.csv')
    engine = ExchangeSimulator(policy, config)
    result = engine.run(DATA, start_us=start, end_us=end)
    points = engine.pnl_curve(result.pnl)
    with (logs / 'pnl.csv').open('x') as stream:
        writer = csv.writer(stream)
        writer.writerow(['timestamp_us', 'elapsed_s', 'pnl'])
        writer.writerows((t, (t - start) / 1000000, p) for t, p in points)
    ledger = fill_ledger(logs)
    assert ledger['cash'] == result.cash and ledger['inventory'] == result.inventory
    peak = dd = 0.0
    for _, pnl in points:
        peak = max(peak, pnl)
        dd = max(dd, peak - pnl)
    metrics = {**result.model_dump(mode='json'), **ledger, 'drawdown_sampled': dd,
               'terminal_markout': result.pnl - result.cash + result.breach_penalty}
    bids, asks, static = static_inputs(start, end)
    upper, volume = bound.match_profit(bids, asks)
    assert static['measured_events'] == engine.measured_events
    lower = max(0, result.pnl) if result.inventory == 0 else 0
    assert lower <= upper
    request = {'dataset': DATASET, 'split': split, 'interval_us': [start, end],
               'environment': environment(), 'config': config.model_dump(mode='json'),
               'backend': ExchangeSimulator.__module__, 'params': {'horizon_us': 1000000, 'position': 100},
               'account_mode': 'flat-cold-start-market-history-eof-drain-v1',
               'source_sha256': {str(p.relative_to(ROOT)): digest(p) for p in [
                   Path(__file__), HERE / 'oracle_sources/hindsight_pnl.py',
                   HERE / 'oracle_sources/pnl_upper_bound.py', ROOT / 'simulator/simulator.py',
                   ROOT / 'simulator/models.py', ROOT / 'simulator/_native_manifest.py']}}
    write(out / 'request.json', request)
    write(out / 'result.json', result.model_dump(mode='json'))
    write(out / 'metadata.json', {'reference_quote_changes': len(reference.times),
          'reference_end_us': reference.end_us, 'actual_end_us': engine.current_ts_us,
          'last_market_event_us': engine.last_event_us})
    receipt = {'status': 'completed', 'exit_code': 0, 'kind': 'oracle-reference',
               'dataset': DATASET, 'split': split, 'interval_us': [start, end],
               'backend': ExchangeSimulator.__module__, 'metrics': metrics,
               'baseline_pnl': baseline.pnl, 'measured_events': engine.measured_events,
               'runtime_seconds': time.monotonic() - began,
               'flat_ending_relaxation': {**static, 'upper_bound': upper, 'round_trip_lots': volume,
                   'includes_live_prefix_liquidity': True, 'ignores_time_cancels_market_consumption': True},
               'certificate': {'scope': 'flat-ending policies only', 'lower': lower, 'upper': upper,
                   'global_nonflat_certificate': None,
                   'global_nonflat_status': 'not established by preserved implementations'},
               'limitations': ['Hindsight uses future reference quotes only within its named split.',
                   'Relaxation is not an executable strategy and does not bound nonflat terminal inventory.'],
               'output_sha256': {p.name: digest(p) for p in logs.iterdir() if p.is_file()}}
    write(out / 'outcome.json', receipt)
    return receipt


def main():
    from experiment_tools.runner import environment
    from experiment_tools.store import digest
    assert digest(DATA) == DATASET
    write(HERE / 'oracles/plan.json', {'dataset': DATASET, 'splits': SPLITS,
          'environment': environment(), 'horizon_us': 1000000, 'position': 100,
          'script_sha256': digest(__file__), 'scope': 'Preserved hindsight and static flat-ending bound, each evaluated on train then eval. No new model or tuning.'})
    outcomes = []
    # Explicit sequencing: complete train before evaluating the unchanged policy on eval.
    for split in SPLITS:
        outcome = evaluate(split)
        outcomes.append(outcome)
        print(split, outcome['metrics']['pnl'], flush=True)
    write(HERE / 'oracles/index.json', {'outcomes': outcomes})


if __name__ == '__main__':
    main()
