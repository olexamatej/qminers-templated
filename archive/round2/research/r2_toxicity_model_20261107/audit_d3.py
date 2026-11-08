"""Audit frozen D3 receipts without replaying or opening validation/test data."""
import ast
import hashlib
import json
from pathlib import Path

from experiment_tools.workflow import comparison_context

ROOT = Path(__file__).resolve().parents[2]
RUN = '20261107T210603263159Z-40ccb508c35c'
BASE = '20261107T200914766696Z-cacbe697918a'
RESTORE = {'SLOW_EMA_US': 0, 'LIM_K': 0.0, 'LIM0': 1.0, 'LIM_LO': -1.0}


def read(run, name):
    return json.loads((ROOT / 'experiments/runs' / run / name).read_text())


def audit():
    request, outcome = read(RUN, 'request.json'), read(RUN, 'outcome.json')
    baseline, base_outcome = read(BASE, 'request.json'), read(BASE, 'outcome.json')
    assert request['segment']['name'] == baseline['segment']['name'] == 'train'
    assert not request['final'] and not baseline['final']
    assert outcome['status'] == 'completed' and outcome['completed_folds'] == 5
    source = ROOT / 'experiments/runs' / RUN / 'source'
    for name, digest in request['candidate']['source_sha256'].items():
        assert hashlib.sha256((source / name).read_bytes()).hexdigest() == digest, name
    variant = (source / request['candidate']['strategy']).read_text()
    parent = (ROOT / 'experiments/runs' / BASE / 'source' /
              baseline['candidate']['strategy']).read_text()
    # Restoring the four changed constants restores the exact parent source bytes.
    lines = variant.splitlines(keepends=True)
    parent_lines = parent.splitlines(keepends=True)
    assert len(lines) == len(parent_lines)
    changed = []
    for index, (left, right) in enumerate(zip(lines, parent_lines, strict=True)):
        if left == right:
            continue
        node = ast.parse(left.strip()).body[0]
        assert isinstance(node, ast.Assign) and len(node.targets) == 1
        name = node.targets[0].id
        assert name in RESTORE and right.strip().startswith(name + ' = ')
        assert ast.literal_eval(ast.parse(right.strip()).body[0].value) == RESTORE[name]
        lines[index] = right
        changed.append(name)
    assert set(changed) == set(RESTORE) and ''.join(lines) == parent
    assert all(read(RUN, f'folds/{i}/fit.json') == read(BASE, f'folds/{i}/fit.json')
               for i in range(1, 6))
    context = comparison_context(request, outcome)
    base_context = comparison_context(baseline, base_outcome)
    differences = sorted(k for k in context.keys() | base_context.keys()
                         if context.get(k) != base_context.get(k))
    c = [f['metrics']['pnl'] for f in outcome['folds']]
    b = [f['metrics']['pnl'] for f in base_outcome['folds']]
    delta = [round(x - y, 2) for x, y in zip(c, b, strict=True)]
    checks = {'total_gt_registered_75271_16': sum(c) > 75271.16,
              'paired_wins_ge_3_descriptive': sum(x > 0 for x in delta) >= 3,
              'worst_ge_registered_9823': min(c) >= 9823,
              'penalty_le_1009': outcome['metrics']['breach_penalty'] <= 1009}
    return {'run': RUN, 'baseline': BASE,
            'audit_attribution': {'member': 'Dominik Huml', 'model': 'gpt-6.1-sol',
                                  'reasoning_effort': 'high'},
            'run_attribution_preserved': request['attribution'],
            'source_snapshot_hashes_verified': len(request['candidate']['source_sha256']),
            'flag_off_restores_exact_parent_source': True, 'changed_constants': changed,
            'hb25_fits_identical_all_folds': True,
            'strict_comparison_compatible': not differences,
            'comparison_context_differences': differences,
            'comparison_limit': 'Historical deltas are descriptive; compare rejects evaluator source drift.',
            'total': round(sum(c), 2), 'folds': c, 'penalty': outcome['metrics']['breach_penalty'],
            'lots': outcome['metrics']['traded_volume'], 'worst': min(c),
            'historical_fold_delta': delta, 'historical_total_delta': round(sum(delta), 2),
            'historical_paired_wins': sum(x > 0 for x in delta),
            'historical_f1_f4_f5_delta': round(sum(delta[i] for i in (0, 3, 4)), 2),
            'registered_checks': checks, 'decision': 'archive',
            'reason': 'Worst fold 8711 is below the preregistered absolute floor 9823.',
            'd3_1r': 'not run: prerequisite failed',
            'verification_gaps': ['No full-fold flag-off replay or fold-specific leak audit was run.']}


if __name__ == '__main__':
    print(json.dumps(audit(), indent=2))
