"""Generate the thirteen frozen-contract standalone HMM sources, without fitting.

Implementation: Dominik Huml / gpt-6-astra / high.
Cold start uses model.prior; IID uses occupancy even on its first observation.
A long callback gap causes one transition, not synthetic intermediate updates.
"""
import argparse
import ast
import hashlib
import json
import math
from pathlib import Path

PARENT_SHA256 = '03a46317e4158b23f84b2a0737db89d08252359d8e38191bdf4463c9ea6b0b0c'
VARIANTS = ('full', 'a01_one_state', 'a02_iid', 'a03_hard', 'a04_no_intercept',
            'a05_no_gain', 'a06_passive_only', 'a07_takes_only', 'a08_no_price',
            'a09_no_flow_depth', 'a10_two_states')
HERE = Path(__file__).resolve().parent


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def validate_model(name, model):
    k = 1 if name == 'a01_one_state' else 2 if name == 'a10_two_states' else 3
    dims = [3, 4, 5] if name == 'a08_no_price' else [0, 1, 2, 3] if name == 'a09_no_flow_depth' else list(range(6))
    if model['n_states'] != k or model['dims'] != dims:
        raise ValueError(f'{name}: wrong state count or dimensions')
    for flag, expected in [('iid', name == 'a02_iid'), ('hard', name == 'a03_hard'),
                           ('passive', name != 'a07_takes_only'), ('takes', name != 'a06_passive_only')]:
        if model[flag] is not expected:
            raise ValueError(f'{name}: wrong {flag} flag')

    def vector(values, size, field, positive=False, probability=False):
        if len(values) != size or any(isinstance(v, bool) or not isinstance(v, (int, float))
                                     or not math.isfinite(v) for v in values):
            raise ValueError(f'{name}: invalid {field}')
        if positive and any(v <= 0 for v in values):
            raise ValueError(f'{name}: nonpositive {field}')
        if probability and (any(v < 0 for v in values) or not math.isclose(sum(values), 1.0, abs_tol=1e-9)):
            raise ValueError(f'{name}: unnormalized {field}')

    vector(model['center'], 6, 'center')
    vector(model['scale'], 6, 'scale')
    if any(v < 0 for v in model['scale']):
        raise ValueError(f'{name}: negative scale')
    for field, width in [('means', len(dims)), ('vars', len(dims)), ('transition', k)]:
        if len(model[field]) != k:
            raise ValueError(f'{name}: invalid {field} rows')
        for row in model[field]:
            vector(row, width, field, positive=field == 'vars', probability=field == 'transition')
    for field in ('prior', 'occupancy'):
        vector(model[field], k, field, probability=True)
    if any(abs(p - 1 / k) > 1e-9 for p in model['prior']):
        raise ValueError(f'{name}: cold prior must be uniform')
    for field, low, high in [('calibration_a', -.5, .5), ('calibration_b', 0, 2)]:
        vector(model[field], k, field)
        if any(v < low or v > high for v in model[field]):
            raise ValueError(f'{name}: out-of-bounds {field}')
    if name == 'a04_no_intercept' and any(model['calibration_a']):
        raise ValueError('no-intercept calibration must have a=0')
    if name == 'a05_no_gain' and any(v != 1 for v in model['calibration_b']):
        raise ValueError('no-gain calibration must have b=1')


def replace_once(source, old, new):
    if source.count(old) != 1:
        raise ValueError('frozen baseline integration anchor mismatch')
    return source.replace(old, new, 1)


def generate_source(baseline, model, enabled=True):
    literal = repr({key: model[key] for key in sorted(model)})
    source = replace_once(baseline, 'from math import ceil, floor, log1p, sqrt, tanh',
                          'from math import ceil, exp, floor, log, log1p, sqrt, tanh')
    source = replace_once(source, 'class InsertFairMM(BaseStrategy):',
                          'class InsertFairMM(BaseStrategy):\n'
                          f'    HMM_ON = {int(enabled)}\n'
                          f'    HMM_PASSIVE = {int(model["passive"])}\n'
                          f'    HMM_TAKES = {int(model["takes"])}\n'
                          f'    HMM_MODEL = {literal}\n')
    source = replace_once(source, '        super().__init__()\n',
                          '        super().__init__()\n        self._hmm_init()\n')
    source = replace_once(source, '        self.pred = pred\n',
                          '        base_pred = pred\n'
                          '        calibrated_pred = pred\n'
                          '        if self.HMM_ON:\n'
                          '            calibrated_pred = self._hmm_prediction(now, x, a1 - b1, bq, aq, base_pred)\n'
                          '            if self.HMM_PASSIVE:\n'
                          '                pred = calibrated_pred\n'
                          '        self.pred = pred\n')
    source = replace_once(source, '            pt = pred\n',
                          '            pt = calibrated_pred if self.HMM_ON and self.HMM_TAKES else base_pred\n')
    source += '\n' + (HERE / 'hmm_runtime.txt').read_text()
    ast.parse(source)
    return source.encode()


def build(models_path, out, baseline_path=HERE / 'baseline.py'):
    baseline_bytes = Path(baseline_path).read_bytes()
    if sha256(baseline_bytes) != PARENT_SHA256:
        raise ValueError('baseline SHA256 differs from frozen contract')
    baseline = baseline_bytes.decode()
    model_bytes = Path(models_path).read_bytes()
    models = json.loads(model_bytes)
    if set(models) != set(VARIANTS):
        raise ValueError('models must contain full and exactly the ten contract ablations')
    for name in VARIANTS:
        validate_model(name, models[name])
    for name in ('a06_passive_only', 'a07_takes_only'):
        for key in models['full']:
            if key not in ('passive', 'takes') and models[name][key] != models['full'][key]:
                raise ValueError(f'{name}: must reuse full fitted parameters')
    sources = {'baseline': baseline_bytes, 'disabled': generate_source(baseline, models['full'], False)}
    sources.update((name, generate_source(baseline, models[name])) for name in VARIANTS)
    manifest = {'schema_version': 1, 'baseline_name': 'baseline',
                'parent_source_sha256': PARENT_SHA256, 'models_sha256': sha256(model_bytes), 'variants': []}
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for name, data in sources.items():
        filename = name + '.py'
        (out / filename).write_bytes(data)
        manifest['variants'].append({'name': name, 'file': filename, 'sha256': sha256(data)})
    (out / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--models', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--baseline', type=Path, default=HERE / 'baseline.py')
    args = parser.parse_args()
    build(args.models, args.out, args.baseline)


if __name__ == '__main__':
    main()
