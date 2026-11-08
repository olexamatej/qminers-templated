"""Verify the exit comparison and standalone export; no new market measurement."""
from pathlib import Path
from experiment_tools.store import digest, json_bytes, publish, read_json
ROOT = Path.cwd()
HERE = ROOT / 'experiments/r3-20261108-013500z-stale-passive-exit'

def load_run(run):
    request, outcome = read_json(run/'request.json'), read_json(run/'outcome.json')
    assert outcome['status']=='completed' and outcome['completed_folds']==5
    assert outcome['backend']=='simulator._engine_native' and not request['final']
    assert request['dataset']['id']=='1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15'
    assert request['evaluation']['protocol']=='expanding-walk-forward-v1'
    for name, expected in request['candidate']['source_sha256'].items():
        assert digest(run/'source'/name)==expected
    folds, totals = [], {}
    for number in range(1,6):
        folder=run/'folds'/str(number)
        row, trace = read_json(folder/'outcome.json'), read_json(folder/'execution.json')
        metadata, detail = read_json(folder/'metadata.json'), read_json(folder/'execution_metrics.json')
        assert metadata['backend']=='simulator._engine_native'
        assert metadata['last_market_event_us'] < row['validation'][1] <= 3600000000
        assert abs(detail['attribution_residual'])<1e-6
        for name, expected in row['output_sha256'].items():
            assert digest(folder/name)==expected
        stats=detail['strategy_stats']
        for name in ('packet_completed','packet_realized_cash','packet_open_cash','packet_open_inventory','profit_limits','profit_cancels','packet_exits'):
            totals[name]=totals.get(name,0)+stats.get(name,0)
        folds.append({'metrics':row['metrics'],'packet_stats':stats,
                      'curve_sha256':row['output_sha256']['pnl.csv'],
                      'actions_sha256':trace['actions_sha256'],'private_sha256':trace['private_sha256']})
    return {'run':run.name,'metrics':outcome['metrics'],'totals':totals,'folds':folds,
            'runtime_seconds':outcome['runtime_seconds'],'plan_sha256':request['evaluation']['plan_sha256']}

def parity(a,b):
    for x,y in zip(a['folds'],b['folds']):
        for name in ('metrics','curve_sha256','actions_sha256','private_sha256'):
            assert x[name]==y[name]

def main():
    rows, frozen = {}, None
    for path in (ROOT/'experiments/runs').glob('*/request.json'):
        request=read_json(path); name=request['candidate']['candidate']
        if name.startswith('r3-stale-passive-exit-'):
            kind=name.removeprefix('r3-stale-passive-exit-'); assert kind not in rows
            rows[kind]=load_run(path.parent)
        elif name=='r3-stale-round-trip-frozen':
            assert frozen is None; frozen=load_run(path.parent)
    assert set(rows)=={'ioc','disabled','passive','mirror','flat'} and frozen
    assert len({r['plan_sha256'] for r in [*rows.values(),frozen]})==1
    parity(rows['ioc'],rows['disabled']); parity(rows['ioc'],frozen)
    assert rows['ioc']['metrics']['pnl']==11898
    p,b=rows['passive'],rows['ioc']
    gate=(p['metrics']['pnl']>=.8*b['metrics']['pnl'] and p['totals']['packet_realized_cash']>=500
          and sum(f['metrics']['pnl']>0 for f in p['folds'])>=3
          and p['metrics']['breach_penalty']==0
          and p['metrics']['drawdown_sampled']<=min(1000,.8*b['metrics']['drawdown_sampled'])
          and p['metrics']['pnl']>max(rows[k]['metrics']['pnl'] for k in ('mirror','flat')))
    receipt=read_json(HERE/'frozen/export.json')
    assert receipt['export_sha256']==digest(HERE/'frozen/stale_round_trip.py')
    summary={'rows':rows,'passive_screen_passed':gate,'selected':'ioc','frozen_parity_run':frozen,
             'disabled_and_export_exact_parity':True,'promoted':False,
             'original_sampled_drawdown_budget_missed':True,'combined_incumbent_gain':False,
             'analysis_sha256':digest(__file__)}
    publish(HERE/'summary.json',json_bytes(summary))
    publish(HERE/'frozen/parity.json',json_bytes({'reference':rows['ioc']['run'],'export':frozen['run'],
            'full_five_fold_metrics_curves_actions_private_parity':True,'pnl':frozen['metrics']['pnl'],
            'source_sha256':receipt['export_sha256']}))
    print(summary["selected"],frozen["metrics"])

if __name__=='__main__':
    main()
