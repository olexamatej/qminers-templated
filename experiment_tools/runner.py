"""Capture a research attempt and execute its frozen worker in a fresh process."""

import csv
import hashlib
import importlib.metadata
import json
import math
import os
from pathlib import Path
import platform
import random
import subprocess
import sys
import time

from .models import Attribution, Candidate, Dataset
from .store import (Store, digest, fingerprint, json_bytes, new_id, publish, read_json,
                    relative_file, utc_now)

ACCOUNT_MODE = 'flat-cold-start-market-history-eof-drain-v1'


def captured_backend(candidate):
    return ('simulator._engine_native' if 'build_native.py' in candidate.source_sha256 or any(
        name.startswith('simulator/_engine_native.') and name.endswith(('.so', '.pyd'))
        for name in candidate.source_sha256) else 'simulator.simulator')


def environment():
    packages = {distribution.metadata['Name'].lower().replace('_', '-'): distribution.version
                for distribution in importlib.metadata.distributions() if distribution.metadata['Name']}
    for name in ('pydantic', 'pydantic_core', 'numpy', 'pandas', 'scipy', 'scikit-learn'):
        try:
            packages[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            packages[name] = None
    return {'python': platform.python_version(), 'implementation': platform.python_implementation(),
            'packages': dict(sorted(packages.items()))}


def git_state(root):
    def query(*args):
        result = subprocess.run(['git', '-C', str(root), *args], capture_output=True, text=True)
        return result.stdout.strip() if result.returncode == 0 else None
    return {'root': query('rev-parse', '--show-toplevel'), 'head': query('rev-parse', 'HEAD'),
            'branch': query('branch', '--show-current'),
            'tracked_changes': query('status', '--porcelain=v1', '--untracked-files=no')}


def open_final(store, request, retry):
    directory = store.base / 'final' / request['candidate']['dataset']
    opening_path = directory / 'opening.json'
    record = {'run': request['id'], 'bundle': request['bundle'], 'created_utc': utc_now()}
    if retry is None:
        publish(opening_path, json_bytes(record))
        return
    opening = read_json(opening_path)
    failed = store.request(retry)
    outcome = read_json(store.run_dir(retry) / 'outcome.json')
    authorization = read_json(store.run_dir(retry) / 'final_authorization.json')
    if (opening['bundle'] != request['bundle'] or failed['bundle'] != request['bundle']
            or authorization['run'] != retry or authorization['bundle'] != request['bundle']
            or not failed['final'] or outcome['status'] != 'failed'):
        raise ValueError('A final retry needs a failed final attempt with the identical frozen bundle')
    publish(directory / 'retries' / f'{retry}.json', json_bytes(record))


def run_candidate(store, *, attribution: Attribution, config=None, parent=None, split='train', final=False, retry=None, timeout=900):
    if not math.isfinite(timeout) or not 0 < timeout <= 900:
        raise ValueError('Timeout must be between 0 and 900 seconds')
    if (config is None) == (parent is None):
        raise ValueError('Choose exactly one config or parent run')
    current_environment = environment()
    if parent is None:
        candidate = Candidate.model_validate(read_json(config))
        if candidate != store.candidate(candidate.candidate):
            raise ValueError('Config must match its immutable registered candidate')
        if split != 'train' or final:
            raise ValueError('A new candidate starts on train; use --from for later splits')
        dataset = store.dataset(candidate.dataset)
        hypothesis = store.hypothesis(candidate.hypothesis_revision).model_dump()
        source_root = store.root
    else:
        previous = store.completed(parent)
        if previous.get('evaluation'):
            raise ValueError('A walk-forward batch is not a single frozen fitted candidate; '
                             'freeze and register the selected fitted artifact before legacy validation/final')
        candidate = Candidate.model_validate(previous['candidate'])
        dataset = Dataset.model_validate(previous['dataset'])
        hypothesis = previous['hypothesis']
        source_root = store.run_dir(parent) / 'source'
    segment = next((s for s in dataset.segments if s.name == split), None)
    if segment is None:
        raise ValueError(f'Dataset has no {split!r} segment')
    if (split == 'test') != final:
        raise ValueError('The reserved test is accessible only through the final command')
    if retry is not None and not final:
        raise ValueError('Retry references apply only to final evaluation')
    if parent is not None:
        previous_split = previous['segment']['name']
        allowed = {'train': {'train'}, 'validation': {'train', 'validation'},
                   'check': {'validation', 'check'}, 'test': {'validation'}}
        if previous_split not in allowed[split]:
            raise ValueError('Proceed train -> validation -> check/final using the same frozen candidate')

    run_id = new_id()
    directory = store.run_dir(run_id)
    directory.mkdir(parents=True, exist_ok=False)
    bundle = {'candidate': candidate.model_dump(), 'dataset': dataset.model_dump(),
              'hypothesis': hypothesis, 'environment': current_environment, 'account_mode': ACCOUNT_MODE}
    request = {'id': run_id, 'created_utc': utc_now(), **bundle, 'bundle': fingerprint(bundle),
               'parent': parent, 'segment': segment.model_dump(), 'final': final, 'retry': retry,
               'timeout_seconds': timeout, 'git': git_state(store.root),
               'expected_backend': captured_backend(candidate),
               # Outside the bundle: who replays a frozen candidate does not change what is measured.
               'attribution': attribution.model_dump()}
    data_path = store.root / 'data' / 'snapshots' / f'{dataset.id}.csv'
    logs = store.root / 'logs' / 'experiments' / run_id
    command = [sys.executable, str(directory / 'source' / 'experiment.py'), '_worker',
               str(directory / 'request.json'), str(data_path), str(logs)]
    request['worker_command'] = command
    publish(directory / 'request.json', json_bytes(request))
    started = time.monotonic()
    exit_code = None
    try:
        if parent is not None and previous['environment'] != current_environment:
            raise ValueError('Environment differs from parent run; recreate its Python/package versions')
        for name, expected in candidate.source_sha256.items():
            content = relative_file(source_root, name).read_bytes()
            if hashlib.sha256(content).hexdigest() != expected:
                raise ValueError(f'Source changed: {name}; register a new candidate')
            publish(directory / 'source' / name, content)
        if digest(data_path) != dataset.id:
            raise ValueError('Dataset snapshot checksum mismatch')
        logs.mkdir(parents=True, exist_ok=False)
        if final:
            open_final(store, request, retry)
            publish(directory / 'final_authorization.json',
                    json_bytes({'run': run_id, 'bundle': request['bundle'], 'created_utc': utc_now()}))
        child_environment = {k: v for k, v in os.environ.items() if k not in ('PYTHONPATH', 'PYTHONHOME')}
        child_environment['PYTHONHASHSEED'] = str(candidate.seed % (2**32))
        child_environment['QMINERS_PYTHON'] = '0' if request['expected_backend'] == 'simulator._engine_native' else '1'
        with (logs / 'stdout.txt').open('x') as stdout, (logs / 'stderr.txt').open('x') as stderr:
            result = subprocess.run(command, cwd=directory / 'source', env=child_environment,
                                    stdout=stdout, stderr=stderr, timeout=timeout)
        exit_code = result.returncode
        if result.returncode:
            raise RuntimeError(f'Worker exited with {result.returncode}; see {logs / "stderr.txt"}')
        if digest(data_path) != dataset.id:
            raise ValueError('Dataset snapshot changed during replay')
        measured = read_json(logs / 'worker_result.json')
        for name in ('result.json', 'metadata.json', 'pnl.csv', 'fills.csv'):
            publish(directory / name, (logs / name).read_bytes())
        outcome = {'status': 'completed', 'finished_utc': utc_now(), **measured,
                   'output_sha256': {p.name: digest(p) for p in sorted(logs.iterdir()) if p.is_file()}}
    except (Exception, KeyboardInterrupt) as error:
        outcome = {'status': 'failed', 'finished_utc': utc_now(),
                   'error': {'type': type(error).__name__, 'message': str(error)}}
        stderr_path = logs / 'stderr.txt'
        if stderr_path.exists():
            with stderr_path.open('rb') as stream:
                stream.seek(max(0, stderr_path.stat().st_size - 8192))
                outcome['stderr_tail'] = stream.read().decode(errors='replace')
        outcome.update(runtime_seconds=time.monotonic() - started, exit_code=exit_code)
        publish(directory / 'outcome.json', json_bytes(outcome))
        if isinstance(error, KeyboardInterrupt):
            raise
        return run_id
    outcome.update(runtime_seconds=time.monotonic() - started, exit_code=exit_code)
    publish(directory / 'outcome.json', json_bytes(outcome))
    return run_id


def fill_ledger(logs):
    inventory = 0
    cash = 0
    cycles = fills = 0
    with (logs / 'trades.csv').open(newline='') as stream, (logs / 'fills.csv').open('x', newline='') as output:
        writer = csv.writer(output)
        writer.writerow(['timestamp_us', 'order_id', 'side', 'price', 'quantity', 'cash', 'inventory'])
        for trade in csv.DictReader(stream):
            taker = trade['taker_owner'] == 'user'
            maker = trade['maker_owner'] == 'user'
            if not taker and not maker:
                continue
            sign = (1 if trade['taker_side'] == 'B' else -1) * (1 if taker else -1)
            quantity, price = int(trade['quantity']), int(trade['price'])
            before = inventory
            inventory += sign * quantity
            cash -= sign * quantity * price
            if before and (not inventory or before * inventory < 0):
                cycles += 1
            fills += 1
            order_id = trade['taker_order_id'] if taker else trade['maker_order_id']
            writer.writerow([trade['timestamp_us'], order_id, 'B' if sign > 0 else 'A',
                             price, quantity, cash, inventory])
    return {'cash': cash, 'inventory': inventory, 'own_fill_events': fills,
            'closed_position_cycles': cycles}


def prepare_backend(candidate):
    """Build captured native sources before importing simulator modules."""
    builder = Path(__file__).resolve().parents[1] / 'build_native.py'
    if builder.is_file() and not any(name.endswith(('.so', '.pyd')) for name in candidate.source_sha256):
        # Rebuild captured source inputs; preserve legacy frozen-binary bundles.
        subprocess.run([sys.executable, str(builder)], cwd=builder.parent, check=True)


def worker(request_path, data_path, logs):
    """Invoked only from the captured source tree, with a fresh strategy and account."""
    request = read_json(request_path)
    candidate = Candidate.model_validate(request['candidate'])
    prepare_backend(candidate)
    from simulator.main import (MAX_POSITION, MAX_POTENTIAL_POSITION, ORDER_ACCEPT_DELAY_MS,
                                POSITION_BREACH_PENALTY_PER_SECOND, load_strategy_from_file)
    from simulator.simulator import ExchangeSimulator, SimulationConfig

    request = read_json(request_path)
    backend = ExchangeSimulator.__module__
    if request.get('expected_backend', backend) != backend:
        raise ValueError(f'Backend mismatch: expected {request["expected_backend"]}, loaded {backend}')
    candidate = Candidate.model_validate(request['candidate'])
    random.seed(candidate.seed)
    if request['environment']['packages']['numpy'] is not None:
        import numpy as np
        np.random.seed(candidate.seed % (2**32))
    logs = Path(logs)
    strategy = load_strategy_from_file(candidate.strategy, parameters=candidate.params)
    config = SimulationConfig(
        public_depth=20, order_accept_delay_ms=ORDER_ACCEPT_DELAY_MS,
        max_position=MAX_POSITION, max_potential_position=MAX_POTENTIAL_POSITION,
        position_breach_penalty_per_second=POSITION_BREACH_PENALTY_PER_SECOND,
        run_log_path=logs / 'run.jsonl', book_delta_log_path=logs / 'book_deltas.csv',
        event_log_path=logs / 'events.csv', trade_log_path=logs / 'trades.csv')
    engine = ExchangeSimulator(strategy, config)
    segment = request['segment']
    result = engine.run(Path(data_path), start_us=segment['start_us'], end_us=segment['end_us'])
    points = engine.pnl_curve(result.pnl)
    with (logs / 'pnl.csv').open('x', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['timestamp_us', 'elapsed_s', 'pnl'])
        for timestamp, pnl in points:
            writer.writerow([timestamp, (timestamp - segment['start_us']) / 1_000_000, pnl])
    ledger = fill_ledger(logs)
    if ledger['cash'] != result.cash or ledger['inventory'] != result.inventory:
        raise ValueError('Fill ledger does not reconcile with engine cash/inventory')
    peak = drawdown = 0.0
    for _, pnl in points:
        peak = max(peak, pnl)
        drawdown = max(drawdown, peak - pnl)
    metrics = {**result.model_dump(mode='json'), **ledger, 'drawdown_sampled': drawdown,
               'terminal_markout': result.pnl - result.cash + result.breach_penalty}
    measured = {'metrics': metrics, 'last_market_event_us': engine.last_event_us,
                'actual_end_us': engine.current_ts_us, 'measured_events': engine.measured_events,
                'execution_config': config.model_dump(mode='json'), 'strategy_class': type(strategy).__name__,
                'backend': backend}
    publish(logs / 'result.json', json_bytes(result.model_dump(mode='json')))
    publish(logs / 'metadata.json', json_bytes({'request': str(request_path), 'account_mode': ACCOUNT_MODE,
                                             'segment': segment, 'environment': environment(), 'backend': backend}))
    publish(logs / 'worker_result.json', json_bytes(measured))
