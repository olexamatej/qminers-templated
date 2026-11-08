"""Freeze the predeclared best trade predictor; never opens validation/test."""
import ast
import hashlib
import json
from pathlib import Path

import numpy as np

from experiment_tools import trade_prediction as tp
from experiment_tools.attribution import resolve_attribution
from experiment_tools.models import Candidate
from experiment_tools.store import digest, json_bytes, publish, read_json
from experiment_tools.time_splits import Fold
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy

ROOT = Path(__file__).resolve().parents[2]
EXPERIMENT = Path(__file__).resolve().parent
DATASET = '1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15'
PREFIX = 'r3-trade-history-'


def main():
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    runs = {}
    requests = {}
    targets = None
    plan = None
    rows = {}
    for path in (ROOT / 'experiments/runs').glob('*/request.json'):
        request = read_json(path)
        candidate = request['candidate']
        if not candidate['candidate'].startswith(PREFIX):
            continue
        kind = candidate['params']['MODEL_KIND']
        assert kind not in runs, 'Retain duplicate attempts explicitly before selecting'
        outcome = read_json(path.parent / 'outcome.json')
        assert outcome['status'] == 'completed' and outcome['completed_folds'] == 5
        assert outcome['backend'] == 'simulator._engine_native'
        assert request['dataset']['id'] == DATASET and not request['final']
        assert request['evaluation']['fit'] == tp.RECIPE
        if plan is None:
            plan = request['evaluation']['plan_sha256']
        assert request['evaluation']['plan_sha256'] == plan
        predictions = []
        for number in range(1, 6):
            folder = path.parent / 'folds' / str(number)
            fit = read_json(folder / 'fit.json')
            metadata = read_json(folder / 'metadata.json')
            result = read_json(folder / 'result.json')
            assert metadata['backend'] == 'simulator._engine_native'
            assert result['pnl'] == result['fills'] == result['traded_volume'] == result['breach_penalty'] == 0
            assert fit['information_intervals_contained'] and fit['export_max_abs_error'] <= 1e-8
            lo, hi = fit['fold']['training'][0]
            assert lo <= fit['feature_information_start_us'] < fit['label_information_end_us'] < hi
            prediction = read_json(folder / 'prediction.json')
            expected = outcome['folds'][number - 1]['output_sha256']['prediction.json']
            assert digest(folder / 'prediction.json') == expected
            assert prediction['last_sample_us'] + 105000 < fit['fold']['validation'][1]
            predictions.append(prediction)
        target_ids = [(p['samples'], p['target_sha256'], p['first_sample_us'], p['last_sample_us'])
                      for p in predictions]
        if targets is None:
            targets = target_ids
        assert target_ids == targets, 'Models must be scored on identical labels'
        n = sum(p['samples'] for p in predictions)
        rows[kind] = {
            'run': path.parent.name, 'samples': n,
            'log_loss': sum(p['log_loss_sum'] for p in predictions) / n,
            'fold_log_loss': [p['log_loss'] for p in predictions],
            'mean_fold_auc': {head: float(np.mean([p['heads'][head]['auc'] for p in predictions]))
                              for head in ('buy', 'sell', 'any')},
            'brier': {head: sum(p['heads'][head]['brier'] * p['samples'] for p in predictions) / n
                      for head in ('buy', 'sell', 'any')},
            'observed_rate': {head: sum(p['heads'][head]['observed'] * p['samples'] for p in predictions) / n
                              for head in ('buy', 'sell', 'any')},
            'predicted_rate': {head: sum(p['heads'][head]['predicted'] * p['samples'] for p in predictions) / n
                               for head in ('buy', 'sell', 'any')},
            'runtime_seconds': outcome['runtime_seconds'],
        }
        runs[kind], requests[kind] = path.parent, request
    assert set(rows) == set(tp.KINDS)
    winner = min(rows, key=lambda kind: rows[kind]['log_loss'])
    improvements = {}
    for baseline in ('constant', 'markov'):
        improvements[baseline] = {
            'relative_log_loss_reduction': 1 - rows[winner]['log_loss'] / rows[baseline]['log_loss'],
            'positive_folds': sum(a < b for a, b in zip(rows[winner]['fold_log_loss'],
                                                       rows[baseline]['fold_log_loss']))}
    passed = all(p['relative_log_loss_reduction'] >= .01 and p['positive_folds'] >= 3
                 for p in improvements.values())
    target = EXPERIMENT / 'frozen'
    target.mkdir(exist_ok=False)
    candidate = Candidate.model_validate(requests[winner]['candidate'])
    assert digest(ROOT / candidate.strategy) == candidate.source_sha256[candidate.strategy]
    data = ROOT / 'data/snapshots' / (DATASET + '.csv')
    assert digest(data) == DATASET
    training = target / 'training'
    tp.prepare(data, training, 1095, 3600000000, candidate)
    strategy = load_strategy_from_file(ROOT / candidate.strategy, parameters={'MODEL_KIND': winner})
    tp.fit(Fold('expanding', 0, ((1095, 3600000000),), (3600000000, 3600000000)),
           training, target, strategy)
    source = (ROOT / candidate.strategy).read_text()
    tree = ast.parse(source)
    replacements = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            names = [t.id for t in node.targets if isinstance(t, ast.Name)]
            if names == ['MODEL_ARTIFACT']:
                replacements[node.lineno] = '    MODEL_ARTIFACT = ' + repr(strategy.MODEL_ARTIFACT)
            elif names == ['RECORD_PREDICTIONS']:
                replacements[node.lineno] = '    RECORD_PREDICTIONS = False'
    lines = source.splitlines()
    for number, value in replacements.items():
        lines[number - 1] = value
    exported = '\n'.join(lines) + '\n'
    exported = exported.replace("def __init__(self, MODEL_KIND='logistic'):",
                                "def __init__(self, MODEL_KIND=" + repr(winner) + "):")
    exported = exported.replace("    MODEL_KIND = 'logistic'", "    MODEL_KIND = " + repr(winner))
    path = target / 'predictor.py'
    publish(path, exported.encode())
    assert path.stat().st_size <= 1024 * 1024
    deployed = load_strategy_from_file(path)
    # Score collection is enabled only for this parity audit, not in the exported defaults.
    deployed.RECORD_PREDICTIONS = True
    strategy.RECORD_PREDICTIONS = True

    class Relay(BaseStrategy):
        def on_order_book_change(self, snapshot, trades):
            now = self.now_us()
            strategy.update(now, trades)
            deployed.update(now, trades)

    config = SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100,
                              max_potential_position=1000, position_breach_penalty_per_second=10000.)
    engine = ExchangeSimulator(Relay(), config)
    result = engine.run(data, start_us=1095, end_us=3600000000)
    assert result.pnl == result.fills == result.traded_volume == result.breach_penalty == 0
    assert deployed.sample_times == strategy.sample_times
    assert deployed.probability_rows == strategy.probability_rows
    assert deployed.trade_events == strategy.trade_events
    assert engine.last_event_us < 3600000000
    assert digest(data) == DATASET
    summary = {
        'attribution': resolve_attribution(ROOT).model_dump(), 'dataset_id': DATASET,
        'models': rows, 'selected': winner, 'improvements': improvements,
        'predeclared_criterion_passed': passed, 'plan_sha256': plan,
        'selection': 'Lowest pooled development log loss among the four registered models',
        'scope': 'R3 train only; all market takers are an anonymous bot proxy',
        'predictor_sha256': digest(path), 'predictor_bytes': path.stat().st_size,
        'freeze_script_sha256': digest(__file__), 'fold_fit_training_only_assertions': True,
        'full_train_export_parity_samples': len(strategy.sample_times),
        'parity_prediction_sha256': hashlib.sha256(strategy.probability_rows.tobytes()).hexdigest(),
        'final_fitted_model_oos_claim': False, 'validation_or_test_opened': False,
    }
    publish(target / 'summary.json', json_bytes(summary))
    # Arrays are disposable training cache; keep the small extraction receipt and frozen fit.
    (training / 'training.npz').unlink()
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
