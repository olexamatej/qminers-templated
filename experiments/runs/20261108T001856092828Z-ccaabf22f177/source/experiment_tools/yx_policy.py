"""Fold-prefix reference scales for historical HB5 policy probes; no forecast refit."""
import ast
import hashlib
import numpy as np
from .hb25 import FEATURES, save
from .store import read_json

RECIPE = 'yx-policy-v1'
FIELDS = ('SIGMA_REF', 'PRED_REF', 'DRIFT_REF', 'DEPTH_P25', 'DEPTH_P10', 'PRED_P25',
          'PRED_P75', 'PRED_P90', 'VOL_P75', 'VOL_P90', 'FLOW_P75', 'FLOW_P90', 'LOSS_VAR')


def validate_source(source):
    tree = ast.parse(source)
    node = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == '_features')
    if hashlib.sha256(ast.dump(node, include_attributes=False).encode()).hexdigest() != '620bbb2752228f7b03c64c9d2fda6878b9c01de52d7749df03badff790e5e06f':
        raise ValueError('Policy recipe requires the unchanged HB25 feature computation')


def fit(fold, cache, directory, strategy):
    if tuple(strategy.FEATS) != FEATURES or strategy.COEF2 is not None:
        raise ValueError('Policy calibration requires historical single HB25 forecast')
    z = np.load(cache / 'labels.npz')
    mask = fold.training_mask(z['information_start'], z['information_end']) & z['label_available']
    if mask.sum() < 100:
        raise ValueError('Policy scale fit needs at least 100 fully contained samples')
    x = np.load(cache / 'features.npy', mmap_mode='r')[mask]
    y = z['y'][mask]
    pred = strategy.INTERCEPT + x[:, 1:] @ np.asarray(strategy.COEF)
    if not np.isfinite(x).all() or not np.isfinite(pred).all() or not np.isfinite(y).all():
        raise ValueError('Nonfinite prefix calibration data')
    vol = abs(x[:, 8])
    depth = np.minimum(np.expm1(x[:, 22]), np.expm1(x[:, 23]))
    flow = abs(x[:, 6])
    values = {'SIGMA_REF': max(.1, float(np.sqrt(np.mean(vol ** 2)))),
              'PRED_REF': max(.1, float(np.mean(abs(pred)))),
              'DRIFT_REF': max(.5, float(np.quantile(abs(x[:, 9]), .75))),
              'DEPTH_P25': max(1., float(np.quantile(depth, .25))),
              'DEPTH_P10': max(1., float(np.quantile(depth, .1))),
              'PRED_P25': max(.01, float(np.quantile(abs(pred), .25))),
              'LOSS_VAR': max(.25, float(np.var(y - pred)))}
    for name, data in [('PRED', abs(pred)), ('VOL', vol), ('FLOW', flow)]:
        for suffix, q in [('P75', .75), ('P90', .9)]:
            values[name + '_' + suffix] = max(.01, float(np.quantile(data, q)))
    result = {'mode': RECIPE, 'values': values, 'training_rows': int(mask.sum()),
              'mask_sha256': hashlib.sha256(np.packbits(mask).tobytes()).hexdigest(),
              'first_training_us': int(z['ts'][mask].min()), 'last_training_us': int(z['ts'][mask].max()),
              'information_start_us': int(z['information_start'][mask].min()),
              'information_end_us': int(z['information_end'][mask].max()),
              'information_intervals_contained': True, 'fold': fold.to_dict(),
              'forecast': {'coef': list(strategy.COEF), 'intercept': strategy.INTERCEPT,
                           'provenance': 'historical HB5, available at R2 train start 67us'},
              'weighting': 'event-weighted fit-prefix observations; EWMA policy warm starts at prefix reference',
              'extraction': read_json(cache / 'extraction.json')}
    save(directory / 'fit.json', result)
    return result


def apply(strategy, fitted):
    if fitted['mode'] != RECIPE or set(fitted['values']) != set(FIELDS):
        raise ValueError('Invalid policy scale artifact')
    for name, value in fitted['values'].items():
        if not np.isfinite(value) or value <= 0:
            raise ValueError('Invalid policy reference scale')
        setattr(strategy, name, value)
