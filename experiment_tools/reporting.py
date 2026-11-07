"""Describe what a saved score measures; never infer comparability from PnL."""

import math


def score_context(request, outcome):
    evaluation = request.get('evaluation') or {}
    protocol = evaluation.get('protocol', 'legacy-single-window-v1' if not evaluation else 'unknown')
    folds = outcome.get('folds') or []
    planned = evaluation.get('folds') or []
    issues = []
    intervals = []
    for fold in folds:
        interval = fold.get('validation')
        if interval is None and fold.get('fold') is not None:
            interval = next((f.get('validation') for f in planned if f.get('fold') == fold.get('fold')), None)
        if isinstance(interval, (list, tuple)) and len(interval) == 2 and all(
                isinstance(v, (int, float)) and math.isfinite(v) for v in interval) and interval[1] > interval[0]:
            intervals.append(list(interval))
    complete = outcome.get('status') == 'completed'
    count = len(folds)
    expected = outcome.get('planned_folds', len(planned) or None)
    if evaluation and (not count or expected is None or count != expected):
        issues.append('missing or incomplete folds')
    fold_ids = [f.get('fold') for f in folds]
    if evaluation and (None in fold_ids or len(set(fold_ids)) != count):
        issues.append('missing or duplicate fold IDs')
    if evaluation and len(intervals) != count:
        issues.append('missing scored intervals')
    if not evaluation:
        segment = request.get('segment') or {}
        start, end = segment.get('start_us'), segment.get('end_us')
        if isinstance(start, (int, float)) and isinstance(end, (int, float)) and end > start:
            intervals = [[start, end]]
    seconds = sum(b - a for a, b in intervals) / 1e6 if intervals else None
    # Summed evaluation time is intentional: overlapping folds are separate accounts.
    if evaluation and len(intervals) != count:
        seconds = None
    recorded_seconds = outcome.get('validation_seconds')
    if seconds is not None and recorded_seconds is not None and not math.isclose(seconds, recorded_seconds, abs_tol=1e-6):
        issues.append('duration mismatch')
    metrics = outcome.get('metrics') or {}
    pnl = metrics.get('pnl') if complete else None
    fold_pnl = [f.get('metrics', f).get('pnl') for f in folds]
    if evaluation and pnl is not None and (not count or any(p is None for p in fold_pnl)):
        issues.append('missing fold PnL')
    elif evaluation and pnl is not None and not math.isclose(sum(fold_pnl), pnl, rel_tol=1e-10, abs_tol=0.01):
        issues.append('PnL sum mismatch')
    valid = complete and not issues
    return {
        'protocol': protocol,
        'fit': evaluation.get('fit', 'unknown'),
        'plan_sha256': evaluation.get('plan_sha256'),
        'account_mode': evaluation.get('account_mode', request.get('account_mode', 'unknown')),
        'aggregation': 'sum of independent fold PnL' if evaluation else 'single account PnL',
        'completed_folds': count if evaluation else None,
        'planned_folds': expected,
        'scored_intervals_us': intervals,
        'scored_seconds': seconds,
        'pnl_mean_fold': pnl / count if valid and evaluation and count else None,
        'pnl_per_minute': pnl * 60 / seconds if valid and pnl is not None and seconds else None,
        'issues': issues,
    }


def context_cells(request, outcome):
    context = score_context(request, outcome)
    intervals = '; '.join(f'[{a / 1e6:g},{b / 1e6:g})' for a, b in context['scored_intervals_us']) or 'unknown'
    seconds = context['scored_seconds']
    duration = f'{seconds / 60:g} min' if seconds is not None else 'unknown duration'
    if request.get('evaluation'):
        accounts = f"Σ {context['completed_folds']}/{context['planned_folds'] or '?'} folds"
    else:
        accounts = '1 account'
    plan = (context['plan_sha256'] or 'unknown')[:12]
    details = f"{context['protocol']} / fit={context['fit']} / plan={plan}"
    scope = f"{accounts}; {duration}; seconds {intervals}; {context['account_mode']}"
    if context['issues']:
        scope += '; WARNING: ' + ', '.join(context['issues'])
    number = lambda v: f'{v:g}' if v is not None else '—'
    return [details, scope, number(context['pnl_mean_fold']), number(context['pnl_per_minute'])]


def full_tape_cell(request, outcome):
    """Only an explicit whole-dataset single account can supply full-tape PnL."""
    dataset = request.get('dataset') or {}
    segment = request.get('segment') or {}
    first, last = dataset.get('first_us'), dataset.get('last_us')
    if (not request.get('evaluation') and not outcome.get('folds') and first is not None and last is not None
            and segment.get('start_us') == first and segment.get('end_us') == last + 1
            and outcome.get('status') == 'completed' and 'pnl' in (outcome.get('metrics') or {})):
        return f"{outcome['metrics']['pnl']:g}; 1 continuous account; [{first},{last + 1}) µs"
    return 'unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence'


def fold_scores_cell(request, outcome):
    if not request.get('evaluation'):
        return 'samostatný replay úseku; PnL celkem ve sloupci vlevo'
    if outcome.get('status') != 'completed':
        return 'pending — hodnocení není dokončené'
    return '; '.join(f"F{f.get('fold', '?')}: {f.get('metrics', f).get('pnl', 'unavailable')}"
                     for f in outcome.get('folds', [])) or 'unavailable — foldy nejsou uloženy'
