"""Check the predeclared inventory-release policies against one native cohort."""
import csv
import hashlib
import json
from pathlib import Path
import sys
from dashboard.analysis import asof, edges

ROOT = Path(__file__).resolve().parents[2]
LABELS = ('baseline', 'disabled', 'release1', 'release5', 'cap60')


def read(path):
    return json.loads(path.read_text())


def main(run_ids, labels=LABELS):
    assert len(run_ids) == len(labels)
    result = {'policies': {}, 'parity': True}
    requests = []
    for label, run_id in zip(labels, run_ids):
        directory = ROOT / 'experiments/runs' / run_id
        request, outcome = read(directory/'request.json'), read(directory/'outcome.json')
        assert outcome['status'] == 'completed' and outcome['completed_folds'] == 5
        assert outcome['backend'] == 'simulator._engine_native'
        assert request['segment']['end_us'] == 3600000000 and not request['final']
        assert request['evaluation']['protocol'] == 'expanding-walk-forward-v1'
        requests.append(request)
        diagnostics, duration, blocks, curves, digests = [], 0, [], [], []
        for fold in outcome['folds']:
            target = directory/'folds'/str(fold['fold'])
            d = read(target/'execution.json')
            assert hashlib.sha256((target/'execution.json').read_bytes()).hexdigest() == fold['output_sha256']['execution.json']
            assert hashlib.sha256((target/'pnl.csv').read_bytes()).hexdigest() == fold['output_sha256']['pnl.csv']
            diagnostics.append(d)
            a, b = fold['validation']
            duration += read(target/'metadata.json')['actual_end_us'] - a
            with (target/'pnl.csv').open() as stream:
                points = [(int(r['timestamp_us']),float(r['pnl'])) for r in csv.DictReader(stream)]
            times, values = map(list,zip(*points))
            bounds = edges(a,b,60)
            rows = [dict(fold=fold['fold'],start_us=x,end_us=y,pnl=asof(times,values,y,0)-asof(times,values,x,0)) for x,y in zip(bounds,bounds[1:])]
            assert abs(sum(r['pnl'] for r in rows)-fold['metrics']['pnl']) < 1e-6
            blocks.extend(rows)
            curves.append(fold['output_sha256']['pnl.csv'])
            digests.append([d['actions_sha256'],d['private_sha256']])
        roles = {}
        for role in ('maker','taker'):
            marks = [d['liquidity_markout_1s'][role] for d in diagnostics]
            lots = sum(m['lots'] for m in marks)
            roles[role] = dict(lots=lots,ticks=sum(m['lot_sum_tick_lots'] for m in marks)/lots if lots else None,
                               unmatured_lots=sum(m['unmatured_lots'] for m in marks))
        best = sorted((r['pnl'] for r in blocks),reverse=True)
        result['policies'][label] = dict(run=run_id,metrics=outcome['metrics'],folds=[f['metrics']['pnl'] for f in outcome['folds']],
                                        curves=curves,digests=digests,roles=roles,
                                        inventory_ge100=sum(d['inventory_time_ge_us']['100'] for d in diagnostics)/duration,
                                        inventory_ge80=sum(d['inventory_time_ge_us']['80'] for d in diagnostics)/duration,
                                        releases=sum(d.get('strategy_stats',{}).get('release_orders',0) for d in diagnostics),
                                        loss_minute=next(r['pnl'] for r in blocks if r['start_us']==2580000000),
                                        worst_minute=min(r['pnl'] for r in blocks),
                                        top5_share=sum(best[:5])/outcome['metrics']['pnl'],
                                        terminal_inventory=[f['metrics']['inventory'] for f in outcome['folds']])
    for r in requests[1:]:
        assert r['dataset'] == requests[0]['dataset']
        assert r['environment'] == requests[0]['environment']
        assert r['evaluation']['plan_sha256'] == requests[0]['evaluation']['plan_sha256']
    baseline, disabled = (result['policies'][k] for k in ('baseline','disabled'))
    for key in ('metrics','folds','curves','digests'):
        assert baseline[key] == disabled[key],key
    original = read(ROOT/'experiments/runs/20261108T011356276907Z-7a706947599c/outcome.json')
    assert baseline['metrics'] == original['metrics']
    assert baseline['curves'] == [f['output_sha256']['pnl.csv'] for f in original['folds']]
    for label in labels[2:]:
        d = result['policies'][label]
        delta = [x-y for x,y in zip(d['folds'],baseline['folds'])]
        pnl_ratio = d['metrics']['pnl']/baseline['metrics']['pnl']
        dd_ratio = d['metrics']['drawdown_sampled']/baseline['metrics']['drawdown_sampled']
        penalty_ok = d['metrics']['breach_penalty'] <= baseline['metrics']['breach_penalty']
        marks_ok = all(d['roles'][k]['ticks'] >= baseline['roles'][k]['ticks']-.03 for k in ('maker','taker'))
        economics = pnl_ratio >= 1.02 and sum(x>0 for x in delta)>=3 and dd_ratio<=1 and penalty_ok and marks_ok
        risk = pnl_ratio>=.98 and dd_ratio<=.8 and baseline['inventory_ge100']-d['inventory_ge100']>=.1 and penalty_ok and marks_ok and all(x>=.9*y for x,y in zip(d['folds'],baseline['folds']))
        d.update(delta=delta,pnl_ratio=pnl_ratio,dd_ratio=dd_ratio,markout_floor_passed=marks_ok,
                 economic_screen=economics,risk_screen=risk)
    return result


if __name__ == '__main__':
    assert asof([0,2],[0,10],1)==0
    print(json.dumps(main(sys.argv[1:]),indent=2,allow_nan=False))
