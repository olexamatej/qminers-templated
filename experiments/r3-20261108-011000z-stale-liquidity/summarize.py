"""Summarize and verify the fixed stale-liquidity screen; no new market replay."""
from pathlib import Path
import json

from experiment_tools.store import digest, json_bytes, publish, read_json

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
PREFIX = 'r3-stale-liquidity-'


def main():
    rows, evidence = {}, {}
    for request_path in (ROOT / 'experiments/runs').glob('*/request.json'):
        request = read_json(request_path)
        identifier = request['candidate']['candidate']
        if not identifier.startswith(PREFIX):
            continue
        kind = identifier[len(PREFIX):]
        assert kind not in rows, 'Summarize repeat attempts separately'
        run = request_path.parent
        outcome = read_json(run / 'outcome.json')
        assert outcome['status'] == 'completed' and outcome['completed_folds'] == 5
        assert outcome['backend'] == 'simulator._engine_native'
        assert request['dataset']['id'] == '1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15'
        assert request['evaluation']['protocol'] == 'expanding-walk-forward-v1'
        assert request['evaluation']['fit'] == 'fixed'
        assert request['evaluation']['model_available_us'] == 1 and not request['final']
        for name, expected in request['candidate']['source_sha256'].items():
            assert digest(run / 'source' / name) == expected
        stale = {'lots': 0, 'matches': 0, 'markout_1s_lots': 0, 'markout_1s_sum': 0.}
        counts = {'stale_candidates': 0, 'stale_capacity_waits': 0,
                  'stale_requested_lots': 0, 'stale_submits': 0}
        fold_rows = []
        for number in range(1, 6):
            folder = run / 'folds' / str(number)
            row = read_json(folder / 'outcome.json')
            metadata = read_json(folder / 'metadata.json')
            diagnostics = read_json(folder / 'execution_metrics.json')
            execution = read_json(folder / 'execution.json')
            for name, expected in row['output_sha256'].items():
                assert digest(folder / name) == expected
            lo, hi = row['validation']
            assert 1095 <= lo < hi <= 3600000000
            assert metadata['backend'] == 'simulator._engine_native'
            assert metadata['last_market_event_us'] < hi
            assert abs(diagnostics['attribution_residual']) < 1e-6
            per_fold_lots = per_fold_marks = per_fold_sum = 0
            for name, group in diagnostics['groups'].items():
                if name.startswith('stale_'):
                    stale['lots'] += group['volume']
                    stale['matches'] += group['matches']
                    stale['markout_1s_lots'] += group['markout_1s_lots']
                    stale['markout_1s_sum'] += group['markout_1s_sum']
                    per_fold_lots += group['volume']
                    per_fold_marks += group['markout_1s_lots']
                    per_fold_sum += group['markout_1s_sum']
            for name in counts:
                counts[name] += diagnostics['strategy_stats'].get(name, 0)
            fold_rows.append({'pnl': row['metrics']['pnl'],
                'result': read_json(folder / 'result.json'),
                'curve_sha256': row['output_sha256']['pnl.csv'],
                'actions_sha256': execution['actions_sha256'],
                'private_sha256': execution['private_sha256'],
                'stale_lots': per_fold_lots, 'stale_markout_1s_lots': per_fold_marks,
                'stale_markout_1s_sum': per_fold_sum})
        stale['markout_1s_per_lot'] = (stale['markout_1s_sum'] / stale['markout_1s_lots']
                                      if stale['markout_1s_lots'] else None)
        rows[kind] = {'run': run.name, 'metrics': outcome['metrics'],
                      'folds': fold_rows, 'stale': stale, 'counts': counts,
                      'runtime_seconds': outcome['runtime_seconds']}
        evidence[kind] = request['evaluation']['plan_sha256']
    assert set(rows) == {'baseline', 'disabled', 'aged', 'agefree', 'mirror'}
    assert len(set(evidence.values())) == 1
    baseline = rows['baseline']
    assert baseline['metrics']['pnl'] == 165590
    for a, b in zip(baseline['folds'], rows['disabled']['folds']):
        for name in ('result', 'curve_sha256', 'actions_sha256', 'private_sha256'):
            assert a[name] == b[name]
    for kind, row in rows.items():
        row['delta_pnl'] = row['metrics']['pnl'] - baseline['metrics']['pnl']
        row['paired_deltas'] = [a['pnl'] - b['pnl'] for a, b in zip(row['folds'], baseline['folds'])]
        row['positive_folds'] = sum(delta > 0 for delta in row['paired_deltas'])
    aged = rows['aged']
    passed = (aged['delta_pnl'] >= .02 * baseline['metrics']['pnl']
              and aged['positive_folds'] >= 3
              and aged['metrics']['breach_penalty'] <= baseline['metrics']['breach_penalty']
              and aged['metrics']['drawdown_sampled'] <= baseline['metrics']['drawdown_sampled']
              and aged['metrics']['pnl'] > max(rows[k]['metrics']['pnl'] for k in ('agefree', 'mirror')))
    summary = {'attribution': read_json(ROOT / 'experiments/runs' / aged['run'] / 'request.json')['attribution'],
               'scope': 'R3 train five expanding folds only; 5ms latency; fixed inherited weights',
               'models': rows, 'criterion_passed': passed, 'decision': 'archive' if not passed else 'inspect',
               'disabled_parity': True, 'plan_sha256': next(iter(evidence.values())),
               'source_sha256': digest(HERE / 'strategy.py'), 'analysis_sha256': digest(__file__),
               'bot_identity_claim': False, 'independent_profit_from_markout_claim': False}
    publish(HERE / 'summary.json', json_bytes(summary))
    print(json.dumps({kind: {'pnl': row['metrics']['pnl'], 'delta': row['delta_pnl'],
                            'fold_deltas': row['paired_deltas'], 'stale': row['stale']}
                      for kind, row in rows.items()}, indent=2))


if __name__ == '__main__':
    main()
