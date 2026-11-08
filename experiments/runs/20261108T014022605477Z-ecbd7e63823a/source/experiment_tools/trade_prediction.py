"""Prefix-only fitting and native callback scoring of trade-history probabilities."""
import ast
import hashlib
from pathlib import Path

import numpy as np

from .store import digest, json_bytes, publish, read_json

RECIPE = 'trade-history-v1'
KINDS = ('constant', 'markov', 'logistic', 'tree')


def validate_source(source):
    tree = ast.parse(source)
    classes = [node for node in tree.body if isinstance(node, ast.ClassDef)]
    if len(classes) != 1 or classes[0].name != 'TradeHistoryPredictor':
        raise ValueError('Trade-history fitting requires the standalone predictor source')
    methods = {node.name for node in classes[0].body if isinstance(node, ast.FunctionDef)}
    if not {'update', 'features', 'predict_proba'}.issubset(methods):
        raise ValueError('Missing streaming predictor interface')


def validate_parameters(params):
    if set(params) - {'MODEL_KIND'} or params.get('MODEL_KIND', 'logistic') not in KINDS:
        raise ValueError('Only the four registered MODEL_KIND settings are supported')


def labels(times, events, delay=5000, horizon=100000):
    """Bit 0: any buy; bit 1: any sell in (t+delay,t+delay+horizon]."""
    result = np.zeros(len(times), dtype=np.int64)
    for sign, bit in ((1, 1), (-1, 2)):
        trade_times = events[events[:, 1] == sign, 0].astype(np.int64)
        count = (np.searchsorted(trade_times, times + delay + horizon, side='right')
                 - np.searchsorted(trade_times, times + delay, side='right'))
        result |= (count > 0).astype(np.int64) * bit
    return result


def prepare(data_path, directory, start_us, end_us, candidate):
    from simulator.main import load_strategy_from_file
    from simulator.simulator import ExchangeSimulator, SimulationConfig
    validate_parameters(candidate.params)
    strategy = load_strategy_from_file(candidate.strategy, parameters=candidate.params)
    strategy.COLLECT = True
    strategy.RECORD_PREDICTIONS = False
    config = SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100,
                              max_potential_position=1000, position_breach_penalty_per_second=10000.)
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    engine = ExchangeSimulator(strategy, config)
    result = engine.run(data_path, start_us=start_us, end_us=end_us)
    assert result.pnl == result.fills == result.traded_volume == result.breach_penalty == 0
    times = np.asarray(strategy.sample_times)
    information_start = np.asarray(strategy.information_starts)
    x = np.asarray(strategy.feature_rows).reshape(-1, len(strategy.FEATURE_NAMES))
    events = np.asarray(strategy.trade_events).reshape(-1, 4)
    information_end = times + strategy.DELAY_US + strategy.HORIZON_US
    available = information_end <= engine.last_event_us
    y = labels(times, events, strategy.DELAY_US, strategy.HORIZON_US)
    assert len(x) == len(y) == len(times)
    assert np.isfinite(x).all()
    directory.mkdir(parents=True, exist_ok=True)
    np.savez(directory / 'training.npz', x=x, y=y, times=times,
             information_start=information_start, information_end=information_end, available=available)
    publish(directory / 'extraction.json', json_bytes({
        'backend': ExchangeSimulator.__module__, 'window_us': [start_us, end_us],
        'observed_end_us': engine.last_event_us, 'samples': len(times), 'trade_events': len(events),
        'feature_names': list(strategy.FEATURE_NAMES), 'strategy_sha256': digest(candidate.strategy),
        'label': '(t+5000,t+105000]: 0 none, 1 buy only, 2 sell only, 3 both',
        'training_sha256': digest(directory / 'training.npz')}))


def fit(fold, cache, directory, strategy):
    from sklearn.linear_model import LogisticRegression
    from sklearn.tree import DecisionTreeClassifier
    z = np.load(cache / 'training.npz')
    mask = fold.training_mask(z['information_start'], z['information_end']) & z['available']
    x, y = z['x'][mask], z['y'][mask]
    if len(y) < 1000 or len(np.unique(y)) != 4:
        raise ValueError('Insufficient prefix training examples/classes')
    kind = strategy.MODEL_KIND
    if kind not in KINDS:
        raise ValueError('Unknown trade predictor')
    if kind == 'constant':
        probabilities = (np.bincount(y, minlength=4) + 1.) / (len(y) + 4.)
        artifact = {'kind': kind, 'probabilities': probabilities.tolist()}
        expected = np.tile(probabilities, (len(x), 1))
    elif kind == 'markov':
        table = []
        for sign in (-1, 0, 1):
            selected = y[x[:, 0] == sign]
            table.append(((np.bincount(selected, minlength=4) + 1.) / (len(selected) + 4.)).tolist())
        artifact = {'kind': kind, 'probabilities': table}
        expected = np.asarray(table)[x[:, 0].astype(int) + 1]
    elif kind == 'logistic':
        mean, scale = x.mean(axis=0), np.maximum(x.std(axis=0), 1e-6)
        model = LogisticRegression(C=1., max_iter=1000, tol=1e-6, solver='lbfgs')
        model.fit((x - mean) / scale, y)
        if np.max(model.n_iter_) >= 1000:
            raise ValueError('Logistic fit failed to converge')
        coef = model.coef_ / scale
        artifact = {'kind': kind, 'coef': coef.tolist(),
                    'intercept': (model.intercept_ - coef @ mean).tolist()}
        expected = model.predict_proba((x - mean) / scale)
    else:
        model = DecisionTreeClassifier(max_depth=6, min_samples_leaf=200, random_state=0)
        model.fit(x, y)
        tree = model.tree_
        probabilities = tree.value[:, 0, :]
        probabilities = probabilities / probabilities.sum(axis=1, keepdims=True)
        artifact = {'kind': kind, 'left': tree.children_left.tolist(), 'right': tree.children_right.tolist(),
                    'feature': tree.feature.tolist(), 'threshold': tree.threshold.tolist(),
                    'probabilities': probabilities.tolist()}
        expected = model.predict_proba(x)
    strategy.MODEL_ARTIFACT = artifact
    # Verify deployment inference against the fitted model on a bounded prefix-only sample.
    indices = np.linspace(0, len(x) - 1, min(2000, len(x))).astype(int)
    actual = np.asarray([strategy.predict_proba(row) for row in x[indices]])
    error = float(np.max(abs(actual - expected[indices])))
    if error > 1e-8:
        raise ValueError('Exported prediction parity failed')
    result = {'mode': RECIPE, 'kind': kind, 'artifact': artifact, 'fold': fold.to_dict(),
              'training_rows': len(y), 'class_counts': np.bincount(y, minlength=4).tolist(),
              'feature_names': list(strategy.FEATURE_NAMES), 'export_max_abs_error': error,
              'mask_sha256': hashlib.sha256(np.packbits(mask).tobytes()).hexdigest(),
              'feature_information_start_us': int(z['information_start'][mask].min()),
              'label_information_end_us': int(z['information_end'][mask].max()),
              'first_training_sample_us': int(z['times'][mask].min()),
              'last_training_sample_us': int(z['times'][mask].max()),
              'information_intervals_contained': True,
              'extraction': read_json(cache / 'extraction.json')}
    publish(directory / 'fit.json', json_bytes(result))
    return result


def apply(strategy, fitted):
    if fitted['mode'] != RECIPE or fitted['kind'] != strategy.MODEL_KIND:
        raise ValueError('Trade model artifact mismatch')
    if fitted['feature_names'] != list(strategy.FEATURE_NAMES):
        raise ValueError('Trade model feature order mismatch')
    strategy.MODEL_ARTIFACT = fitted['artifact']


def score(times, probabilities, events, information_starts, interval, observed_end):
    from sklearn.metrics import log_loss, roc_auc_score
    times = np.asarray(times)
    probabilities = np.asarray(probabilities).reshape(-1, 4)
    mask = ((np.asarray(information_starts) >= interval[0])
            & (times + 105000 < interval[1]) & (times + 105000 <= observed_end))
    y, p = labels(times, events)[mask], probabilities[mask]
    if not len(y) or not np.isfinite(p).all() or (p < 0).any():
        raise ValueError('Invalid prediction scores')
    if not np.allclose(p.sum(axis=1), 1.):
        raise ValueError('Class probabilities must sum to one')
    nll = float(log_loss(y, p, labels=[0, 1, 2, 3]))
    output = {'samples': len(y), 'log_loss': nll, 'log_loss_sum': nll * len(y),
              'class_counts': np.bincount(y, minlength=4).tolist(),
              'first_sample_us': int(times[mask].min()), 'last_sample_us': int(times[mask].max()),
              'prediction_sha256': hashlib.sha256(p.tobytes()).hexdigest(),
              'target_sha256': hashlib.sha256(y.tobytes()).hexdigest(), 'heads': {}}
    for name, target, forecast in (
        ('buy', (y & 1) != 0, p[:, 1] + p[:, 3]),
        ('sell', (y & 2) != 0, p[:, 2] + p[:, 3]), ('any', y != 0, 1 - p[:, 0])):
        bins = []
        for index in range(10):
            selected = np.minimum((forecast * 10).astype(int), 9) == index
            if selected.any():
                bins.append({'bin': index, 'samples': int(selected.sum()),
                             'predicted': float(forecast[selected].mean()),
                             'observed': float(target[selected].mean())})
        output['heads'][name] = {
            'auc': float(roc_auc_score(target, forecast)) if len(np.unique(target)) == 2 else None,
            'brier': float(np.mean((forecast - target) ** 2)),
            'predicted': float(forecast.mean()), 'observed': float(target.mean()), 'calibration': bins}
    return output


def finish(strategy, fold, observed_end):
    events = np.asarray(strategy.trade_events).reshape(-1, 4)
    return score(strategy.sample_times, strategy.probability_rows, events,
                 strategy.information_starts, fold.validation, observed_end)
