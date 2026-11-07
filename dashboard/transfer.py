"""The explicitly authorized Round 2 transfer comparison, separate from split runs.

Manual continuous replays have a different record format from runner evaluations.
Read only this published experiment; never relax the registry's final/test gates.
"""
import csv
import hashlib
import io
import math

from .sources import SERIES_LIMIT, number, read_bytes, read_json

EXPERIMENT = 'r2-20261107-183000z-top-three'
DATASET = '88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'
PROTOCOL = 'user-authorized-full-tape-fixed-policy-v1'
RUN_PREFIX = 'full-20261107T184256Z-'
STRATEGIES = ('hb5', 'v', 'g')
EXECUTION = {'public_depth': 20, 'order_accept_delay_ms': 5, 'max_position': 100,
             'max_potential_position': 1000, 'position_breach_penalty_per_second': 10000.0}


def full_run(base, dataset, strategy):
    """Validate the saved source, completion receipt and full PnL curve together."""
    run_id = RUN_PREFIX + strategy
    directory = base / 'runs' / run_id
    request = read_json(directory / 'request.json')
    outcome = read_json(directory / 'outcome.json')
    result = read_json(directory / 'result.json')
    verification = read_json(directory / 'verification.json')
    if (request['id'] != run_id or request['candidate'] != strategy
            or request['dataset'] != DATASET or request['protocol'] != PROTOCOL
            or not request.get('authorization')
            or request['account_mode'] != 'continuous-flat-start-eof-drain'
            or request['execution_config'] != EXECUTION
            or request['rows'] != dataset['rows']
            or request['first_us'] != dataset['first_us'] or request['last_us'] != dataset['last_us']
            or outcome['status'] != 'completed' or outcome['exit_code'] != 0
            or outcome['backend'] != 'simulator._engine_native'
            or result != outcome['metrics']):
        raise ValueError('Identita nebo dokončení celého replaye nesouhlasí')
    digest = hashlib.sha256(read_bytes(directory / 'strategy.py')).hexdigest()
    if (digest != request['strategy_sha256']
            or verification['source_hash_verified'] is not True
            or verification['data_hash_verified_before_and_after'] is not True
            or verification['result_matches_last_pnl'] is not True
            or verification['measured_events'] != dataset['rows']
            or verification['progress_total'] != dataset['rows']
            or verification['progress_percent'] != 100):
        raise ValueError('Ověření zdroje nebo úplnosti replaye nesouhlasí')
    metrics = {key: number(result[key]) for key in
               ('pnl', 'breach_penalty', 'fills', 'traded_volume', 'inventory')}
    reader = csv.DictReader(io.StringIO(read_bytes(directory / 'pnl.csv', SERIES_LIMIT).decode()))
    curve, peak, drawdown, previous = [], 0.0, 0.0, -1.0
    for row in reader:
        elapsed, pnl = float(row['elapsed_s']), float(row['pnl'])
        number(elapsed)
        number(pnl)
        if not previous < elapsed or len(curve) >= 500000:
            raise ValueError('Neplatné časy PnL')
        peak = max(peak, pnl)
        drawdown = max(drawdown, peak - pnl)
        curve.append([elapsed, pnl, pnl - peak])
        previous = elapsed
    duration = (dataset['last_us'] - dataset['first_us']) / 1e6
    if (not curve or curve[0] != [0.0, 0.0, 0.0] or curve[-1][1] != metrics['pnl']
            or not math.isclose(curve[-1][0], duration, abs_tol=1e-6)
            or not math.isclose(drawdown, number(verification['drawdown_sampled']), abs_tol=1e-6)):
        raise ValueError('Křivka PnL nesouhlasí s výsledkem')
    return {
        'id': run_id, 'strategy': strategy.upper(), 'metrics': {**metrics, 'drawdown_sampled': drawdown},
        'runtime_seconds': number(outcome['runtime_seconds']), 'finished_utc': outcome['finished_utc'],
        'author': request['attribution'], 'strategy_sha256': digest,
        'execution_config': request['execution_config'], 'curve': curve,
        'source': f'experiments/{EXPERIMENT}/runs/{run_id}/result.json',
    }


def load_transfer(sources):
    """Return available evidence and explicit errors; missing results stay missing."""
    base = sources.base / EXPERIMENT
    dataset = read_json(sources.base / 'datasets' / f'{DATASET}.json')
    if dataset['id'] != DATASET:
        raise ValueError('Nesouhlasí dataset Round 2')
    result = {'experiment': EXPERIMENT, 'dataset': DATASET, 'rows': dataset['rows'],
              'duration_seconds': (dataset['last_us'] - dataset['first_us']) / 1e6,
              'report': f'experiments/{EXPERIMENT}/README.md', 'runs': [], 'folds': [], 'errors': []}
    for strategy in STRATEGIES:
        try:
            result['runs'].append(full_run(base, dataset, strategy))
        except (OSError, ValueError, KeyError, TypeError, UnicodeError) as error:
            result['errors'].append(f'{strategy.upper()}: {error}')
    # This separate comparison is train-only refitting with five reset accounts.
    try:
        comparison = read_json(base / 'comparison.json')
        if comparison['context']['dataset'] != DATASET or comparison['context']['protocol'] != 'expanding-walk-forward-v1':
            raise ValueError('Nesouhlasí protokol walk-forward')
        for row in comparison['rows']:
            strategy = row['candidate'].removeprefix(EXPERIMENT + '-')
            if strategy not in STRATEGIES or len(row['folds']) != 5:
                raise ValueError('Neplatný kandidát nebo počet foldů')
            result['folds'].append({'strategy': strategy.upper(), 'run': row['run'],
                                    'pnl': number(row['metrics']['pnl']),
                                    'penalty': number(row['metrics']['breach_penalty']),
                                    'pnl_by_fold': [number(f['pnl']) for f in row['folds']]})
    except (OSError, ValueError, KeyError, TypeError) as error:
        result['folds'] = []
        result['errors'].append(f'Walk-forward: {error}')
    return result
