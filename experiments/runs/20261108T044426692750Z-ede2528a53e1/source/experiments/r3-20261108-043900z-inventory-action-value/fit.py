"""Fit the preregistered fixed action model on the initial train prefix."""
import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PREFIX_END = 1_350_000_684


def fit(x, y):
    assert len(x) >= 50 and np.isfinite(x).all() and np.isfinite(y).all()
    mu = x.mean(axis=0)
    scale = x.std(axis=0)
    scale[scale < 1e-10] = 1
    z = np.column_stack((np.ones(len(x)), (x - mu) / scale))
    ridge = np.eye(z.shape[1]) * 32
    ridge[0, 0] = 0
    beta = np.linalg.solve(z.T @ z + ridge, z.T @ y)
    return {'AV_MU': mu.tolist(), 'AV_SCALE': scale.tolist(), 'AV_BETA': beta.tolist()}


def predict(model, x):
    z = (x - model['AV_MU']) / model['AV_SCALE']
    return model['AV_BETA'][0] + z @ np.array(model['AV_BETA'][1:])


def main():
    assert not (HERE / 'fit.json').exists(), 'Preserve the frozen fit.'
    a = np.load(HERE / 'dataset.npz')
    x, y, times, ends = (a[k] for k in ('x', 'y', 'time_us', 'information_end_us'))
    assert np.all(ends < PREFIX_END) and np.all(ends > times)
    split = int(PREFIX_END * .75)
    train, check = ends < split, times >= split
    inner = fit(x[train], y[train])
    pred = predict(inner, x[check])
    selected = pred > .5
    reverse = pred < -.5
    diagnostic = {'scope': 'initial-prefix chronological selector diagnostic; base HB25/FV uses full prefix',
        'training_rows': int(train.sum()), 'check_rows': int(check.sum()),
        'prediction_correlation': float(np.corrcoef(pred, y[check])[0, 1]),
        'always_flatten_mean_ticks_per_lot': float(y[check].mean()),
        'selected_count': int(selected.sum()),
        'selected_mean_ticks_per_lot': float(y[check][selected].mean()) if selected.any() else None,
        'reversed_count': int(reverse.sum()),
        'reversed_mean_ticks_per_lot': float(y[check][reverse].mean()) if reverse.any() else None,
        'limits': 'Overlapping five-second interventions are not additive policy PnL; only full five-fold replays decide.'}
    model = fit(x, y)
    model.update({'model_available_us': PREFIX_END, 'last_label_us': int(ends.max()),
        'training_rows': len(y), 'feature_order': json.loads((HERE/'dataset.json').read_text())['feature_order'],
        'dataset_sha256': hashlib.sha256((HERE/'dataset.npz').read_bytes()).hexdigest(),
        'ridge': 32, 'margin_ticks_per_lot': .5, 'chronological_diagnostic': diagnostic})
    (HERE / 'fit.json').write_text(json.dumps(model, indent=2) + '\n')
    print(json.dumps(diagnostic, indent=2))


if __name__ == '__main__':
    main()
