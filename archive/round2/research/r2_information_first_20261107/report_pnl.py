"""Rebuild separate continuous-tape and reset-section views from runner records."""
import csv
import json
from pathlib import Path

LEDGER = Path('research/r2_run_ledger_20261107/ledger.csv')
OUTPUT = Path('research/r2_information_first_20261107/pnl-views.json')
AUTH = 'experiments/evidence/r2-jump-risk/full-tape-authorization.json'


def summarize(request, outcome, baselines):
    dataset = request['dataset']
    candidate = request['candidate']
    evaluation = request.get('evaluation', {})
    folds = [
        {'fold': fold['fold'], 'interval_us': fold['validation'],
         'pnl': fold['metrics']['pnl'], 'account_mode': 'independent-reset-replay'}
        for fold in outcome.get('folds', [])
    ]
    aggregate = None
    if outcome.get('status') == 'completed' and folds:
        aggregate = sum(fold['pnl'] for fold in folds)
        if abs(aggregate - outcome['metrics']['pnl']) > 1e-6:
            raise ValueError('Section aggregate differs from recorded fold PnL')
        if len(folds) != len(evaluation['folds']):
            raise ValueError('Completed result is missing planned folds')
    strategy = candidate['strategy']
    return {
        'run': request['id'], 'candidate': candidate['candidate'],
        'strategy': strategy,
        'strategy_source_sha256': candidate.get('source_sha256', {}).get(strategy),
        'dataset_sha256': dataset['id'],
        'request': f"experiments/runs/{request['id']}/request.json",
        'comparison_baseline_runs': baselines,
        'full_tape': {
            'pnl': None, 'status': 'unavailable',
            'interval_us': [dataset['first_us'], dataset['last_us'] + 1],
            'account_mode': 'one-continuous-replay',
            'reason': 'No matched continuous replay for this captured policy/fit. '
                      'Authorized remote API currently supports train expanding folds only.',
            'authorization': AUTH, 'independent_holdout': False,
            'planned_fit': 'For R2-refit policies: freeze common hb25-ols-v1 fit on '
                           '[67,3600000000) before the continuous replay; fitted prefix is in-sample. '
                           'Historical fixed-R1 policies require their original frozen fit.',
        },
        'measured_segment': {
            'status': outcome.get('status', 'unavailable'),
            'protocol': evaluation.get('protocol'),
            'account_mode': 'independent-reset-per-fold',
            'measurement': 'standalone-section-replays; not deltas inside a continuous replay',
            'interval_us': [folds[0]['interval_us'][0], folds[-1]['interval_us'][1]] if folds else None,
            'aggregate_pnl': aggregate, 'aggregate_is_continuous_pnl': False,
            'fit': evaluation.get('fit'), 'folds': folds,
        },
    }


def main():
    with LEDGER.open() as source:
        records = list(csv.DictReader(source))
    with LEDGER.with_name('paired.csv').open() as source:
        pairs = list(csv.DictReader(source))
    views = []
    for record in records:
        directory = Path('experiments/runs') / record['run_id']
        request = json.loads((directory / 'request.json').read_text())
        path = directory / 'outcome.json'
        outcome = json.loads(path.read_text()) if path.exists() else {}
        baselines = sorted({pair['reference_run_id'] for pair in pairs
                            if pair['run_id'] == record['run_id']})
        view = summarize(request, outcome, baselines)
        # Reuse historical continuous evidence only for the exact fixed source,
        # dataset, engine sources and economic execution settings.
        if request.get('evaluation', {}).get('fit') == 'fixed':
            history = Path('experiments/r2-20261107-183000z-top-three/runs')
            for previous in sorted(history.glob('full-*/request.json')):
                full_request = json.loads(previous.read_text())
                full_outcome = json.loads(previous.with_name('outcome.json').read_text())
                if full_request['strategy_sha256'] != view['strategy_source_sha256']:
                    continue
                if full_request['dataset'] != view['dataset_sha256']:
                    continue
                captured = request['candidate']['source_sha256']
                engine = {k: v for k, v in full_request['source_sha256'].items()
                          if k.startswith('simulator/')}
                if not engine or any(captured.get(k) != v for k, v in engine.items()):
                    continue
                if any(outcome.get('execution_config', {}).get(k) != v
                       for k, v in full_request['execution_config'].items()):
                    continue
                if full_outcome['status'] != 'completed':
                    continue
                view['full_tape'].update(
                    status='completed-historical-fixed-source',
                    pnl=full_outcome['metrics']['pnl'], reason=None,
                    request=str(previous), outcome=str(previous.with_name('outcome.json')),
                    account_mode=full_request['account_mode'],
                    fit=full_request['fit'])
        views.append(view)
    OUTPUT.write_text(json.dumps({'authorization': AUTH, 'runs': views}, indent=2,
                                 ensure_ascii=False) + '\n')
    print(json.dumps({'runs': len(views),
                      'historical_exact_fixed_source_full_tape': sum(
                          v['full_tape']['pnl'] is not None for v in views),
                      'new_continuous_replays': 0}))


if __name__ == '__main__':
    main()
