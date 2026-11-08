"""Source-owned, raw-unit OLS for the frozen 15-feature IFJ contract."""
import ast
import hashlib
from pathlib import Path

import numpy as np

from .store import digest, json_bytes, read_json

RECIPE = 'ifj-ols-v1'
FEATURES = ('ib1', 'ia1', 'ib2', 'ia2', 'icnt', 'qi', 'qi2', 'qis', 'f100', 'f1s',
            'dm100', 'dm1s', 'dm10s', 'half', 'sp2')
LABEL = {'start_us': 0, 'end_us': 500_000,
         'target': 'mid(t+500000)-recorded_mid(t)', 'warmup_cutoff_us': 60_000_000}
FEATURE_PARAMETERS = {'INS_CLIP': 10.0, 'INS_W1': 100_000, 'INS_W2': 500_000,
                      'TYP_B0': -1.07, 'TYP_A0': 1.04, 'TYP_ALPHA': 0.0002,
                      'REC_GAP_US': 50_000}
METHOD_HASHES = {'__init__': 'e7c8f8abf65a5865b06269d2ac0918f9dd8e8618198b04358d840d830b4bb2ac',
 'on_order_book_change': '631d0b985378f1c060db15d45e4fcd9fefe545e6b1dbe0e06d4e035efa9901f3',
 '_ins': '66d9e18e48d9664e207b1c9a0dad83193ee4cba436b9bda8a1eed21b2a0320de',
 '_features': '8a6548f1da7da9249df764da58bb6f3286d75611009778f343e2380471034a13',
 '_vol': 'd0f2a7f065e5f68e321b94bc6d226178bf56487b2d8c44e59c944498853a7b40',
 '_expo': '1f8fc5546979ae1fc87f542bce2c04fb50af699570dc5e37722b6bdc779b65b7',
 '_side': '2b6ddbd621f3efc968602c6b0c2e6fe63b9dc1f999eeae4b7d65d12f2f7fed41',
 '_take': '493974b939e7699726f5c82a267f2b30d554ff042f92af7db8395dbcfcf66c55',
 '_snipe': 'f5c929f9e4698b054531ceea93402e277498c3e95819a41a91492401d4e45ac4',
 '_cancel_quotes': '322d56458f8e5ab7dfd7bd13df0d253aa96d46478d3e366aef50ea692bd7d63a',
 '_guard': '76bebb4f916afcff27873f2113a76c81b6febd8ae6a7c4d310295ff60e1b1d43',
 '_unwind': 'bfe739ae7e9593bb2ba082a6ee29a1931e68a854b890b8b3d10f9f801dc02769',
 'on_private_order_update': 'e25ac6676dd93cd8c785ed6a896122c845a701158df002a0373ef8d0b9868225',
 'start_recording': 'f3559e1e17a28a7f6ff6404a5d0c30c5316de3db333080d31d60577a41ce68cf',
 'stats': '985b6981a6667cec00a6c511f1ac27eadf45cf05a56adab89159987bf04d9dbd'}
LEARNED_PARAMETERS = ('COEF', 'INTERCEPT', 'COEF_T', 'INTERCEPT_T')
MODULE_HASH = '3dc0c4bd8d1ae2ba0a94e0457ea645c5035b55fc2e3d4528c6c798e533dddf0d'


def _module_hash(tree):
    body = [node for node in tree.body if not isinstance(node, ast.ClassDef)
            and not (isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)
                     and isinstance(node.value.value, str))]
    return hashlib.sha256(ast.dump(ast.Module(body=body, type_ignores=[]),
                                   include_attributes=False).encode()).hexdigest()


def _class(tree):
    classes = [node for node in tree.body if isinstance(node, ast.ClassDef)]
    return classes[0] if len(classes) == 1 else None


def _values(cls, wanted=None):
    wanted = wanted if wanted is not None else {*FEATURE_PARAMETERS, 'FEATURE_NAMES', 'COEF_T', 'FIT_RECIPE', 'FSET'}
    return {target.id: ast.literal_eval(node.value)
            for node in cls.body if isinstance(node, ast.Assign)
            for target in node.targets if isinstance(target, ast.Name) and target.id in wanted}


def validate_source(source):
    tree = ast.parse(source)
    cls = _class(tree)
    if cls is None:
        raise ValueError('IFJ fitting requires one supported standalone strategy class')
    if (_module_hash(tree) != MODULE_HASH or cls.decorator_list or cls.keywords
            or len(cls.bases) != 1 or not isinstance(cls.bases[0], ast.Name)
            or cls.bases[0].id != 'BaseStrategy'):
        raise ValueError('IFJ module or base-class computation changed')
    for node in cls.body:
        if isinstance(node, ast.Assign):
            ast.literal_eval(node.value)
        elif not isinstance(node, ast.FunctionDef):
            raise ValueError('Unsupported IFJ class computation')
    values = _values(cls)
    methods = {node.name: hashlib.sha256(ast.dump(node, include_attributes=False).encode()).hexdigest()
               for node in cls.body if isinstance(node, ast.FunctionDef)}
    if methods != METHOD_HASHES:
        raise ValueError('IFJ feature computation changed; verify a new training recipe')
    if tuple(values.get('FEATURE_NAMES', ())) != FEATURES or 'FSET' in values:
        raise ValueError('IFJ fitter supports only the frozen 15-feature order')
    if any(values.get(name) != value for name, value in FEATURE_PARAMETERS.items()):
        raise ValueError('IFJ feature parameters changed; verify a new training recipe')
    if values.get('COEF_T') is not None:
        raise ValueError('IFJ fitting does not support a separate take forecast')


def validate_parameters(params):
    if any(name in params for name in LEARNED_PARAMETERS):
        raise ValueError('IFJ fitting conflicts with explicit coefficient overrides')
    if any(name in params and params[name] != value for name, value in FEATURE_PARAMETERS.items()):
        raise ValueError('IFJ feature-parameter overrides are unsupported')
    if 'FSET' in params or ('COEF_T' in params and params['COEF_T'] is not None):
        raise ValueError('Unsupported IFJ learned feature contract')
    if 'FIT_RECIPE' in params:
        raise ValueError('Select IFJ fitting through --fit or the source marker, not parameters')


def resolve(source, requested_fit, protocol):
    """Refit only when explicitly selected; preserve the markerless fixed control."""
    tree = ast.parse(source)
    cls = _class(tree)
    markers = [node for node in ast.walk(tree) if isinstance(node, ast.Assign)
               and any(isinstance(target, ast.Name) and target.id == 'FIT_RECIPE'
                       for target in node.targets)]
    marker_stores = [node for node in ast.walk(tree) if isinstance(node, ast.Name)
                     and node.id == 'FIT_RECIPE' and isinstance(node.ctx, ast.Store)]
    if len(marker_stores) != len(markers):
        raise ValueError('Unsupported FIT_RECIPE declaration; use a literal class assignment')
    if markers and (len(markers) != 1 or cls is None or markers[0] not in cls.body):
        raise ValueError('FIT_RECIPE must be literal metadata on one standalone IFJ class')
    marker = ast.literal_eval(markers[0].value) if markers else None
    if marker is None and requested_fit != RECIPE:
        return None
    if marker is not None and marker != RECIPE:
        raise ValueError('Unknown IFJ FIT_RECIPE marker')
    if requested_fit not in ('auto', RECIPE):
        raise ValueError('Explicit fit conflicts with the IFJ source FIT_RECIPE marker')
    if protocol != 'expanding-walk-forward-v1':
        raise ValueError('IFJ full-prefix feature history supports expanding fits only')
    validate_source(source)
    return RECIPE


def _validate_instance(strategy):
    if tuple(strategy.FEATURE_NAMES) != FEATURES or strategy.COEF_T is not None or hasattr(strategy, 'FSET'):
        raise ValueError('Unsupported IFJ instance feature contract')
    if any(getattr(strategy, name) != value for name, value in FEATURE_PARAMETERS.items()):
        raise ValueError('IFJ instance feature parameters differ from the audited contract')


class Recorder:
    """Observe actual source features; fail if record-only code submits an order."""
    def __init__(self, strategy):
        _validate_instance(strategy)
        self.strategy = strategy
        self.last_us = None
        self.original_features = strategy._features
        strategy.QUOTE = strategy.TAKE_TH = strategy.SNIPE = 0
        strategy.start_recording()
        strategy._features = self.features
        strategy.send_order = self.no_order

    def no_order(self, *args, **kwargs):
        raise ValueError('IFJ record-only extraction attempted an order')

    def features(self, now, *args):
        result = self.original_features(now, *args)
        self.last_us = int(now)
        return result

    def save(self, directory, start_us, end_us, source_sha256, params):
        rows = np.asarray(self.strategy.rec, dtype=np.float64)
        mids = np.asarray(self.strategy.rec_mid, dtype=np.float64)
        if not rows.size or not mids.size or self.last_us is None:
            raise ValueError('IFJ extraction has no valid feature rows')
        if rows.ndim != 2 or rows.shape[1] != 5 + len(FEATURES):
            raise ValueError('IFJ recorded feature dimensions changed')
        ts = rows[:, 0].astype(np.int64)
        if np.any(np.diff(ts) < 0) or np.any(np.diff(mids[:, 0]) < 0):
            raise ValueError('IFJ recording callback order is not chronological')
        endpoint = ts + LABEL['end_us']
        indices = np.searchsorted(mids[:, 0], endpoint, side='right') - 1
        if np.any(indices < 0):
            raise ValueError('IFJ labels have no observed starting market state')
        y = mids[indices, 1] - rows[:, 1]
        directory.mkdir(parents=True, exist_ok=True)
        np.save(directory / 'features.npy', rows[:, 5:])
        np.savez(directory / 'labels.npz', ts=ts, y=y,
                 information_start=np.full(len(ts), start_us, dtype=np.int64),
                 information_end=endpoint, label_available=endpoint <= self.last_us)
        receipt = {'recipe': RECIPE, 'source_sha256': source_sha256,
                   'feature_names': list(FEATURES), 'feature_parameters': FEATURE_PARAMETERS,
                   'label': LABEL, 'params': params, 'rows': len(ts),
                   'start_us': start_us, 'end_exclusive_us': end_us,
                   'first_sample_us': int(ts[0]), 'last_sample_us': int(ts[-1]),
                   'last_valid_callback_us': self.last_us,
                   'initialization': 'Training EWMA uses full prefix; scored strategy remains cold-started.'}
        (directory / 'extraction.json').write_bytes(json_bytes(receipt))


def prepare(data, cache, start_us, end_us, candidate):
    # Lazy simulator imports: the captured worker selects/builds its backend first.
    from simulator.main import load_strategy_from_file
    from simulator.simulator import ExchangeSimulator, SimulationConfig
    source = Path(candidate.strategy)
    validate_source(source.read_text())
    validate_parameters(candidate.params)
    recorder = Recorder(load_strategy_from_file(source, parameters=candidate.params))
    config = SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100,
                              max_potential_position=1000, position_breach_penalty_per_second=10000.)
    result = ExchangeSimulator(recorder.strategy, config).run(data, start_us=start_us, end_us=end_us)
    if result.traded_volume or result.fills or recorder.strategy.orders:
        raise ValueError('IFJ record-only replay changed the account')
    recorder.save(cache, start_us, end_us, digest(source), candidate.params)


def fit(fold, cache, directory):
    extraction = read_json(cache / 'extraction.json')
    if fold.method != 'expanding' or len(fold.training) != 1:
        raise ValueError('IFJ fitting requires one expanding prefix')
    lo, hi = fold.training[0]
    if lo != extraction['start_us'] or hi > fold.validation[0]:
        raise ValueError('IFJ training must contain its full feature prefix and precede scoring')
    z = np.load(cache / 'labels.npz')
    x = np.load(cache / 'features.npy', mmap_mode='r')
    if (x.shape != (len(z['ts']), len(FEATURES)) or extraction['label'] != LABEL
            or extraction['recipe'] != RECIPE or tuple(extraction['feature_names']) != FEATURES
            or extraction['feature_parameters'] != FEATURE_PARAMETERS):
        raise ValueError('IFJ training input contract differs from this recipe')
    mask = (fold.training_mask(z['information_start'], z['information_end']) &
            z['label_available'] & (z['ts'] >= LABEL['warmup_cutoff_us']))
    if mask.sum() < len(FEATURES) + 1:
        raise ValueError('IFJ prefix has fewer than 16 causally eligible training rows')
    selected, target = x[mask], z['y'][mask]
    if not np.isfinite(selected).all() or not np.isfinite(target).all():
        raise ValueError('Nonfinite IFJ training inputs')
    matrix = np.column_stack((selected, np.ones(len(selected))))
    beta, _, rank, singular = np.linalg.lstsq(matrix, target, rcond=None)
    result = {'mode': RECIPE, 'feature_names': list(FEATURES),
              'coef': beta[:-1].tolist(), 'intercept': float(beta[-1]),
              'label': LABEL, 'solver': 'numpy.linalg.lstsq', 'rcond': None,
              'target_mean_removed': 0., 'rank': int(rank), 'singular_values': singular.tolist(),
              'training_rows': int(mask.sum()), 'mask_sha256': hashlib.sha256(np.packbits(mask).tobytes()).hexdigest(),
              'first_training_us': int(z['ts'][mask].min()), 'last_training_us': int(z['ts'][mask].max()),
              'information_start_us': int(z['information_start'][mask].min()),
              'information_end_us': int(z['information_end'][mask].max()),
              'information_intervals_contained': True, 'fold': fold.to_dict(), 'extraction': extraction}
    if not np.isfinite(beta).all():
        raise ValueError('Nonfinite IFJ fitted coefficients')
    directory.mkdir(parents=True, exist_ok=True)
    (directory / 'fit.json').write_bytes(json_bytes(result))
    return result


def apply(strategy, fitted):
    if fitted['mode'] != RECIPE or tuple(fitted['feature_names']) != FEATURES or fitted['label'] != LABEL:
        raise ValueError('Unsupported IFJ fitted artifact')
    coef = fitted['coef']
    if len(coef) != len(FEATURES) or not np.isfinite([*coef, fitted['intercept']]).all():
        raise ValueError('IFJ fitted artifact dimension or finite-value mismatch')
    _validate_instance(strategy)
    strategy.COEF, strategy.INTERCEPT = tuple(coef), fitted['intercept']
