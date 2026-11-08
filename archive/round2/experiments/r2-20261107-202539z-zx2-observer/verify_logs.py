"""Frozen fold 1 diagnostic: compare full order/trade logs with observer off/on."""
import json
from pathlib import Path
import random

from experiment_tools.execution_observer import ExecutionObserver
from experiment_tools.store import digest, json_bytes
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig

root = Path.cwd()
run = '20261107T202936714915Z-8153ba9904e7'
request = json.loads((root / 'experiments/runs' / run / 'request.json').read_text())
candidate = request['candidate']
for name, expected in candidate['source_sha256'].items():
    assert digest(root / name) == expected, name
fold = request['evaluation']['folds'][0]
assert fold['validation'] == [1350000041, 1800000032]
assert ExchangeSimulator.__module__ == 'simulator._engine_native'
data = root / 'data/snapshots' / (request['dataset']['id'] + '.csv')
assert digest(data) == request['dataset']['id']
checks = []
for enabled in (False, True):
    target = root / 'logs/zx2-log-parity' / ('on' if enabled else 'off')
    target.mkdir(parents=True, exist_ok=False)
    random.seed(candidate['seed'])
    strategy = load_strategy_from_file(candidate['strategy'], parameters=candidate['params'])
    config = SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100,
        max_potential_position=1000, position_breach_penalty_per_second=10000,
        event_log_path=target/'orders.csv', trade_log_path=target/'trades.csv')
    engine = ExchangeSimulator(strategy, config)
    observer = ExecutionObserver(strategy) if enabled else None
    result = engine.run(data, start_us=fold['validation'][0], end_us=fold['validation'][1])
    original = json.loads((root/'experiments/runs'/run/'folds/1/result.json').read_text())
    assert result.model_dump(mode='json') == original
    checks.append({name: digest(target/name) for name in ('orders.csv','trades.csv')})
assert checks[0] == checks[1]
print(json.dumps({'reference_run': run, 'fold': 1, 'score_interval_us': fold['validation'],
    'source_sha256': candidate['source_sha256'], 'dataset_sha256': request['dataset']['id'],
    'identical_order_and_trade_logs': True, 'result_matches_frozen_fold': True,
    'log_sha256': checks[0], 'observer': observer.result()}, indent=2))
