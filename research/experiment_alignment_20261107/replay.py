"""Freeze existing strategies, then replay their unique configurations on Round 1 train."""
from concurrent.futures import ThreadPoolExecutor, as_completed
import argparse
from dataclasses import asdict, is_dataclass
import hashlib
import inspect
import json
from pathlib import Path
import sys

DEFAULT_ROOT = Path(__file__).resolve().parents[2]
DATASET = '362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940'
HYPOTHESIS = 'r1-20261107-132300z-alignment'
CAMPAIGN = Path('research/experiment_alignment_20261107')


def content_hash(content):
    return hashlib.sha256(content).hexdigest()


def freeze_source(root, content):
    from experiment_tools.store import publish
    relative = CAMPAIGN / 'source' / f'{content_hash(content)}.py'
    path = root / relative
    if path.exists():
        if path.read_bytes() != content:
            raise ValueError(f'Source collision: {relative}')
    else:
        publish(path, content)
    return relative.as_posix()


def original_source(root, config):
    """A changed working file never silently replaces the registered strategy."""
    from experiment_tools.store import digest, read_json
    name = config['strategy']
    expected = config['source_sha256'][name]
    current = root / name
    if current.is_file() and digest(current) == expected:
        return current.read_bytes(), name
    for request_path in sorted((root / 'experiments/runs').glob('*/request.json')):
        request = read_json(request_path)
        if request['final'] or request['segment']['name'] == 'test':
            continue
        if request['candidate']['candidate'] != config['candidate']:
            continue
        source = request_path.parent / 'source' / name
        if source.is_file() and digest(source) == expected:
            return source.read_bytes(), source.relative_to(root).as_posix()
    raise ValueError(f'Cannot recover immutable strategy for {config["candidate"]}: {name}')


def effective_parameters(root, strategy, params):
    from simulator.main import load_strategy_from_file
    instance = load_strategy_from_file(root / strategy, parameters=params)
    bound = inspect.signature(type(instance)).bind(**params)
    bound.apply_defaults()
    effective = {name: value for name, value in bound.arguments.items()
            if inspect.signature(type(instance)).parameters[name].kind
            not in (inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD)}
    primitive = (str, int, float, bool, type(None))
    settings = {'dataclasses': {name: asdict(value) for name, value in vars(instance).items()
                               if is_dataclass(value) and not isinstance(value, type)},
                'class_constants': {name: getattr(instance, name) for name in dir(type(instance))
                                    if name.isupper() and isinstance(getattr(instance, name), primitive)},
                'module_constants': {name: value for name, value in
                                     instance.on_order_book_change.__func__.__globals__.items()
                                     if name.isupper() and isinstance(value, primitive)}}
    return {'effective_params': effective, 'resolved_strategy_settings': settings}


def prepare(root):
    from experiment_tools.runner import captured_backend, environment
    from experiment_tools.store import Store, fingerprint, publish, json_bytes, read_json, utc_now
    store = Store(root)
    directory = root / CAMPAIGN
    if (directory / 'plan.json').exists():
        raise FileExistsError('plan.json already exists; immutable plan is not overwritten')
    dataset = store.dataset(DATASET)
    train = next(s for s in dataset.segments if s.name == 'train')
    if (train.start_us, train.end_us) != (8661, 7200000000):
        raise ValueError('Unexpected Round 1 train partition')
    inputs = []
    for path in sorted((root / 'experiments/configs').glob('*.json')):
        config = read_json(path)
        if config['candidate'].startswith(HYPOTHESIS + '-A'):
            continue
        if config['artifacts']:
            raise ValueError(f'Explicit artifact support required for {path}')
        content, origin = original_source(root, config)
        inputs.append({'label': config['candidate'], 'kind': 'registered-candidate',
                       'original_config': path.relative_to(root).as_posix(),
                       'original_dataset': config['dataset'],
                       'hypothesis_revision': config['hypothesis_revision'],
                       'params': config['params'], 'seed': config['seed'],
                       'original_strategy': config['strategy'], 'recovered_from': origin,
                       'content': content})
    for name in ('t23', 't24'):
        path = root / f'experiments/r1-20261107-121500z-{name}/candidate.json'
        config = read_json(path)
        inputs.append({'label': config['candidate'], 'kind': 'prepared-candidate',
                       'hypothesis_revision': config['hypothesis_revision'],
                       'params': config.get('params', {}), 'seed': config.get('seed', 0),
                       'original_strategy': config['strategy'], 'recovered_from': config['strategy'],
                       'content': (root / config['strategy']).read_bytes()})
    standalone = [p for p in sorted((root / 'strategies').glob('*.py')) if p.name != 'template_strategy.py']
    standalone += [root / f'experiments/r1-20261107-125907z-legacy-mm/{label}.py'
                   for label in ('original', 'current')]
    for path in standalone:
        relative = path.relative_to(root).as_posix()
        inputs.append({'label': relative, 'kind': 'standalone-strategy',
                       'hypothesis_revision': HYPOTHESIS + '-r1', 'params': {}, 'seed': 0,
                       'original_strategy': relative, 'recovered_from': relative,
                       'content': path.read_bytes()})
    unique = {}
    for item in inputs:
        content = item.pop('content')
        key = fingerprint({'source': content_hash(content), 'params': item['params'], 'seed': item['seed']})
        if key not in unique:
            strategy = freeze_source(root, content)
            unique[key] = {'identity': key, 'strategy': strategy,
                           'strategy_sha256': content_hash(content), 'params': item['params'],
                           **effective_parameters(root, strategy, item['params']),
                           'seed': item['seed'], 'hypothesis_revision': item['hypothesis_revision'], 'aliases': []}
        unique[key]['aliases'].append(item)
    candidates = []
    number = 1
    for entry in unique.values():
        while (store.base / 'configs' / f'{HYPOTHESIS}-A{number:03d}.json').exists():
            number += 1
        identifier = f'{HYPOTHESIS}-A{number:03d}'
        spec = {key: entry[key] for key in ('strategy', 'params', 'seed', 'hypothesis_revision')}
        candidate = store.add_candidate({**spec, 'candidate': identifier, 'dataset': DATASET, 'artifacts': []})
        if captured_backend(candidate) != 'simulator._engine_native':
            raise ValueError('Alignment requires an active native build before preparation')
        candidates.append({**entry, 'candidate': identifier,
                           'config': f'experiments/configs/{identifier}.json',
                           'source_sha256': candidate.source_sha256})
        number += 1
    baseline = next(c['candidate'] for c in candidates
                    if any(a['label'] == 'r1-20261107-121500z-t17-C001' for a in c['aliases']))
    plan = {'created_utc': utc_now(), 'dataset': DATASET, 'split': 'train',
            'segment': train.model_dump(), 'environment': environment(), 'baseline': baseline,
            'input_count': len(inputs), 'candidate_count': len(candidates), 'candidates': candidates,
            'note': 'Deduplication preserves every original hypothesis in aliases; canonical candidate uses first hypothesis. Risk and size differences remain experimental interventions. Train only; no promotion or significance claim.'}
    publish(directory / 'plan.json', json_bytes(plan))
    return plan


def run(root, workers):
    from experiment_tools.runner import environment, run_candidate
    from experiment_tools.store import Store, json_bytes, publish, read_json, utc_now
    from experiment_tools.workflow import compare
    directory = root / CAMPAIGN
    if (directory / 'results.json').exists():
        raise FileExistsError('results.json already exists; previous evidence is not overwritten')
    plan = read_json(directory / 'plan.json')
    if plan['dataset'] != DATASET or plan['split'] != 'train' or plan['segment']['start_us'] != 8661 or plan['segment']['end_us'] != 7200000000:
        raise ValueError('Only locked Round 1 train is authorized by this replay')
    if plan['environment'] != environment():
        raise ValueError('Environment differs from frozen alignment plan')
    store = Store(root)
    progress = directory / 'replay-progress'
    progress.mkdir(exist_ok=False)
    results = []
    def execute(entry):
        run_id = run_candidate(store, config=root / entry['config'], split='train')
        outcome = read_json(store.run_dir(run_id) / 'outcome.json')
        row = {'candidate': entry['candidate'], 'run': run_id, 'status': outcome['status'],
               'params': entry['params'], 'effective_params': entry['effective_params'],
               'resolved_strategy_settings': entry['resolved_strategy_settings'],
               'aliases': entry['aliases'], 'outcome': outcome}
        if outcome['status'] == 'completed':
            volume = outcome['metrics']['traded_volume']
            row['pnl_per_traded_lot'] = outcome['metrics']['pnl'] / volume if volume else None
        publish(progress / f'{entry["candidate"]}.json', json_bytes(row))
        return row
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(execute, entry): entry for entry in plan['candidates']}
        for future in as_completed(futures):
            entry = futures[future]
            try:
                row = future.result()
            except Exception as error:
                row = {'candidate': entry['candidate'], 'status': 'orchestration-failed',
                       'error': {'type': type(error).__name__, 'message': str(error)}}
                publish(progress / f'{entry["candidate"]}.json', json_bytes(row))
            results.append(row)
            print(json.dumps({'candidate': row['candidate'], 'run': row.get('run'), 'status': row['status']}), flush=True)
    results.sort(key=lambda r: r['candidate'])
    baseline = next(row for row in results if row['candidate'] == plan['baseline'])
    comparison = None
    comparison_error = None
    if baseline['status'] == 'completed':
        try:
            comparison = compare(store, [r['run'] for r in results if r['status'] == 'completed'], baseline['run'])
        except ValueError as error:
            comparison_error = str(error)
    else:
        comparison_error = 'No-trade baseline did not complete'
    final = {'finished_utc': utc_now(), 'dataset': DATASET, 'split': 'train', 'workers': workers,
             'results': results, 'comparison': comparison, 'comparison_error': comparison_error,
             'runtime_note': 'Concurrent wall time is not a single-worker benchmark.',
             'all_completed': all(r['status'] == 'completed' for r in results) and comparison_error is None}
    publish(directory / 'results.json', json_bytes(final))
    return final


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=DEFAULT_ROOT)
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('prepare')
    runner = commands.add_parser('run')
    runner.add_argument('--workers', type=int, default=8)
    args = parser.parse_args()
    root = args.root.resolve()
    sys.path.insert(0, str(root))
    if args.command == 'prepare':
        result = prepare(root)
        print(json.dumps({'inputs': result['input_count'], 'candidates': result['candidate_count'], 'baseline': result['baseline']}))
    else:
        if not 1 <= args.workers <= 64:
            parser.error('--workers must be between 1 and 64')
        result = run(root, args.workers)
        print(json.dumps({'completed': sum(r['status'] == 'completed' for r in result['results']),
                          'all_completed': result['all_completed'], 'comparison_error': result['comparison_error']}))
        if not result['all_completed']:
            raise SystemExit(1)


if __name__ == '__main__':
    main()
