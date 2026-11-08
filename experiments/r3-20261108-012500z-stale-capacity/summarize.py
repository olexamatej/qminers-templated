"""Audit the fixed nine-policy capacity and round-trip screen."""
from pathlib import Path
import json
from experiment_tools.store import digest, publish, json_bytes, read_json

ROOT = Path.cwd()
HERE = ROOT / 'experiments/r3-20261108-012500z-stale-capacity'


def main():
    rows, plans = {}, set()
    for path in (ROOT / 'experiments/runs').glob('*/request.json'):
        request = read_json(path)
        name = request['candidate']['candidate']
        if not name.startswith('r3-stale-capacity-'):
            continue
        kind = name.removeprefix('r3-stale-capacity-')
        assert kind not in rows
        run, counts, folds = path.parent, {}, []
        outcome = read_json(run / 'outcome.json')
        assert outcome['status'] == 'completed' and outcome['completed_folds'] == 5
        assert outcome['backend'] == 'simulator._engine_native'
        assert not request['final'] and request['dataset']['id'].startswith('1021586b92a3')
        assert request['evaluation']['protocol'] == 'expanding-walk-forward-v1'
        plans.add(request['evaluation']['plan_sha256'])
        for name, expected in request['candidate']['source_sha256'].items():
            assert digest(run / 'source' / name) == expected
        for k in range(1, 6):
            folder = run / 'folds' / str(k)
            row, trace = read_json(folder / 'outcome.json'), read_json(folder / 'execution.json')
            metrics = read_json(folder / 'execution_metrics.json')
            metadata = read_json(folder / 'metadata.json')
            assert metadata['backend'] == 'simulator._engine_native'
            assert metadata['last_market_event_us'] < row['validation'][1] <= 3600000000
            assert abs(metrics['attribution_residual']) < 1e-6
            for name, expected in row['output_sha256'].items():
                assert digest(folder / name) == expected
            stats = metrics['strategy_stats']
            for name in ('packet_completed', 'packet_realized_cash', 'packet_open_cash',
                         'packet_open_inventory', 'stale_submits', 'stale_requested_lots'):
                counts[name] = counts.get(name, 0) + stats.get(name, 0)
            folds.append({'metrics': row['metrics'], 'packet_stats': stats,
                          'curve_sha256': row['output_sha256']['pnl.csv'],
                          'actions_sha256': trace['actions_sha256'],
                          'private_sha256': trace['private_sha256']})
        rows[kind] = {'run': run.name, 'metrics': outcome['metrics'], 'counts': counts,
                      'folds': folds, 'runtime_seconds': outcome['runtime_seconds']}
    assert len(rows) == 9 and len(plans) == 1
    assert rows['joint6']['metrics']['pnl'] == 165590
    assert rows['old-aged']['metrics']['pnl'] == 165511
    for a, b in zip(rows['old-aged']['folds'], rows['disabled']['folds']):
        for name in ('metrics', 'curve_sha256', 'actions_sha256', 'private_sha256'):
            assert a[name] == b[name]
    reserve, base, isolated = rows['reserve-aged'], rows['joint6'], rows['isolated-aged']
    reserve_wins = sum(a['metrics']['pnl'] > b['metrics']['pnl']
                       for a, b in zip(reserve['folds'], base['folds']))
    allocation_pass = (reserve['metrics']['pnl'] >= 1.02 * base['metrics']['pnl'] and reserve_wins >= 3
        and reserve['metrics']['breach_penalty'] <= base['metrics']['breach_penalty']
        and reserve['metrics']['drawdown_sampled'] <= base['metrics']['drawdown_sampled']
        and reserve['metrics']['pnl'] > max(rows[k]['metrics']['pnl']
                                          for k in ('reserve-only', 'reserve-mirror')))
    isolated_pass = (isolated['metrics']['pnl'] >= 500
        and isolated['counts']['packet_realized_cash'] >= 500
        and sum(f['metrics']['pnl'] > 0 for f in isolated['folds']) >= 3
        and isolated['metrics']['breach_penalty'] == 0
        and isolated['metrics']['drawdown_sampled'] <= 1000
        and isolated['metrics']['pnl'] > max(rows[k]['metrics']['pnl']
                                           for k in ('isolated-mirror', 'isolated-flat')))
    summary = {'rows': rows, 'allocation_pass': allocation_pass, 'isolated_pass': isolated_pass,
        'disabled_exact_parity': True, 'plan_sha256': next(iter(plans)),
        'analysis_sha256': digest(__file__), 'source_sha256': digest(HERE / 'strategy.py'),
        'combined_incumbent_gain': False,
        'attribution': read_json(ROOT / 'experiments/runs' / isolated['run'] / 'request.json')['attribution']}
    publish(HERE / 'summary.json', json_bytes(summary))
    print(json.dumps({k: {'run': r['run'], 'pnl': r['metrics']['pnl']}
                      for k, r in rows.items()}, indent=2))


if __name__ == '__main__':
    main()
