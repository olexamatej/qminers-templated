"""Saved-run comparison; never compares with the dashboard host environment."""
from dataclasses import dataclass
from .sources import RISK, REMOTE_RECEIPT

SCIENCE = ('numpy', 'pandas', 'scipy', 'scikit-learn')


@dataclass
class Comparison:
    level: str
    checks: list
    delta: float | None = None


def compare(candidate, baseline):
    checks = []

    def check(name, left, right, hard=True, valid=True):
        equal = left == right and valid
        checks.append({'name': name, 'candidate': left, 'baseline': right,
                       'status': '✓' if equal else ('✗' if hard else '⚠')})

    check('completed', candidate.status, baseline.status,
          valid=candidate.status == baseline.status == 'completed')
    a, b = candidate.request, baseline.request
    if any(r.get('evidence_origin') == REMOTE_RECEIPT for r in (a, b)):
        check('úplná provenance vzdáleného běhu', a.get('evidence_origin'), b.get('evidence_origin'), valid=False)
    check('evaluation protocol', a.get('evaluation', {}).get('protocol', 'legacy-single-window-v1'),
          b.get('evaluation', {}).get('protocol', 'legacy-single-window-v1'))
    check('fold schedule', a.get('evaluation', {}).get('plan_sha256'),
          b.get('evaluation', {}).get('plan_sha256'))
    for name, left, right in (
        ('dataset', (candidate.dataset, a.get('dataset', {}).get('segments')), (baseline.dataset, b.get('dataset', {}).get('segments'))),
        ('segment', a.get('segment'), b.get('segment')),
        ('account_mode', a.get('account_mode'), b.get('account_mode')),
    ):
        check(name, left, right, valid=left is not None and right is not None)
    check('final/test bez pořadí', candidate.split, baseline.split,
          valid=not (candidate.split == 'test' or baseline.split == 'test' or a.get('final') or b.get('final')))
    for name in RISK:
        left = candidate.outcome.get('execution_config', {}).get(name)
        right = baseline.outcome.get('execution_config', {}).get(name)
        check(name, left, right, valid=left is not None and right is not None)
    sa = a.get('candidate', {}).get('source_sha256', {})
    sb = b.get('candidate', {}).get('source_sha256', {})
    sim_a = {k: v for k, v in sa.items() if k.startswith('simulator/')}
    sim_b = {k: v for k, v in sb.items() if k.startswith('simulator/')}
    # Soft: the Python fallback and the native replay produce byte-identical pnl/fills on Round 1
    # (e.g. runs e23134dc6c55 vs 0a0eb06d4931), and tests/test_simulator_equivalence.py guards it.
    check('simulator source', sim_a, sim_b, hard=False, valid=bool(sim_a) and bool(sim_b))
    ea, eb = a.get('environment', {}), b.get('environment', {})
    minor = lambda version: '.'.join(str(version).split('.')[:2]) if version else None
    check('python', minor(ea.get('python')), minor(eb.get('python')), valid=bool(ea.get('python')) and bool(eb.get('python')))
    check('python patch', ea.get('python'), eb.get('python'), hard=False)
    check('implementation', ea.get('implementation'), eb.get('implementation'),
          valid=bool(ea.get('implementation')) and bool(eb.get('implementation')))
    pa, pb = ea.get('packages', {}), eb.get('packages', {})
    for name in SCIENCE:
        check(name, pa.get(name), pb.get(name), valid=name in pa and name in pb)
    check('ostatní balíky', {k: v for k, v in pa.items() if k not in SCIENCE},
          {k: v for k, v in pb.items() if k not in SCIENCE}, hard=False)
    runner = lambda sources: {k: v for k, v in sources.items() if k == 'experiment.py' or k.startswith('experiment_tools/')}
    check('runner source', runner(sa), runner(sb), hard=False)
    check('dependency sources', {k: sa.get(k) for k in ('pyproject.toml', 'uv.lock')},
          {k: sb.get(k) for k in ('pyproject.toml', 'uv.lock')}, hard=False)
    dirty_a, dirty_b = a.get('git', {}).get('tracked_changes', ''), b.get('git', {}).get('tracked_changes', '')
    check('čistý strom', dirty_a, dirty_b, hard=False, valid=not dirty_a and not dirty_b)
    level = 'incompatible' if any(c['status'] == '✗' for c in checks) else ('warning' if any(c['status'] == '⚠' for c in checks) else 'compatible')
    delta = candidate.metrics['pnl'] - baseline.metrics['pnl'] if level != 'incompatible' else None
    return Comparison(level, checks, delta)


def table_groups(runs, dataset, split, baseline=None):
    groups = {'Srovnatelné': [], 'Nesrovnatelné s baseline': [], 'Chyby a nedokončené': [], 'Nezařazené': []}
    active = baseline and baseline.dataset == dataset and baseline.split == split and baseline.status == 'completed' and split != 'test'
    for run in runs:
        if not run.request:
            groups['Nezařazené'].append((run, None))
            continue
        if run.dataset != dataset or run.split != split:
            continue
        comparison = compare(run, baseline) if active and run.status == 'completed' else None
        group = ('Chyby a nedokončené' if run.status != 'completed' else
                 'Nesrovnatelné s baseline' if comparison and comparison.level == 'incompatible' else 'Srovnatelné')
        groups[group].append((run, comparison))
    for name, rows in groups.items():
        if name == 'Srovnatelné' and active:
            rows.sort(key=lambda pair: (pair[0].id == baseline.id, pair[1].delta), reverse=True)
        else:
            rows.sort(key=lambda pair: pair[0].request.get('created_utc', pair[0].id), reverse=True)
    return groups


def sampled_change(points, start, end):
    """Last saved sample <= each boundary, without interpolation."""
    left = [p for p in points if p['timestamp_us'] <= start]
    right = [p for p in points if p['timestamp_us'] <= end]
    if not left or not right:
        return None
    return right[-1]['pnl'] - left[-1]['pnl']


def slice_delta(left, right, start, end):
    if [p['timestamp_us'] for p in left] != [p['timestamp_us'] for p in right]:
        return None
    a, b = sampled_change(left, start, end), sampled_change(right, start, end)
    return None if a is None or b is None else a - b
