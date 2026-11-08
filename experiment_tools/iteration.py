"""Fast development triage over existing records; suggestions never promote a model."""

import math
import shlex
from dataclasses import dataclass

from .models import CandidateSpec, Hypothesis
from .reporting import score_context
from .store import checked_id, digest, fingerprint, json_bytes, publish, read_json, relative_file
from .workflow import compare, comparison_context


@dataclass(frozen=True)
class Screen:
    min_gain_pct: float = 2.0
    min_gain: float = 0.0
    min_wins: int | None = None
    max_penalty: float | None = None
    max_drawdown: float | None = None
    # Paired block t-statistic (experiment_tools/paired.py). It replaces the old default
    # "60% of folds positive" gate, which has no power with five folds; an explicit
    # min_wins still adds the fold gate.
    min_t: float = 2.0

    def __post_init__(self):
        for name in ('min_gain_pct', 'min_gain', 'max_penalty', 'max_drawdown', 'min_t'):
            value = getattr(self, name)
            if value is not None and (not math.isfinite(value) or value < 0):
                raise ValueError(f'{name} must be finite and nonnegative')
        if self.min_wins is not None and self.min_wins < 1:
            raise ValueError('min_wins must be positive')


def _train(request):
    return not request.get('final', False) and request.get('segment', {}).get('name') == 'train'


def _identity(request):
    c = request['candidate']
    return fingerprint({'strategy': c['source_sha256'][c['strategy']], 'params': c['params'], 'seed': c['seed'],
                        'artifacts': {p: c['source_sha256'][p] for p in c.get('artifacts', [])},
                        'fit': request['evaluation']['fit'],
                        'model_available_us': request['evaluation'].get('model_available_us'),
                        'spec': request['evaluation'].get('requested_spec')})


def _spec(request):
    plan = request['evaluation']
    if 'requested_spec' in plan:
        return plan['requested_spec']
    # Older canonical archives retain the exact plan but predate requested_spec.
    # Recover only the documented default, and prove it reproduces every interval.
    from .evaluation import EvaluationSpec, make_plan
    from .models import Dataset
    if plan['protocol'] != 'expanding-walk-forward-v1' or 'model_available_us' not in plan:
        raise ValueError('Historical evaluation lacks requested_spec; use new with an explicit evaluation plan')
    spec = EvaluationSpec(fit=plan['fit'], model_available_us=plan['model_available_us'])
    try:
        reproduced = [f.to_dict() for f in make_plan(Dataset.model_validate(request['dataset']), spec)]
    except (ValueError, KeyError) as error:
        raise ValueError('Historical evaluation lacks a recoverable default plan; use new') from error
    if fingerprint(reproduced) != fingerprint(plan['folds']) or plan.get('warmup_us', 0) != 0:
        raise ValueError('Historical plan differs from default; use new with an explicit evaluation plan')
    return spec.model_dump()


def _validated(store, identifier):
    request = store.request(identifier)
    if not _train(request):
        raise ValueError('Focus reads train only; validation/check/final/test outcomes stay closed')
    if request.get('evidence_origin') == 'remote-http-client-receipt-v1':
        raise ValueError('Remote client receipt needs original worker provenance')
    outcome = read_json(store.run_dir(identifier) / 'outcome.json')
    if not request.get('evaluation'):
        raise ValueError('Focus needs a walk-forward baseline, not a legacy/full replay')
    context = score_context(request, outcome)
    if outcome.get('status') != 'completed' or context['issues']:
        raise ValueError('Incomplete or invalid evaluation: ' + ', '.join(context['issues']))
    planned = request['evaluation']['folds']
    folds = outcome['folds']
    if outcome.get('completed_folds') != len(planned) or outcome.get('planned_folds') != len(planned):
        raise ValueError('Completed/planned fold counts do not match the frozen plan')
    if [f['fold'] for f in folds] != [f['fold'] for f in planned]:
        raise ValueError('Fold IDs/order do not match the frozen plan')
    if [f['validation'] for f in folds] != [f['validation'] for f in planned]:
        raise ValueError('Scored intervals do not match the frozen plan')
    for metrics in [outcome['metrics'], *[f['metrics'] for f in folds]]:
        for key in ('pnl', 'breach_penalty', 'drawdown_sampled'):
            value = metrics[key]
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
                raise ValueError(f'Invalid finite metric: {key}')
            if key != 'pnl' and value < 0:
                raise ValueError(f'Negative risk metric: {key}')
    for key in ('breach_penalty',):
        if not math.isclose(outcome['metrics'][key], sum(f['metrics'][key] for f in folds), abs_tol=0.01):
            raise ValueError(f'Fold sum mismatch: {key}')
    return request, outcome


def judge(row, baseline, screen):
    """Apply an explicit development screen, independent of storage and display order."""
    delta = row['delta_pnl']
    base = baseline['metrics']
    m = row['metrics']
    deltas = [f['delta_pnl'] for f in row['folds']]
    wins = sum(d > 0 for d in deltas)
    stats = row.get('paired') or {}
    t = stats.get('t')
    # Without paired curves (old/corrupt records) fall back to the historical fold-count gate.
    minimum_wins = screen.min_wins or (None if t is not None else math.ceil(len(deltas) * 0.6))
    if minimum_wins is not None and minimum_wins > len(deltas):
        raise ValueError('min_wins exceeds the number of folds')
    threshold = max(screen.min_gain, abs(base['pnl']) * screen.min_gain_pct / 100)
    penalty = screen.max_penalty if screen.max_penalty is not None else base['breach_penalty']
    drawdown = screen.max_drawdown if screen.max_drawdown is not None else base['drawdown_sampled']
    reasons = []
    if delta <= 0 or delta < threshold:
        reasons.append('gain below screen')
    if t is not None and t < screen.min_t:
        reasons.append(f'paired t {t:.2f} < {screen.min_t:g}: inside train noise')
    if minimum_wins is not None and wins < minimum_wins:
        reasons.append('gain not spread across enough folds')
    if m['breach_penalty'] > penalty:
        reasons.append('penalty exceeds budget')
    if m['drawdown_sampled'] > drawdown:
        reasons.append('sampled drawdown exceeds budget')
    positive = sum(d for d in deltas if d > 0)
    return {**row, 'screen': 'stop' if delta <= 0 or delta < threshold else 'inspect' if reasons else 'advance',
            'reasons': reasons, 'wins': wins, 'required_wins': minimum_wins,
            'paired_t': t, 'detectable_delta': stats.get('detectable_delta'),
            'gain_threshold': threshold,
            'gain_pct': 100 * delta / abs(base['pnl']) if base['pnl'] else None,
            'largest_positive_fold_share': max(deltas) / positive if positive else None,
            'paired_deltas': deltas}


def cohorts(store, dataset=None):
    """Find available train baselines without ranking incompatible protocols together."""
    groups, excluded = {}, []
    for path in sorted((store.base / 'runs').glob('*/request.json')):
        identifier = path.parent.name
        try:
            request = store.request(identifier)
            if not _train(request) or (dataset and request['dataset']['id'] != dataset):
                continue
            request, outcome = _validated(store, identifier)
            context = comparison_context(request, outcome)
            key = fingerprint(context)
            group = groups.setdefault(key, {'cohort': key, 'dataset': context['dataset'],
                        'protocol': context['protocol'], 'count': 0, 'latest': '', 'top_pnl': -math.inf})
            group['count'] += 1
            group['latest'] = max(group['latest'], request.get('created_utc', identifier))
            if outcome['metrics']['pnl'] > group['top_pnl']:
                group.update(top_pnl=outcome['metrics']['pnl'], run=identifier,
                             candidate=request['candidate']['candidate'], fit=request['evaluation']['fit'])
        except (ValueError, OSError, KeyError, TypeError, OverflowError) as error:
            excluded.append({'run': identifier, 'reason': str(error)})
    return {'cohorts': sorted(groups.values(), key=lambda g: (g['latest'], g['cohort']), reverse=True),
            'excluded': excluded,
            'limits': 'Each row is a separate compatible train cohort. Top PnL is development evidence; choose a baseline explicitly.'}


def cohort_table(result, limit=12):
    lines = ['Choose a baseline within one train cohort; scores across rows are not a common leaderboard.', '',
             '| Dataset | Protocol / fit | Runs | Top development PnL | Candidate | Baseline run |',
             '| --- | --- | ---: | ---: | --- | --- |']
    for group in result['cohorts'][:limit]:
        lines.append(f"| {group['dataset'][:12]} | {group['protocol']} / {group['fit']} | {group['count']} | "
                     f"{group['top_pnl']:g} | {group['candidate']} | {group['run']} |")
    lines += ['', f"Excluded: {len(result['excluded'])}; --json includes reasons.", result['limits']]
    if result['cohorts']:
        lines += ['', f"Next: python experiment.py focus --baseline {result['cohorts'][0]['run']}"]
    return '\n'.join(lines)


def focus(store, baseline, runs=None, screen=None):
    screen = screen or Screen()
    base_request, base_outcome = _validated(store, baseline)
    baseline_row = compare(store, [], baseline)['rows'][0]
    if screen.min_wins is not None and screen.min_wins > len(base_outcome['folds']):
        raise ValueError('min_wins exceeds the number of folds')
    identifiers = runs if runs is not None else [p.name for p in sorted((store.base / 'runs').iterdir()) if p.is_dir()]
    rows, excluded = [], []
    for identifier in dict.fromkeys(identifiers):
        if identifier == baseline:
            continue
        try:
            # Gate on the request before opening any result, including held-out segments.
            request = store.request(identifier)
            if not _train(request):
                continue
            if request['dataset']['id'] != base_request['dataset']['id']:
                continue
            outcome_path = store.run_dir(identifier) / 'outcome.json'
            if not outcome_path.exists():
                excluded.append({'run': identifier, 'reason': 'pending: outcome missing'})
                continue
            request, outcome = _validated(store, identifier)
            row = compare(store, [identifier], baseline)['rows'][1]
            row.update(hypothesis=request['candidate']['hypothesis_revision'],
                       strategy_sha256=request['candidate']['source_sha256'][request['candidate']['strategy']],
                       evidence=str(store.run_dir(identifier) / 'outcome.json'))
            assessed = judge(row, baseline_row, screen)
            if _identity(request) == _identity(base_request):
                if (row['metrics'] == baseline_row['metrics']
                        and [f['metrics'] for f in outcome['folds']] == [f['metrics'] for f in base_outcome['folds']]):
                    assessed.update(screen='repeat', reasons=['same measured source, parameters, seed and fit; no new variant'])
                else:
                    assessed.update(screen='inspect', reasons=['same inputs produced different outputs; investigate reproducibility'])
            rows.append(assessed)
        except (ValueError, OSError, KeyError, TypeError, OverflowError) as error:
            excluded.append({'run': identifier, 'reason': str(error)})
    rows.sort(key=lambda r: ({'advance': 0, 'inspect': 1, 'stop': 2, 'repeat': 3}[r['screen']], -r['delta_pnl'], r['run']))
    counts = {state: sum(r['screen'] == state for r in rows) for state in ('advance', 'inspect', 'stop', 'repeat')}
    best = max(rows, key=lambda r: r['delta_pnl'], default=None)
    questions = []
    if best and best['screen'] == 'inspect':
        questions.append({'question': 'Can the gain survive a matched-risk or fold-concentration ablation?',
                          'evidence_runs': [baseline, best['run']], 'reason': '; '.join(best['reasons'])})
    if counts['advance']:
        questions.append({'question': 'Does the leading mechanism beat its disabled and time-shifted controls?',
                          'evidence_runs': [baseline, rows[0]['run']],
                          'reason': 'Passing this screen is development evidence, not promotion or independent confirmation.'})
    elif rows:
        questions.append({'question': 'Which different mechanism can address the baseline worst fold?',
                          'evidence_runs': [baseline],
                          'reason': 'No comparable variant passed; stop widening the same parameter grid.'})
    worst = min(base_outcome['folds'], key=lambda f: f['metrics']['pnl'])
    return {'baseline': baseline, 'dataset': base_request['dataset']['id'],
            'baseline_candidate': base_request['candidate']['candidate'], 'baseline_metrics': baseline_row['metrics'],
            'baseline_strategy_sha256': base_request['candidate']['source_sha256'][base_request['candidate']['strategy']],
            'evaluation': base_request['evaluation'], 'worst_baseline_fold': {'fold': worst['fold'],
                    'interval_us': worst['validation'], 'pnl': worst['metrics']['pnl']},
            'policy': vars(screen), 'counts': counts, 'rows': rows, 'excluded': excluded,
            'next_questions': questions,
            'limits': 'Train-only development screen. No automatic promotion, new runs, holdout access or full-tape inference.'}


def focus_table(result, limit=12):
    worst = result['worst_baseline_fold']
    lines = [f"Baseline {result['baseline']} ({result['baseline_candidate']}); PnL {result['baseline_metrics']['pnl']:g}",
             f"Dataset {result['dataset']}; {result['evaluation']['protocol']}; reset accounts.",
             f"Weakest baseline fold: F{worst['fold']} {worst['interval_us']} us; PnL {worst['pnl']:g}.",
             f"Screen: {result['policy']}; counts: {result['counts']}; excluded: {len(result['excluded'])}", '',
             '| Screen | Candidate / run | Δ PnL | Δ % | Paired t | Detectable | Wins | Penalty | Sampled DD | Reason |',
             '| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |']
    for row in result['rows'][:limit]:
        pct = f"{row['gain_pct']:+.2f}" if row['gain_pct'] is not None else 'n/a (zero baseline)'
        t = f"{row['paired_t']:+.2f}" if row.get('paired_t') is not None else 'n/a'
        detectable = f"{row['detectable_delta']:.0f}" if row.get('detectable_delta') is not None else 'n/a'
        lines.append(f"| {row['screen']} | {row['candidate']} / {row['run']} | {row['delta_pnl']:+g} | {pct} | "
                     f"{t} | {detectable} | {row['wins']}/{len(row['folds'])} | {row['metrics']['breach_penalty']:g} | "
                     f"{row['metrics']['drawdown_sampled']:g} | {'; '.join(row['reasons']) or 'meets development screen'} |")
    for question in result['next_questions']:
        lines += ['', f"Next question: {question['question']} {question['reason']}",
                  'Evidence: ' + ', '.join(question['evidence_runs'])]
    if result['excluded']:
        lines += ['', 'Excluded (first 5; --json includes all):']
        lines += [f"- {r['run']}: {r['reason']}" for r in result['excluded'][:5]]
    lines += ['', result['limits']]
    return '\n'.join(lines)


def idea(store, identifier, baseline, claim, mechanism, control, attribution, screen=None):
    """Draft a short hypothesis using the measured parent, without registering or running it."""
    identifier = checked_id(identifier)
    screen = screen or Screen()
    for value in (claim, mechanism, control):
        if not value.strip():
            raise ValueError('Claim, mechanism and disabled/control test must be nonempty')
    request, _ = _validated(store, baseline)
    if screen.min_wins is not None and screen.min_wins > len(request['evaluation']['folds']):
        raise ValueError('min_wins exceeds the number of folds')
    parent = request['candidate']
    if parent.get('artifacts'):
        raise ValueError('Parent has external artifacts; use new and explicitly preserve its artifact paths')
    source = relative_file(store.run_dir(baseline) / 'source', parent['strategy'])
    expected = parent['source_sha256'][parent['strategy']]
    if digest(source) != expected:
        raise ValueError('Frozen baseline strategy checksum mismatch')
    criterion = ('Development screen fixed before measurement: ' + str(vars(screen)) +
                 '; unset risk budgets use baseline values; paired block t >= min_t; unset min_wins adds no fold gate. '
                 'No automatic promotion; disabled/control parity required.')
    hypothesis = Hypothesis(id=identifier, revision=1, claim=claim, rationale=mechanism,
                            success_criterion=criterion, based_on_runs=[baseline])
    candidate = CandidateSpec(candidate=f'{identifier}-C001', hypothesis_revision=hypothesis.reference,
                    dataset=request['dataset']['id'], strategy=f'experiments/{identifier}/strategy.py',
                    params=parent['params'], seed=parent['seed'])
    matched_baseline = candidate.model_copy(update={'candidate': f'{identifier}-baseline',
                                    'strategy': f'experiments/{identifier}/baseline.py'})
    # Retain the exact evaluated plan/options rather than silently returning to auto fit.
    spec = _spec(request)
    flags = ['--fit', request['evaluation']['fit'], '--folds', str(spec['folds']),
             '--initial-train-fraction', str(spec['initial_train_fraction']),
             '--training-method', {'expanding-walk-forward-v1': 'expanding',
                 'rolling-walk-forward-v1': 'rolling', 'purged-kfold-v1': 'purged-kfold'}[spec['protocol']],
             '--model-available-us', str(spec['model_available_us'])]
    for name in ('training_window_us', 'embargo_us'):
        if spec.get(name):
            flags += ['--' + name.replace('_', '-'), str(spec[name])]
    for name in ('observe_execution', 'observe_forecast'):
        if spec.get(name):
            flags += ['--' + name.replace('_', '-')]
    run_command = shlex.join(['python', 'experiment.py', 'run', '--config',
                            f'experiments/configs/{candidate.candidate}.json', *flags])
    baseline_command = shlex.join(['python', 'experiment.py', 'run', '--config',
                                 f'experiments/configs/{matched_baseline.candidate}.json', *flags])
    focus_flags = ['--min-gain-pct', str(screen.min_gain_pct), '--min-gain', str(screen.min_gain),
                   '--min-t', str(screen.min_t)]
    for name in ('min_wins', 'max_penalty', 'max_drawdown'):
        if getattr(screen, name) is not None:
            focus_flags += ['--' + name.replace('_', '-'), str(getattr(screen, name))]
    focus_command = shlex.join(['python', 'experiment.py', 'focus', '--baseline', baseline, *focus_flags])
    report = (f'# {identifier}\n\n'
        f'Who: {attribution.member} / {attribution.model} / {attribution.reasoning_effort}.\n\n'
        f'## Hypothesis\n\n{claim}\n\nMechanism: {mechanism}\n\n'
        f'Baseline: [request](../runs/{baseline}/request.json), [outcome](../runs/{baseline}/outcome.json). '
        f'Frozen strategy SHA-256: `{expected}`. Parent params/seed copied.\n\n'
        f'Dataset: `{candidate.dataset}`; train only; plan `{request["evaluation"]["plan_sha256"]}`. '
        f'Protocol/fit: `{request["evaluation"]["protocol"]}` / `{request["evaluation"]["fit"]}`.\n\n'
        f'Criterion: {criterion}\n\n## Mechanism and control\n\n'
        f'Proposed, not measured. Change one mechanism; control: {control}\n\n'
        f'Keep parent risk/execution settings unless they are the declared hypothesis. '
        f'Use causal features and prefix-only fitting; account/reset policy stays in the frozen plan.\n\n'
        f'## Results\n\nNot run. Decision: pending. The copied source has no new behavior until edited.\n\n'
        f'Expose the mechanism in `strategy.py` as a constructor keyword whose default keeps the parent '
        f'behavior, then measure everything in one step (publishes the hypothesis, registers variants, '
        f'reuses the comparable baseline or measures `baseline.py`, writes `screens/<id>.md`):\n\n'
        f'```bash\npython experiment.py try {identifier} --variant off --variant on:FLAG=1\n'
        f'python experiment.py explain <variant-run> --baseline {baseline}\n```\n\n'
        f'Keep baseline.py unchanged; never relax comparison checks to reuse an incompatible score. '
        f'Record the decision here with links to the screen file. Manual equivalent:\n\n'
        f'```bash\n{baseline_command}\n{run_command}\n{focus_command}\n```\n')
    directory = store.base / identifier
    directory.mkdir(exist_ok=False)
    for name, content in {'README.md': report.encode(), 'strategy.py': source.read_bytes(),
                         'baseline.py': source.read_bytes(),
                         'hypothesis.json': json_bytes(hypothesis.model_dump()),
                         'candidate.json': json_bytes(candidate.model_dump()),
                         'baseline.json': json_bytes(matched_baseline.model_dump())}.items():
        publish(directory / name, content)
    return {'directory': str(directory), 'registered': False, 'baseline': baseline,
            'strategy_sha256': expected, 'baseline_command': baseline_command,
            'run_command': run_command, 'focus_command': focus_command,
            'next': [f'Edit experiments/{identifier}/strategy.py: one mechanism behind a constructor keyword, default off.',
                     f'python experiment.py try {identifier} --variant off --variant on:FLAG=1 '
                     '(publishes the hypothesis, registers, runs, compares, records).',
                     f'python experiment.py explain <run> --baseline {baseline} for where the difference comes from.',
                     'Write the decision in the README Results section; commit with tools/commit_paths.py.']}
