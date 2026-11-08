"""Default expanding walk-forward evaluation, with one immutable central batch."""

import ast
import csv
import hashlib
import math
import os
from pathlib import Path
import random
import resource
import subprocess
import sys
import time
from typing import Literal

from pydantic import Field

from .models import Candidate, Record
from .runner import ACCOUNT_MODE, captured_backend, environment, git_state
from .store import digest, fingerprint, json_bytes, new_id, publish, read_json, relative_file, utc_now
from .time_splits import Fold, make_folds

PROTOCOL = 'expanding-walk-forward-v1'
LEGACY_PROTOCOL = 'legacy-single-window-v1'
PROTOCOL_METHODS = {PROTOCOL: 'expanding', 'rolling-walk-forward-v1': 'rolling',
                    'purged-kfold-v1': 'purged_kfold'}
EVALUATION_SEGMENTS = {PROTOCOL: 'walk-forward', 'rolling-walk-forward-v1': 'rolling-walk-forward',
                       'purged-kfold-v1': 'purged-kfold'}


class EvaluationSpec(Record):
    protocol: Literal['expanding-walk-forward-v1', 'rolling-walk-forward-v1', 'purged-kfold-v1'] = PROTOCOL
    folds: int = Field(default=5, ge=1, le=20)
    initial_train_fraction: float = Field(default=0.375, gt=0, lt=1)
    training_window_us: int | None = Field(default=None, gt=0)
    embargo_us: int = Field(default=0, ge=0)
    fit: Literal['auto', 'maker-value-v1', 'fixed', 'hb25-ols-v1', 'hb25-all-trades-ols-v1', 'hb25-r2r3-ols-v1', 'hb8-ols-v1', 'hb8-flow-ewma-v1', 'hb8-winsor-v1', 'yx-policy-v1', 'yx-model-v1', 'hb25-ols-v1+tox-v1', 'hb25-ols-v1+tox-v2', 'ifj-ols-v1', 'trade-history-v1'] = 'auto'
    observe_execution: bool = False
    observe_forecast: bool = False
    # Required for explicitly frozen learned models; no coefficient-OOS claim.
    model_available_us: int = Field(default=0, ge=0)


def make_plan(dataset, spec):
    """Never consume validation/check/test through the default entrypoint."""
    segment = dataset.segments[0]
    start, end = segment.start_us, segment.end_us
    folds = make_folds(PROTOCOL_METHODS[spec.protocol], start_us=start, end_us=end,
                       count=spec.folds, initial_train_fraction=spec.initial_train_fraction,
                       training_window_us=spec.training_window_us, embargo_us=spec.embargo_us)
    if spec.model_available_us > min(f.validation[0] for f in folds):
        raise ValueError('Frozen model was not available before the first validation fold')
    return folds


def resolve_fit(source, spec):
    """Recognize the existing HB25 contract; arbitrary learned models need a recipe."""
    if spec.fit == 'maker-value-v1':
        from .maker_value import validate_source
        validate_source(source)
        if not spec.model_available_us:
            raise ValueError('Maker-value base model needs fixed coefficient availability provenance')
        return spec.fit
    if spec.fit == 'trade-history-v1':
        from .trade_prediction import validate_source
        if spec.protocol != PROTOCOL:
            raise ValueError('Trade-history fitting supports expanding train prefixes only')
        validate_source(source)
        return spec.fit
    from . import ifj
    selected_ifj = ifj.resolve(source, spec.fit, spec.protocol)
    if selected_ifj is not None:
        return selected_ifj
    if spec.fit == 'yx-model-v1':
        from .yx_models import validate_source
        if not spec.model_available_us:
            raise ValueError('Historical quoting forecast needs model availability provenance')
        validate_source(source)
        return spec.fit
    if spec.fit == 'yx-policy-v1':
        from .yx_policy import validate_source
        if not spec.model_available_us:
            raise ValueError('Historical policy forecast needs model availability provenance')
        validate_source(source)
        return spec.fit
    if spec.fit in ('hb8-ols-v1', 'hb8-flow-ewma-v1', 'hb8-winsor-v1'):
        from .hb8 import validate_source
        if spec.protocol != PROTOCOL:
            raise ValueError('HB8 full-prefix feature history supports expanding fits only')
        validate_source(source, spec.fit)
        return spec.fit
    from .hb25 import FEATURES
    tree = ast.parse(source)
    features_method = next((n for n in ast.walk(tree)
                            if isinstance(n, ast.FunctionDef) and n.name == '_features'), None)
    declarations = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'FEATS'
                                               for t in node.targets):
            declarations.append(node)
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.target.id == 'FEATS':
            declarations.append(node)
    stores = sum(isinstance(n, ast.Name) and n.id == 'FEATS' and isinstance(n.ctx, ast.Store) for n in ast.walk(tree))
    if len(declarations) > 1 or stores != len(declarations):
        raise ValueError('FEATS must have one literal declaration; dynamic or duplicate declarations are unsupported')
    declared = ast.literal_eval(declarations[0].value) if declarations else None
    if declarations and not isinstance(declared, (tuple, list)):
        raise ValueError('FEATS must be a literal feature sequence')
    if spec.fit != 'auto':
        if spec.fit == 'fixed' and declared is not None and not spec.model_available_us:
            raise ValueError('A fixed learned model needs --model-available-us provenance')
        if spec.fit in ('hb25-ols-v1', 'hb25-all-trades-ols-v1', 'hb25-r2r3-ols-v1', 'hb25-ols-v1+tox-v1', 'hb25-ols-v1+tox-v2') and tuple(declared or ()) != FEATURES:
            raise ValueError('HB25 fitter requires the exact supported 25-feature contract')
        if spec.fit == 'fixed':
            return spec.fit
    if declared is None:
        return 'fixed'
    if tuple(declared) != FEATURES:
        raise ValueError('Unknown learned feature contract; implement a fitter or declare a fixed model')
    methods = {n.name: n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
    flow_contract = tuple(hashlib.sha256(ast.dump(methods[name], include_attributes=False).encode()).hexdigest()
                          if name in methods else None
                          for name in ('_features', '_ingest_flow', 'on_order_book_change'))
    # Python 3.13 ASTs; ingestion, feature vector and callback are audited together.
    audited_flow_contracts = {
        (
            '818dba07dbe6e171ca79ac40665b5182e0bc01618e84364ed3b188a04c24b635',
            '2db63dd31fb8128281afcf2ab1d8ea93d9e71b7545f46678070282c3081d3846',
            '1bae38b1a490149c2fba41d7246127214f76ffc72b5d7643eccfa5899f867ac7',
        ),
        (
            '818dba07dbe6e171ca79ac40665b5182e0bc01618e84364ed3b188a04c24b635',
            '2db63dd31fb8128281afcf2ab1d8ea93d9e71b7545f46678070282c3081d3846',
            '35290a27c3df5f3380dee5aff932dad28dcc10914527247685367794fa7d9b20',
        ),
    }
    if '_ingest_flow' in methods and 'on_order_book_change' in methods:
        if len(methods['on_order_book_change'].body) == 2:
            prefix = ast.parse('now = snapshot.timestamp_us\nself._ingest_flow(now, trades)').body
            if ([ast.dump(n, include_attributes=False) for n in methods['on_order_book_change'].body]
                    == [ast.dump(n, include_attributes=False) for n in prefix]):
                audited_flow_contracts.add((
                    '818dba07dbe6e171ca79ac40665b5182e0bc01618e84364ed3b188a04c24b635',
                    '2db63dd31fb8128281afcf2ab1d8ea93d9e71b7545f46678070282c3081d3846',
                    flow_contract[2]))
    if flow_contract in audited_flow_contracts:
        if spec.fit not in ('auto', 'hb25-all-trades-ols-v1', 'hb25-r2r3-ols-v1'):
            raise ValueError('All-trades flow requires hb25-all-trades-ols-v1 fitting')
        return spec.fit if spec.fit == 'hb25-r2r3-ols-v1' else 'hb25-all-trades-ols-v1'
    if spec.fit in ('hb25-all-trades-ols-v1', 'hb25-r2r3-ols-v1'):
        raise ValueError('All-trades feature computation changed; verify its training adapter')
    expected = '620bbb2752228f7b03c64c9d2fda6878b9c01de52d7749df03badff790e5e06f'
    if features_method is None or hashlib.sha256(ast.dump(features_method, include_attributes=False).encode()).hexdigest() not in (expected, 'e920034a9024aa55f95925586d9c915a5e760429ad35b38e54e15e0adce59525'):
        raise ValueError('HB25 feature computation changed; update and verify its training adapter')
    return spec.fit if spec.fit in ('hb25-ols-v1+tox-v1', 'hb25-ols-v1+tox-v2') else 'hb25-ols-v1'


def run_evaluation(store, *, config, attribution, spec=None, timeout=900, fold_workers=None):
    if not math.isfinite(timeout) or not 0 < timeout <= 900:
        raise ValueError('Timeout must be between 0 and 900 seconds for the complete evaluation')
    spec = spec or EvaluationSpec()
    candidate = Candidate.model_validate(read_json(config))
    if candidate != store.candidate(candidate.candidate):
        raise ValueError('Config must match its immutable registered candidate')
    dataset = store.dataset(candidate.dataset)
    if spec.fit == 'hb25-r2r3-ols-v1':
        if dataset.id != '1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15':
            raise ValueError('Historical transfer recipe is restricted to registered R3 data')
        from .hb25_history import history
        history(candidate)  # validate frozen provenance before allocating a run
    folds = make_plan(dataset, spec)
    fit = resolve_fit(relative_file(store.root, candidate.strategy).read_text(), spec)
    if fit in ('hb25-ols-v1', 'hb25-all-trades-ols-v1', 'hb25-r2r3-ols-v1', 'hb25-ols-v1+tox-v1', 'hb25-ols-v1+tox-v2') and any(k in candidate.params for k in ('COEF', 'INTERCEPT', 'COEF2')):
        raise ValueError('HB25 fitting conflicts with explicit coefficient overrides')
    if fit == 'yx-model-v1' and any(k in candidate.params for k in ('MODEL_ARTIFACT','COEF','INTERCEPT','COEF2')):
        raise ValueError('Take model fitting conflicts with learned or historical overrides')
    if fit == 'yx-policy-v1':
        from .yx_policy import FIELDS
        if any(k in candidate.params for k in (*FIELDS, 'COEF', 'INTERCEPT', 'COEF2')):
            raise ValueError('Policy calibration conflicts with fitted or forecast overrides')
    if fit in ('hb8-ols-v1', 'hb8-flow-ewma-v1', 'hb8-winsor-v1'):
        from .hb8 import ARTIFACT_FIELDS
        if any(k in candidate.params for k in (*ARTIFACT_FIELDS, 'USE_R', 'USE_U', 'COEF2')):
            raise ValueError('HB8 fitting conflicts with explicit learned-parameter overrides')
    if fit == 'ifj-ols-v1':
        from .ifj import validate_parameters
        validate_parameters(candidate.params)
        if spec.observe_forecast:
            raise ValueError('IFJ fitting does not support the HB8-only forecast observer')
    # Check before allocating an attempt: old candidate bundles must be recaptured.
    for name, expected in candidate.source_sha256.items():
        if digest(relative_file(store.root, name)) != expected:
            raise ValueError(f'Source changed: {name}; register a new candidate with the same strategy bytes')
    if fit == 'trade-history-v1':
        from .trade_prediction import validate_parameters
        validate_parameters(candidate.params)
    if 'experiment_tools/evaluation.py' not in candidate.source_sha256:
        raise ValueError('Legacy candidate has no walk-forward worker; register a new candidate')
    run_id = new_id()
    directory = store.run_dir(run_id)
    directory.mkdir(parents=True)
    plan = {'protocol': spec.protocol, 'scope': 'train-only', 'folds': [f.to_dict() for f in folds],
            'account_mode': ACCOUNT_MODE, 'warmup_us': 0}
    request = {'id': run_id, 'created_utc': utc_now(), 'candidate': candidate.model_dump(),
               'dataset': dataset.model_dump(), 'hypothesis': store.hypothesis(candidate.hypothesis_revision).model_dump(),
               'attribution': attribution.model_dump(), 'environment': environment(), 'git': git_state(store.root),
               'segment': dataset.segments[0].model_dump(), 'account_mode': ACCOUNT_MODE,
               'evaluation': {**plan, 'plan_sha256': fingerprint(plan), 'fit': fit,
                              'model_available_us': spec.model_available_us, 'requested_spec': spec.model_dump()},
               'parent': None, 'final': False, 'timeout_seconds': timeout,
               'expected_backend': captured_backend(candidate)}
    request['bundle'] = fingerprint({k: request[k] for k in
                                    ('candidate', 'dataset', 'hypothesis', 'environment', 'evaluation')})
    publish(directory / 'request.json', json_bytes(request))
    logs = store.root / 'logs' / 'experiments' / run_id
    logs.mkdir(parents=True)
    data = store.root / 'data/snapshots' / f'{dataset.id}.csv'
    started = time.monotonic()
    code = None
    try:
        for name, expected in candidate.source_sha256.items():
            content = relative_file(store.root, name).read_bytes()
            if hashlib.sha256(content).hexdigest() != expected:
                raise ValueError(f'Source changed during capture: {name}')
            publish(directory / 'source' / name, content)
        if digest(data) != dataset.id:
            raise ValueError('Dataset snapshot checksum mismatch')
        child_env = {k: v for k, v in os.environ.items() if k not in ('PYTHONPATH', 'PYTHONHOME')}
        child_env.update(PYTHONHASHSEED=str(candidate.seed % 2**32),
                         QMINERS_PYTHON='0' if request['expected_backend'].endswith('_engine_native') else '1',
                         OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1')
        if fold_workers is not None:
            child_env['QMINERS_FOLD_JOBS'] = str(fold_workers)
        command = [sys.executable, str(directory / 'source/experiment.py'), '_evaluation_worker',
                   str(directory / 'request.json'), str(data), str(logs)]
        publish(directory / 'command.json', json_bytes({'argv': command}))
        with (logs / 'stdout.txt').open('x') as stdout, (logs / 'stderr.txt').open('x') as stderr:
            proc = subprocess.run(command, cwd=directory / 'source', env=child_env,
                                  stdout=stdout, stderr=stderr, timeout=timeout)
        code = proc.returncode
        if code:
            raise RuntimeError(f'Walk-forward worker exited {code}; see {logs / "stderr.txt"}')
        if digest(data) != dataset.id:
            raise ValueError('Dataset snapshot changed during evaluation')
        outcome = read_json(directory / 'evaluation_result.json')
        outcome['performance'] = read_json(directory / 'performance.json')
    except (Exception, KeyboardInterrupt) as error:
        outcome = {'status': 'failed', 'error': {'type': type(error).__name__, 'message': str(error)},
                   'planned_folds': len(folds),
                   'completed_folds': len(list((directory / 'folds').glob('*/outcome.json')))}
        if (logs / 'stderr.txt').exists():
            outcome['stderr_tail'] = (logs / 'stderr.txt').read_text(errors='replace')[-8192:]
        if isinstance(error, KeyboardInterrupt):
            publish(directory / 'outcome.json', json_bytes({**outcome, 'exit_code': code}))
            raise
    outcome.update(runtime_seconds=time.monotonic() - started, exit_code=code, finished_utc=utc_now())
    publish(directory / 'outcome.json', json_bytes(outcome))
    return run_id


def fold_jobs(count):
    """Folds are independent replays; run them concurrently unless QMINERS_FOLD_JOBS limits it."""
    configured = os.environ.get('QMINERS_FOLD_JOBS', '').strip()
    jobs = int(configured) if configured else (os.cpu_count() or 1)
    # Forked workers inherit the already-selected native backend; other platforms stay sequential.
    return max(1, min(count, jobs)) if sys.platform == 'linux' else 1


def _die_with_parent():
    """A runner timeout kills only the worker; do not leave fold processes writing records."""
    import ctypes
    import signal
    try:
        ctypes.CDLL(None, use_errno=True).prctl(1, signal.SIGKILL)  # PR_SET_PDEATHSIG
    except (AttributeError, OSError):
        pass


_FOLD = {}


def _run_fold(index):
    from simulator.main import load_strategy_from_file
    from simulator.simulator import ExchangeSimulator
    from . import hb25
    from .cache import materialize
    context = _FOLD
    candidate, plan, config, fold = context['candidate'], context['plan'], context['config'], context['folds'][index]
    target = context['directory'] / 'folds' / str(fold.fold)
    target.mkdir(parents=True)
    publish(target / 'request.json', json_bytes({'fold': fold.to_dict(), 'fit': plan['fit'],
                                                 'parent': context['request_id']}))
    random.seed(candidate.seed)
    import numpy as np
    np.random.seed(candidate.seed % 2**32)
    strategy = load_strategy_from_file(candidate.strategy, parameters=candidate.params)
    started = time.perf_counter()
    fit_cache = {'status': 'not-required'}
    if plan['fit'] == 'maker-value-v1':
        from .maker_value import fit, apply
        fitted = fit(fold, candidate, target)
        apply(strategy, fitted)
    elif plan['fit'] == 'hb25-r2r3-ols-v1':
        from .hb25_history import fit, history
        if tuple(strategy.FEATS) != hb25.FEATURES or getattr(strategy, 'COEF2', None) is not None:
            raise ValueError('Historical HB25 requires unchanged features and no second forecast')
        fitted = fit(fold, context['cache'], target, history(candidate))
        strategy.COEF, strategy.INTERCEPT = tuple(fitted['coef']), fitted['intercept']
    elif plan['fit'] in ('hb25-ols-v1', 'hb25-all-trades-ols-v1', 'hb25-ols-v1+tox-v1', 'hb25-ols-v1+tox-v2'):
        if tuple(strategy.FEATS) != hb25.FEATURES or getattr(strategy, 'COEF2', None) is not None:
            raise ValueError('HB25 fitting requires unchanged feature order and no second forecast')
        fitted_path, fit_cache = materialize('hb25-fit',
            {'training': fingerprint(context['training_inputs']), 'fold': fold.to_dict()},
            lambda output: hb25.fit(fold, context['cache'], output), fallback=target)
        if fitted_path != target:
            publish(target / 'fit.json', (fitted_path / 'fit.json').read_bytes())
        fitted = read_json(target / 'fit.json')
        strategy.COEF, strategy.INTERCEPT = tuple(fitted['coef']), fitted['intercept']
    elif plan['fit'] == 'yx-model-v1':
        from . import yx_models
        fitted_path, fit_cache = materialize('yx-model-fit',
            {'training': fingerprint(context['training_inputs']), 'fold': fold.to_dict(),
             'strategy': candidate.source_sha256[candidate.strategy],
             'params': {k:getattr(strategy,k) for k in yx_models.PARAMETERS}},
            lambda output: yx_models.fit(fold, context['cache'], output, strategy), fallback=target)
        if fitted_path != target:
            publish(target / 'fit.json', (fitted_path / 'fit.json').read_bytes())
        yx_models.apply(strategy, read_json(target / 'fit.json'))
    elif plan['fit'] == 'yx-policy-v1':
        from . import yx_policy
        fitted_path, fit_cache = materialize('yx-policy-fit',
            {'training': fingerprint(context['training_inputs']), 'fold': fold.to_dict(),
             'strategy': candidate.source_sha256[candidate.strategy], 'params': candidate.params},
            lambda output: yx_policy.fit(fold, context['cache'], output, strategy), fallback=target)
        if fitted_path != target:
            publish(target / 'fit.json', (fitted_path / 'fit.json').read_bytes())
        yx_policy.apply(strategy, read_json(target / 'fit.json'))
    elif plan['fit'] in ('hb8-ols-v1', 'hb8-flow-ewma-v1', 'hb8-winsor-v1'):
        from . import hb8
        fitted_path, fit_cache = materialize('hb8-fit',
            {'training': fingerprint(context['training_inputs']), 'fold': fold.to_dict()},
            lambda output: hb8.fit(fold, context['cache'], output, plan['fit']), fallback=target)
        if fitted_path != target:
            publish(target / 'fit.json', (fitted_path / 'fit.json').read_bytes())
        hb8.apply(strategy, read_json(target / 'fit.json'))
    elif plan['fit'] == 'trade-history-v1':
        from . import trade_prediction
        fitted_path, fit_cache = materialize('trade-history-fit',
            {'training': fingerprint(context['training_inputs']), 'fold': fold.to_dict(),
             'kind': strategy.MODEL_KIND},
            lambda output: trade_prediction.fit(fold, context['cache'], output, strategy), fallback=target)
        if fitted_path != target:
            publish(target / 'fit.json', (fitted_path / 'fit.json').read_bytes())
        trade_prediction.apply(strategy, read_json(target / 'fit.json'))
    elif plan['fit'] == 'ifj-ols-v1':
        from . import ifj
        fitted_path, fit_cache = materialize('ifj-fit',
            {'training': fingerprint(context['training_inputs']), 'fold': fold.to_dict()},
            lambda output: ifj.fit(fold, context['cache'], output), fallback=target)
        if fitted_path != target:
            publish(target / 'fit.json', (fitted_path / 'fit.json').read_bytes())
        ifj.apply(strategy, read_json(target / 'fit.json'))
    else:
        publish(target / 'fit.json', json_bytes({'mode': 'fixed',
                'model_available_us': plan['model_available_us'], 'coefficient_oos_claim': False}))
    if plan['fit'] in ('hb25-ols-v1+tox-v1', 'hb25-ols-v1+tox-v2'):
        from . import tox
        toxicity = (tox.fit_v2 if plan['fit'] == 'hb25-ols-v1+tox-v2' else tox.fit)(fold, context['cache'], target)
        for key in ('coef', 'intercept', 'mu', 'sd', 'tau'):
            setattr(strategy, 'TOX_' + key.upper(), toxicity[key])
    metrics_observer = None
    if 'experiment_tools/execution_metrics.py' in candidate.artifacts:
        from .execution_metrics import ExecutionObserver
        metrics_observer = ExecutionObserver(strategy)
    engine = ExchangeSimulator(strategy, config)
    fit_seconds = time.perf_counter() - started
    observer = None
    if plan['requested_spec'].get('observe_execution', False):
        from .execution_observer import ExecutionObserver
        observer = ExecutionObserver(strategy)
    forecast = None
    if plan['requested_spec'].get('observe_forecast', False):
        from .forecast_observer import ForecastObserver
        if hasattr(strategy, 'MODEL'):
            from .signal_observer import SignalObserver
            forecast = SignalObserver(strategy, fold.validation)
        else:
            forecast = ForecastObserver(strategy, fold.validation)
    started = time.perf_counter()
    result = engine.run(context['data_path'], start_us=fold.validation[0], end_us=fold.validation[1])
    replay_seconds = time.perf_counter() - started
    runtime = replay_seconds
    if metrics_observer is not None:
        diagnostic = metrics_observer.finish(engine, result)
        diagnostic['runtime_seconds'] = replay_seconds
        diagnostic_name = 'execution_metrics.json' if observer is not None else 'execution.json'
        publish(target / diagnostic_name, json_bytes(diagnostic))
    points = engine.pnl_curve(result.pnl)
    peak = dd = 0.
    for _, pnl in points:
        peak = max(peak, pnl)
        dd = max(dd, peak - pnl)
    metrics = {**result.model_dump(mode='json'), 'drawdown_sampled': dd}
    duration = (fold.validation[1] - fold.validation[0]) / 1e6
    row = {'fold': fold.fold, 'validation': fold.validation, 'metrics': metrics,
           'pnl_per_second': result.pnl / duration, 'validation_seconds': duration}
    publish(target / 'result.json', json_bytes(result.model_dump(mode='json')))
    publish(target / 'metadata.json', json_bytes({'backend': ExchangeSimulator.__module__,
            'execution_config': config.model_dump(mode='json'), 'measured_events': engine.measured_events,
            'last_market_event_us': engine.last_event_us, 'actual_end_us': engine.current_ts_us,
            'runtime_seconds': runtime, 'process_max_rss_kib': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}))
    with (target / 'pnl.csv').open('x', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(('timestamp_us', 'pnl'))
        writer.writerows(points)
    row['output_sha256'] = {'pnl.csv': digest(target / 'pnl.csv')}
    if observer is not None:
        publish(target / 'execution.json', json_bytes({**observer.result(),
                'run': context['request_id'], 'fold': fold.fold, 'score_interval_us': fold.validation,
                'source_sha256': candidate.source_sha256}))
        row['output_sha256']['execution.json'] = digest(target / 'execution.json')
    if forecast is not None:
        publish(target / 'forecast.json', json_bytes({**forecast.result(),
                'run': context['request_id'], 'fold': fold.fold, 'score_interval_us': fold.validation,
                'source_sha256': candidate.source_sha256}))
        row['output_sha256']['forecast.json'] = digest(target / 'forecast.json')
    if plan['fit'] == 'trade-history-v1':
        from .trade_prediction import finish
        diagnostic = finish(strategy, fold, engine.last_event_us)
        publish(target / 'prediction.json', json_bytes(diagnostic))
        row['output_sha256']['prediction.json'] = digest(target / 'prediction.json')
    publish(target / 'outcome.json', json_bytes({'status': 'completed', **row}))
    publish(target / 'performance.json', json_bytes({'fit_seconds': fit_seconds,
            'replay_seconds': replay_seconds, 'fit_cache': fit_cache}))
    print(f'Fold {fold.fold}: {result.pnl:.2f}', flush=True)
    return row


def worker(request_path, data_path, logs):
    from .runner import prepare_backend
    from .cache import materialize
    request = read_json(request_path)
    candidate = Candidate.model_validate(request['candidate'])
    started = time.perf_counter()
    prepare_backend(candidate)
    seconds = {'backend': time.perf_counter() - started}
    # Import only after the captured backend has been built and selected.
    from simulator.simulator import ExchangeSimulator, SimulationConfig
    from . import hb25
    if ExchangeSimulator.__module__ != request['expected_backend']:
        raise ValueError('Walk-forward backend does not match the captured request')
    directory = Path(request_path).parent
    plan = request['evaluation']
    folds = [Fold(f['method'], f['fold'], tuple(tuple(x) for x in f['training']),
                  tuple(f['validation'])) for f in plan['folds']]
    cache = Path(logs) / 'training'
    caches = {'native': {'status': 'managed-by-build-native'}}
    training_inputs = None
    if plan['fit'] in ('hb25-ols-v1', 'hb25-all-trades-ols-v1', 'hb25-r2r3-ols-v1', 'yx-policy-v1', 'yx-model-v1', 'hb25-ols-v1+tox-v1', 'hb25-ols-v1+tox-v2'):
        end_us = max(hi for f in folds for lo, hi in f.training)
        toolchain_inputs = None
        if 'build_native.py' in candidate.source_sha256:
            from build_native import toolchain
            toolchain_inputs = toolchain()
        training_inputs = {'dataset': request['dataset']['id'], 'end_us': end_us,
            'recipe': plan['fit'], 'backend': request['expected_backend'], 'toolchain': toolchain_inputs,
            'environment': request['environment'], 'python': sys.version,
            'sources': {name: value for name, value in candidate.source_sha256.items()
                        if name.startswith('simulator/') or name in (
                            'build_native.py', 'experiment_tools/hb25.py', 'experiment_tools/hb25_history.py', 'experiment_tools/yx_policy.py', 'experiment_tools/yx_models.py',
                            'experiment_tools/time_splits.py', 'experiment_tools/evaluation.py')}}
        started = time.perf_counter()
        cache, caches['training'] = materialize('hb25-training', training_inputs,
            lambda target: hb25.prepare(Path(data_path), target, end_us,
                all_trades=plan['fit'] in ('hb25-all-trades-ols-v1', 'hb25-r2r3-ols-v1')), fallback=cache)
        seconds['prepare'] = time.perf_counter() - started
    elif plan['fit'] in ('hb8-ols-v1', 'hb8-flow-ewma-v1', 'hb8-winsor-v1'):
        from . import hb8
        start_us = min(lo for f in folds for lo, hi in f.training)
        end_us = max(hi for f in folds for lo, hi in f.training)
        toolchain_inputs = None
        if 'build_native.py' in candidate.source_sha256:
            from build_native import toolchain
            toolchain_inputs = toolchain()
        training_inputs = {'dataset': request['dataset']['id'], 'start_us': start_us, 'end_us': end_us,
            'recipe': plan['fit'], 'backend': request['expected_backend'], 'toolchain': toolchain_inputs,
            'environment': request['environment'], 'python': sys.version,
            'sources': candidate.source_sha256, 'params': candidate.params, 'seed': candidate.seed}
        started = time.perf_counter()
        cache, caches['training'] = materialize('hb8-training', training_inputs,
            lambda target: hb8.prepare(Path(data_path), target, start_us, end_us, candidate, plan['fit']), fallback=cache)
        seconds['prepare'] = time.perf_counter() - started
    elif plan['fit'] == 'trade-history-v1':
        from . import trade_prediction
        start_us = min(lo for f in folds for lo, hi in f.training)
        end_us = max(hi for f in folds for lo, hi in f.training)
        training_inputs = {'dataset': request['dataset']['id'], 'start_us': start_us,
            'end_us': end_us, 'recipe': plan['fit'], 'backend': request['expected_backend'],
            'environment': request['environment'], 'sources': candidate.source_sha256}
        started = time.perf_counter()
        cache, caches['training'] = materialize('trade-history-training', training_inputs,
            lambda target: trade_prediction.prepare(Path(data_path), target, start_us, end_us, candidate),
            fallback=cache)
        seconds['prepare'] = time.perf_counter() - started
    elif plan['fit'] == 'ifj-ols-v1':
        from . import ifj
        start_us = min(lo for f in folds for lo, hi in f.training)
        end_us = max(hi for f in folds for lo, hi in f.training)
        toolchain_inputs = None
        if 'build_native.py' in candidate.source_sha256:
            from build_native import toolchain
            toolchain_inputs = toolchain()
        training_inputs = {'dataset': request['dataset']['id'], 'start_us': start_us, 'end_us': end_us,
            'recipe': plan['fit'], 'label': ifj.LABEL,
            'backend': request['expected_backend'], 'toolchain': toolchain_inputs,
            'environment': request['environment'], 'python': sys.version,
            'sources': candidate.source_sha256, 'params': candidate.params, 'seed': candidate.seed}
        started = time.perf_counter()
        cache, caches['training'] = materialize('ifj-training', training_inputs,
            lambda target: ifj.prepare(Path(data_path), target, start_us, end_us, candidate), fallback=cache)
        seconds['prepare'] = time.perf_counter() - started
    config = SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100,
                              max_potential_position=1000, position_breach_penalty_per_second=10000.)
    _FOLD.update(candidate=candidate, plan=plan, config=config, folds=folds, directory=directory,
                 cache=cache, data_path=Path(data_path), request_id=request['id'], training_inputs=training_inputs)
    jobs = fold_jobs(len(folds))
    started = time.perf_counter()
    if jobs == 1:
        results = [_run_fold(index) for index in range(len(folds))]
    else:
        # Each fold reseeds and builds a fresh strategy, engine and account, so results do not
        # depend on scheduling; they are still collected in fold order.
        import multiprocessing
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(jobs, mp_context=multiprocessing.get_context('fork'),
                                 initializer=_die_with_parent) as pool:
            results = list(pool.map(_run_fold, range(len(folds))))
    seconds['folds_wall'] = time.perf_counter() - started
    profiles = [read_json(directory / 'folds' / str(f.fold) / 'performance.json') for f in folds]
    seconds.update(fit=sum(p['fit_seconds'] for p in profiles),
                   replay=sum(p['replay_seconds'] for p in profiles))
    caches['fits'] = [p['fit_cache'] for p in profiles]
    publish(directory / 'performance.json', json_bytes({'seconds': seconds, 'cache': caches, 'fold_workers': jobs}))
    duration = sum(r['validation_seconds'] for r in results)
    metrics = {key: sum(r['metrics'][key] for r in results)
               for key in ('pnl', 'breach_penalty', 'fills', 'traded_volume')}
    metrics.update(drawdown_sampled=max(r['metrics']['drawdown_sampled'] for r in results),
                   worst_fold_pnl=min(r['metrics']['pnl'] for r in results),
                   pnl_per_second=metrics['pnl'] / duration)
    publish(directory / 'evaluation_result.json', json_bytes({'status': 'completed',
            'planned_folds': len(folds), 'completed_folds': len(results), 'folds': results,
            'metrics': metrics, 'validation_seconds': duration,
            'execution_config': config.model_dump(mode='json'), 'backend': ExchangeSimulator.__module__}))
