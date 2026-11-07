"""Summarize all thirteen frozen sources, retaining failures and missing evidence."""
import argparse
import math
from pathlib import Path

from run_remote import NAMES, ROOT, SETTINGS, fold_plan, read, save

METRICS = ('pnl', 'breach_penalty', 'fills', 'traded_volume', 'drawdown_sampled')
FULL_REASON = 'Unavailable: remote API supports five train folds only; no exact-source full replay was measured.'


def comparison(row, reference):
    if row['status'] != 'completed' or reference['status'] != 'completed':
        return None
    delta = [a['metrics']['pnl'] - b['metrics']['pnl'] for a, b in zip(row['folds'], reference['folds'])]
    return dict(pnl_delta=row['metrics']['pnl'] - reference['metrics']['pnl'],
                per_fold_pnl_delta=delta, paired_wins=sum(d > 0 for d in delta),
                penalty_delta=row['metrics']['breach_penalty'] - reference['metrics']['breach_penalty'],
                drawdown_delta=row['metrics']['drawdown_sampled'] - reference['metrics']['drawdown_sampled'])


def checked_outcome(outcome):
    folds = outcome.get('folds', [])
    if len(folds) != 5 or [f.get('fold') for f in folds] != [1, 2, 3, 4, 5]:
        return 'Completed response lacks all five ordered fold metrics'
    if [f.get('validation') for f in folds] != [f['validation'] for f in fold_plan()]:
        return 'Returned fold boundaries differ from the frozen contract'
    actual_config = outcome.get('execution_config', {})
    if any(actual_config.get(key) != value for key, value in SETTINGS.items()):
        return 'Returned execution settings are missing or differ from the frozen contract'
    for metrics in [outcome.get('metrics', {}), *(f.get('metrics', {}) for f in folds)]:
        if any(isinstance(metrics.get(k), bool) or not isinstance(metrics.get(k), (int, float))
               or not math.isfinite(metrics[k]) for k in METRICS):
            return 'Required finite PnL/penalty/fills/volume/drawdown metrics are missing'
    for key in METRICS:
        expected = (max(f['metrics'][key] for f in folds) if key == 'drawdown_sampled'
                    else sum(f['metrics'][key] for f in folds))
        if not math.isclose(expected, outcome['metrics'][key], rel_tol=1e-9, abs_tol=1e-6):
            return 'Aggregate does not match returned fold metrics'
    return None


def summarize(out, root=ROOT):
    journal = read(out / 'remote-jobs.json')
    rows = []
    for name in NAMES:
        record = journal['jobs'].get(name, {})
        row = dict(name=name, status=record.get('status', 'not-started'),
                   source_sha256=record.get('source_sha256'), run=record.get('run'),
                   remote_job=record.get('job'), reason=record.get('reason'),
                   metrics=None, folds=[], full_pnl=None, full_unavailable_reason=FULL_REASON)
        if record.get('run'):
            path = root / 'experiments/runs' / record['run'] / 'remote-response.json'
            if path.exists():
                outcome = read(path).get('outcome', {})
                row['metrics'] = outcome.get('metrics')
                row['folds'] = outcome.get('folds', [])
                if outcome.get('status') == 'failed':
                    row['reason'] = outcome.get('error', 'Remote evaluation failed')
                if row['status'] == 'completed':
                    reason = checked_outcome(outcome)
                    if reason:
                        row.update(status='invalid-evidence', reason=reason)
            elif row['status'] == 'completed':
                row.update(status='invalid-evidence', reason='Completed response is missing')
        rows.append(row)
    baseline, full = rows[0], rows[2]
    for row in rows:
        row['versus_baseline'] = comparison(row, baseline)
        row['versus_full'] = comparison(row, full)
        pair = row['versus_baseline']
        row['contribution_gate'] = None
        row['goal_30000'] = None
        if pair is not None:
            row['contribution_gate'] = (
                row['metrics']['pnl'] >= baseline['metrics']['pnl'] * 1.02
                and pair['paired_wins'] >= 4 and min(pair['per_fold_pnl_delta']) >= -1000
                and pair['penalty_delta'] <= 250
                and row['metrics']['drawdown_sampled'] <= 1.10 * baseline['metrics']['drawdown_sampled'])
            row['goal_30000'] = pair['pnl_delta'] >= 30000
    result = dict(schema_version=1, rows=rows, full_unavailable_reason=FULL_REASON,
                  limitation='Public exposed development tape. Client receipts are not original remote requests; no independent statistical confirmation.')
    save(out / 'results.json', result)
    lines = ['| Variant | Status | WF PnL | vs baseline | vs full | Penalty | Sampled DD | Gate | Full |',
             '| --- | --- | ---: | ---: | ---: | ---: | ---: | --- | --- |']
    def number(value):
        return '-' if value is None else f'{value:.2f}'
    for row in rows:
        metrics = row['metrics'] or {}
        lines.append('| ' + ' | '.join((row['name'], row['status'], number(metrics.get('pnl')),
            number((row['versus_baseline'] or {}).get('pnl_delta')),
            number((row['versus_full'] or {}).get('pnl_delta')),
            number(metrics.get('breach_penalty')), number(metrics.get('drawdown_sampled')),
            str(row['contribution_gate']), 'unavailable')) + ' |')
    lines.extend(['', FULL_REASON, '', 'Per-fold metrics, paired deltas and failure reasons: results.json.', '', result['limitation']])
    (out / 'results.md').write_text('\n'.join(lines) + '\n')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    summarize(args.out)
