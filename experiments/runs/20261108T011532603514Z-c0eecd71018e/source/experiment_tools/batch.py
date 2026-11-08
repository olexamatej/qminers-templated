"""Bounded parallel development evaluations, each with its own frozen records."""

from concurrent.futures import ThreadPoolExecutor

from .evaluation import run_evaluation
from .store import read_json


def run_batch(store, *, configs, attribution, workers=2, timeout=900):
    if not 1 <= workers <= 32:
        raise ValueError('Workers must be between 1 and 32')
    if not configs:
        raise ValueError('Batch needs at least one candidate config')

    def evaluate(config):
        try:
            run = run_evaluation(store, config=config, attribution=attribution, timeout=timeout, fold_workers=1)
            return {'config': str(config), 'run': run,
                    'outcome': read_json(store.run_dir(run) / 'outcome.json')}
        except (ValueError, OSError, KeyError) as error:
            return {'config': str(config), 'error': {'type': type(error).__name__, 'message': str(error)}}

    # Only the orchestration uses threads; each evaluation runs in a fresh process.
    with ThreadPoolExecutor(max_workers=workers) as pool:
        runs = list(pool.map(evaluate, configs))
    failed = sum(row.get('outcome', {}).get('status') != 'completed' for row in runs)
    return {'runs': runs, 'completed': len(runs) - failed, 'failed': failed}
