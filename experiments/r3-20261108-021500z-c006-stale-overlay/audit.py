"""Audit captured combined-account train runs; never launch a measurement."""
import json
from pathlib import Path
from experiment_tools.store import digest, read_json

ROOT = Path.cwd()
HERE = ROOT / 'experiments/r3-20261108-021500z-c006-stale-overlay'
PREFIX = 'r3-c006-stale-'


def load_run(folder):
    request, outcome = read_json(folder / 'request.json'), read_json(folder / 'outcome.json')
    assert outcome['status'] == 'completed' and outcome['completed_folds'] == 5
    assert outcome['backend'] == 'simulator._engine_native' and not request['final']
    assert request['dataset']['id'] == '1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15'
    assert request['evaluation']['protocol'] == 'expanding-walk-forward-v1'
    for name, expected in request['candidate']['source_sha256'].items():
        assert digest(folder / 'source' / name) == expected
    folds, totals, groups = [], {}, {}
    for number in range(1, 6):
        path = folder / 'folds' / str(number)
        row, trace = read_json(path / 'outcome.json'), read_json(path / 'execution.json')
        metadata, detail = read_json(path / 'metadata.json'), read_json(path / 'execution_metrics.json')
        assert metadata['backend'] == 'simulator._engine_native'
        assert metadata['last_market_event_us'] < row['validation'][1] <= 3600000000
        assert row['validation'][0] >= 1350000000
        assert abs(detail['attribution_residual']) < 1e-6
        for name, expected in row['output_sha256'].items():
            assert digest(path / name) == expected
        stats = detail['strategy_stats']
        for name, value in stats.items():
            if name.startswith('stale_') and name not in ('stale_open_lots', 'stale_packet_sign'):
                totals[name] = totals.get(name, 0) + value
        for name, group in detail['groups'].items():
            for metric in ('volume', 'markout_1s_sum', 'markout_1s_lots', 'cash', 'inventory', 'terminal_mark_pnl'):
                if metric in group:
                    groups.setdefault(name, {}).setdefault(metric, 0)
                    groups[name][metric] += group[metric]
        folds.append(dict(metrics=row['metrics'], stats=stats,
                          curve_sha256=row['output_sha256']['pnl.csv'],
                          actions_sha256=trace['actions_sha256'], private_sha256=trace['private_sha256']))
    return dict(run=folder.name, metrics=outcome['metrics'], totals=totals, groups=groups, folds=folds,
                runtime_seconds=outcome['runtime_seconds'], plan_sha256=request['evaluation']['plan_sha256'])


def main():
    rows = {}
    for path in (ROOT / 'experiments/runs').glob('*/request.json'):
        request = read_json(path)
        name = request['candidate']['candidate']
        if name.startswith(PREFIX):
            name = name.removeprefix(PREFIX)
            assert name not in rows
            rows[name] = load_run(path.parent)
    assert set(rows) == {'baseline', 'disabled', 'timed', 'parent-exits', 'mirror'}
    assert len({r['plan_sha256'] for r in rows.values()}) == 1
    base = rows['baseline']
    for x, y in zip(base['folds'], rows['disabled']['folds']):
        for name in ('metrics', 'curve_sha256', 'actions_sha256', 'private_sha256'):
            assert x[name] == y[name]
    for name, row in rows.items():
        row['delta_pnl'] = row['metrics']['pnl'] - base['metrics']['pnl']
        row['paired_fold_deltas'] = [x['metrics']['pnl'] - y['metrics']['pnl']
                                     for x, y in zip(row['folds'], base['folds'])]
        row['paired_wins'] = sum(d > 0 for d in row['paired_fold_deltas'])
    primary = rows['timed']
    gates = dict(gain=primary['metrics']['pnl'] >= 1.02 * base['metrics']['pnl'],
                 paired_wins=primary['paired_wins'] >= 3,
                 penalty=primary['metrics']['breach_penalty'] <= base['metrics']['breach_penalty'],
                 drawdown=primary['metrics']['drawdown_sampled'] <= base['metrics']['drawdown_sampled'],
                 mirror=primary['metrics']['pnl'] > rows['mirror']['metrics']['pnl'])
    summary = dict(rows=rows, primary_gates=gates, screen_passed=all(gates.values()),
                   exact_disabled_parity=True, analysis_sha256=digest(__file__))
    (HERE / 'summary.json').write_text(json.dumps(summary, indent=2, sort_keys=True) + '\n')
    for name, row in rows.items():
        print(name, row['metrics'], 'delta', row['delta_pnl'], 'wins', row['paired_wins'], row['totals'])
    print('Primary gates:', gates)


if __name__ == '__main__':
    main()
