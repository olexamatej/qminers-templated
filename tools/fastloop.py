"""One-command experiment loop: register, run, compare and record a set of variants.

    python experiment.py idea <id> --baseline <run> --claim ... --mechanism ... --control ...
    # edit experiments/<id>/strategy.py: put the mechanism behind a constructor keyword, default off
    python experiment.py try <id> --variant off:FLAG=0 --variant on:FLAG=1 --variant big:FLAG=1,SIZE=300

`try` replaces the manual hypothesis → candidate → run → compare → catalog sequence:

* publishes `experiments/<id>/hypothesis.json` once (the immutable record's timestamp is
  the pre-registration; it refuses an edited hypothesis without a new revision);
* registers one candidate per variant (`<id>-<name>`; a changed source gets `-v2`, `-v3`…),
  reusing identical registered candidates and their completed runs;
* reuses the measured baseline run when the evaluator is still comparable, otherwise
  measures the matched `baseline.py` on the identical plan;
* runs every new variant concurrently on the default expanding walk-forward plan of the
  baseline (train only), then prints paired block statistics and the development screen;
* checks that control variants (`off`, `control`, `disabled`, or `--control NAME`)
  reproduce the baseline exactly;
* writes `experiments/<id>/screens/<UTC>.md` and refreshes the catalog.

Nothing here commits, submits or opens validation/test.
"""

import inspect
import json
import os
import re
import shlex
import sys
from concurrent.futures import ThreadPoolExecutor

from experiment_tools.evaluation import EvaluationSpec, run_evaluation
from experiment_tools.iteration import Screen, _spec, _validated, judge
from experiment_tools.models import CandidateSpec, Hypothesis
from experiment_tools.paired import table as paired_table
from experiment_tools.runner import captured_backend, environment
from experiment_tools.store import digest, new_id, publish, read_json, relative_file, utc_now
from experiment_tools.workflow import compare, comparison_context

CONTROL_NAMES = ('off', 'control', 'disabled')
NAME = re.compile(r'^[A-Za-z0-9][A-Za-z0-9_-]{0,40}$')


def parse_variant(text):
    """`name` or `name:KEY=VALUE,KEY=VALUE`; values are JSON when they parse, else strings."""
    name, _, assignments = text.partition(':')
    if not NAME.match(name):
        raise ValueError(f'Bad variant name {name!r}: letters, digits, _ and - only')
    params = {}
    for item in filter(None, (a.strip() for a in assignments.split(','))):
        key, sep, value = item.partition('=')
        if not sep or not key.strip():
            raise ValueError(f'Bad assignment {item!r} in variant {name!r}; use KEY=VALUE')
        try:
            params[key.strip()] = json.loads(value)
        except json.JSONDecodeError:
            params[key.strip()] = value
    return name, params


def _check_parameters(root, strategy, params):
    """Fail before running when an override is not a constructor keyword of the strategy."""
    if not params:
        return
    sys.path.insert(0, str(root))
    try:
        from simulator.strategy import BaseStrategy
        import importlib.util
        spec = importlib.util.spec_from_file_location('fastloop_strategy_check', root / strategy)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        classes = [v for k, v in sorted(vars(module).items())
                   if isinstance(v, type) and issubclass(v, BaseStrategy) and v is not BaseStrategy]
        if not classes:
            raise ValueError(f'{strategy}: no BaseStrategy subclass')
        signature = inspect.signature(classes[0].__init__)
        if any(p.kind is p.VAR_KEYWORD for p in signature.parameters.values()):
            return
        unknown = sorted(set(params) - set(signature.parameters))
        if unknown:
            raise ValueError(f'{strategy}: {classes[0].__name__}.__init__ does not accept {", ".join(unknown)}; '
                             'expose each knob as a constructor keyword argument whose default keeps current behaviour')
    finally:
        sys.path.remove(str(root))


def _hypothesis(store, directory):
    draft = read_json(directory / 'hypothesis.json')
    hypothesis = Hypothesis.model_validate(draft)
    path = store.base / 'hypotheses' / hypothesis.id / f'r{hypothesis.revision}.json'
    if path.exists():
        registered = read_json(path)
        strip = lambda record: {k: v for k, v in record.items() if k != 'created_utc'}
        if strip(registered) != strip(hypothesis.model_dump()):
            raise ValueError(f'{directory / "hypothesis.json"} differs from registered {path}; a changed claim needs '
                             f'revision {hypothesis.revision + 1} with parent {hypothesis.reference!r} and change_reason')
        return Hypothesis.model_validate(registered), False
    if not hypothesis.claim.strip() or not hypothesis.rationale.strip() or not hypothesis.success_criterion.strip():
        raise ValueError('Fill claim, rationale and success_criterion in hypothesis.json (or use `idea`)')
    return store.add_hypothesis(hypothesis.model_dump()), True


def _candidate(store, base_id, spec_fields):
    """Reuse an identical registered candidate whose sources are unchanged, else take the next free ID."""
    suffix = 1
    while True:
        identifier = base_id if suffix == 1 else f'{base_id}-v{suffix}'
        path = store.base / 'configs' / f'{identifier}.json'
        if not path.exists():
            candidate = store.add_candidate({**spec_fields, 'candidate': identifier})
            return candidate, path, 'registered'
        existing = read_json(path)
        same_spec = all(existing.get(k) == v for k, v in spec_fields.items())
        unchanged = same_spec and all(
            (store.root / name).is_file() and digest(store.root / name) == value
            for name, value in existing['source_sha256'].items())
        if unchanged:
            return store.candidate(identifier), path, 'reused'
        suffix += 1


def _runs_by_candidate(store):
    result = {}
    for request_path in sorted((store.base / 'runs').glob('*/request.json')):
        try:
            request = read_json(request_path)
            outcome_path = request_path.parent / 'outcome.json'
            if not outcome_path.exists() or not request.get('evaluation'):
                continue
            if read_json(outcome_path).get('status') != 'completed':
                continue
            result.setdefault(request['candidate']['candidate'], []).append((request_path.parent.name, request))
        except (OSError, ValueError, KeyError):
            continue
    return result


def _completed_run(store, runs, candidate, spec, baseline_request):
    """Latest completed run of exactly this candidate and plan that is comparable to the baseline."""
    for run_id, request in reversed(runs.get(candidate.candidate, [])):
        if (request['candidate'] == candidate.model_dump()
                and request['evaluation']['plan_sha256'] == baseline_request['evaluation']['plan_sha256']
                and request['evaluation'].get('requested_spec') == spec.model_dump()):
            return run_id
    return None


def _evaluator_matches(store, candidate, baseline_request, baseline_outcome):
    """Would a fresh run of `candidate` be comparable to the saved baseline run?"""
    hypothetical = {**baseline_request, 'candidate': {**baseline_request['candidate'],
                                                      'source_sha256': candidate.source_sha256},
                    'environment': environment()}
    outcome = {**baseline_outcome, 'backend': captured_backend(candidate)}
    return comparison_context(hypothetical, outcome) == comparison_context(baseline_request, baseline_outcome)


def _parity(store, run, baseline):
    left, right = read_json(store.run_dir(run) / 'outcome.json'), read_json(store.run_dir(baseline) / 'outcome.json')
    return [f['metrics'] for f in left['folds']] == [f['metrics'] for f in right['folds']]


def run_try(store, identifier, *, variants, attribution, baseline=None, controls=(), workers=None,
            rerun=False, screen=None, timeout=900, write_catalog=True):
    screen = screen or Screen()
    directory = store.base / identifier
    if not (directory / 'hypothesis.json').is_file():
        raise ValueError(f'{directory}/hypothesis.json missing; start with: python experiment.py idea {identifier} '
                         '--baseline <run> --claim ... --mechanism ... --control ...')
    if not (directory / 'README.md').is_file():
        raise ValueError(f'{directory}/README.md missing; the catalog needs one report per hypothesis')
    hypothesis, published = _hypothesis(store, directory)
    baseline = baseline or (hypothesis.based_on_runs[0] if hypothesis.based_on_runs else None)
    if not baseline:
        raise ValueError('No baseline: pass --baseline <run-id> or list it in hypothesis based_on_runs')
    baseline_request, baseline_outcome = _validated(store, baseline)
    spec = EvaluationSpec.model_validate(_spec(baseline_request))
    draft = read_json(directory / 'candidate.json') if (directory / 'candidate.json').is_file() else {}
    base_params = draft.get('params', baseline_request['candidate']['params'])
    strategy = draft.get('strategy', f'experiments/{identifier}/strategy.py')
    relative_file(store.root, strategy)
    if baseline_request['candidate'].get('artifacts') or draft.get('artifacts'):
        raise ValueError('Strategies with external artifacts need the explicit candidate/run workflow')
    variants = variants or [('C001', {})]
    names = [name for name, _ in variants]
    if len(set(names)) != len(names):
        raise ValueError('Variant names must be unique')
    controls = set(controls) | {n for n in names if n.lower() in CONTROL_NAMES}

    planned = []
    for name, overrides in variants:
        params = {**base_params, **overrides}
        _check_parameters(store.root, strategy, params)
        fields = {'hypothesis_revision': hypothesis.reference, 'dataset': baseline_request['dataset']['id'],
                  'strategy': strategy, 'params': params, 'seed': baseline_request['candidate']['seed'],
                  'artifacts': []}
        candidate, path, how = _candidate(store, f'{identifier}-{name}', fields)
        planned.append({'name': name, 'overrides': overrides, 'candidate': candidate, 'config': path, 'registration': how})

    comparable = _evaluator_matches(store, planned[0]['candidate'], baseline_request, baseline_outcome)
    if not comparable:
        source = directory / 'baseline.py'
        if not source.is_file():
            frozen = relative_file(store.run_dir(baseline) / 'source', baseline_request['candidate']['strategy'])
            publish(source, frozen.read_bytes())
        fields = {'hypothesis_revision': hypothesis.reference, 'dataset': baseline_request['dataset']['id'],
                  'strategy': f'experiments/{identifier}/baseline.py', 'params': baseline_request['candidate']['params'],
                  'seed': baseline_request['candidate']['seed'], 'artifacts': []}
        candidate, path, how = _candidate(store, f'{identifier}-baseline', fields)
        planned.insert(0, {'name': 'baseline', 'overrides': {}, 'candidate': candidate, 'config': path,
                           'registration': how, 'matched_baseline': True})

    existing = {} if rerun else _runs_by_candidate(store)
    todo = []
    for item in planned:
        item['run'] = None if rerun else _completed_run(store, existing, item['candidate'], spec, baseline_request)
        item['measured'] = 'reused' if item['run'] else 'new'
        if not item['run']:
            todo.append(item)
    workers = workers or max(1, min(len(todo) or 1, (os.cpu_count() or 1) // max(1, spec.folds)))

    def execute(item):
        try:
            item['run'] = run_evaluation(store, config=item['config'], attribution=attribution, spec=spec,
                                         timeout=timeout)
        except (ValueError, OSError, KeyError, RuntimeError) as error:
            item['error'] = f'{type(error).__name__}: {error}'
        return item

    if todo:
        print(f'try: running {len(todo)} evaluation(s), {workers} at a time, {spec.folds} folds each '
              f'({spec.protocol}, fit {spec.fit})', file=sys.stderr)
        with ThreadPoolExecutor(max_workers=workers) as pool:
            list(pool.map(execute, todo))

    reference = baseline
    matched = next((i for i in planned if i.get('matched_baseline')), None)
    if matched:
        if not matched.get('run') or read_json(store.run_dir(matched['run']) / 'outcome.json')['status'] != 'completed':
            raise ValueError('Matched baseline failed; see its outcome.json: ' + str(matched.get('error') or matched.get('run')))
        reference = matched['run']

    rows = []
    for item in planned:
        if item.get('matched_baseline'):
            continue
        row = {'variant': item['name'], 'candidate': item['candidate'].candidate, 'run': item.get('run'),
               'overrides': item['overrides'], 'registration': item['registration'], 'measured': item['measured']}
        if item.get('error') or not item.get('run'):
            row['error'] = item.get('error', 'no run')
            rows.append(row)
            continue
        outcome = read_json(store.run_dir(item['run']) / 'outcome.json')
        if outcome['status'] != 'completed':
            row['error'] = (outcome.get('error') or {}).get('message', 'failed') + f' (see experiments/runs/{item["run"]})'
            rows.append(row)
            continue
        try:
            result = compare(store, [item['run']], reference)
        except ValueError as error:
            row['error'] = f'not comparable with baseline {reference}: {error}'
            rows.append(row)
            continue
        assessed = judge(result['rows'][1], result['rows'][0], screen)
        row.update(assessed=assessed)
        if item['name'] in controls:
            row['control_parity'] = _parity(store, item['run'], reference)
        rows.append(row)

    report = render(store, identifier, hypothesis, reference, baseline, rows, screen, spec)
    screens = directory / 'screens'
    evidence = screens / f'{new_id()}.md'
    publish(evidence, report.encode())
    catalog_status = None
    if write_catalog:
        from experiment_tools.catalog import catalog
        try:
            catalog_status = {'updated': catalog(store.root, write=True)}
        except (ValueError, OSError, KeyError) as error:
            catalog_status = {'error': f'{type(error).__name__}: {error}'}
    paths = [f'experiments/{identifier}', f'experiments/hypotheses/{hypothesis.id}',
             *sorted({f'experiments/configs/{i["candidate"].candidate}.json' for i in planned}),
             *sorted({f'experiments/runs/{i["run"]}' for i in planned if i.get('run') and i['measured'] == 'new'}),
             'experiments/README.md']
    return {'report': report, 'evidence': str(evidence.relative_to(store.root)), 'rows': rows,
            'baseline': reference, 'hypothesis_published': published, 'catalog': catalog_status,
            'commit_paths': paths}


def render(store, identifier, hypothesis, reference, original_baseline, rows, screen, spec):
    lines = [f'# Screen {identifier} ({utc_now()})', '',
             f'Hypothesis `{hypothesis.reference}`: {hypothesis.claim}', '',
             f'Baseline run `{reference}`' + (f' (matched re-measure of `{original_baseline}`)' if reference != original_baseline else '')
             + f'; {spec.protocol}, {spec.folds} folds, fit `{spec.fit}`, train only.',
             f'Screen: gain ≥ {screen.min_gain_pct:g}% of |baseline| and ≥ {screen.min_gain:g}; paired t ≥ {screen.min_t:g}'
             + (f'; ≥ {screen.min_wins} winning folds' if screen.min_wins else '') + '; penalty/drawdown ≤ baseline unless set.', '',
             '| Variant | Run | Overrides | PnL | Δ | Δ % | Paired t | 95% CI | Detectable | Penalty | DD | Screen | Notes |',
             '| --- | --- | --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | --- | --- |']
    details = []
    for row in rows:
        overrides = ', '.join(f'{k}={json.dumps(v)}' for k, v in row['overrides'].items()) or '—'
        if 'error' in row:
            lines.append(f"| {row['variant']} | {row.get('run') or '—'} | {overrides} | | | | | | | | | error | {row['error']} |")
            continue
        a = row['assessed']
        stats = a.get('paired') or {}
        ci = f"[{stats['ci95'][0]:+.0f}, {stats['ci95'][1]:+.0f}]" if stats.get('ci95') else 'n/a'
        t = f"{stats['t']:+.2f}" if stats.get('t') is not None else 'n/a'
        detectable = f"{stats['detectable_delta']:.0f}" if stats.get('detectable_delta') is not None else 'n/a'
        pct = f"{a['gain_pct']:+.2f}" if a['gain_pct'] is not None else 'n/a'
        notes = list(a['reasons'])
        verdict = a['screen']
        if 'control_parity' in row:
            # A control is judged only on exact reproduction, not on the gain screen.
            verdict = 'control ok' if row['control_parity'] else 'CONTROL FAILED'
            notes = ['reproduces the baseline fold for fold' if row['control_parity']
                     else 'differs from the baseline: the default path changed behavior; fix before reading variants']
        if row['measured'] == 'reused':
            notes.append('reused earlier run')
        lines.append(f"| {row['variant']} | {row['run']} | {overrides} | {a['metrics']['pnl']:g} | {a['delta_pnl']:+g} | {pct} | "
                     f"{t} | {ci} | {detectable} | {a['metrics']['breach_penalty']:g} | {a['metrics']['drawdown_sampled']:g} | "
                     f"{verdict} | {'; '.join(notes) or 'meets development screen'} |")
        if stats and 'error' not in stats and row['variant'] not in CONTROL_NAMES:
            details += ['', f"### {row['variant']}", '', '```', paired_table(_with_regimes(store, stats)), '```']
    lines += details
    lines += ['', 'Development screen on train only: not promotion, not validation. Interpret in the report; '
              'mechanism diagnostics: `python experiment.py explain <run> --baseline <run>`.']
    return '\n'.join(lines) + '\n'


def _with_regimes(store, stats):
    """Compare skips regimes for speed; recompute them for the written evidence only."""
    from experiment_tools.paired import paired
    try:
        return paired(store, stats['run'], stats['baseline'])
    except (ValueError, OSError, KeyError):
        return stats


def print_result(result, as_json=False):
    if as_json:
        print(json.dumps({k: v for k, v in result.items() if k != 'report'}, ensure_ascii=False, indent=2, default=str))
        return
    table_end = result['report'].find('\n### ')
    print(result['report'] if table_end < 0 else result['report'][:table_end])
    print(f"Evidence with paired details: {result['evidence']}")
    if result['catalog'] and 'error' in result['catalog']:
        print(f"Catalog not refreshed: {result['catalog']['error']}")
    print('Next: write the interpretation in the report (§3), then commit only these paths:')
    print('  uv run python tools/commit_paths.py -m "test(research): screen <what>" ' + shlex.join(result['commit_paths']))
