"""Regenerate all feature sensitivity tables from immutable train runner records."""
from pathlib import Path
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))

from experiment_tools.store import Store
from experiment_tools.workflow import compare

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def summary():
    plan=json.loads((HERE/'plan.json').read_text())
    records={}
    attempts=[]
    for line in (HERE/'run_index.jsonl').read_text().splitlines():
        record=json.loads(line)
        attempts.append(record)
        path=ROOT/'experiments/runs'/record['run']
        out=json.loads((path/'outcome.json').read_text())
        if out['status']=='completed':
            records[record['candidate']]=(record['run'],out)
    assert len(records)==plan['budget']==92
    baseline_run,baseline=records['fs-parent']
    bm=baseline['metrics']
    store=Store(ROOT)
    def digests(run):
        streams=[json.loads((ROOT/'experiments/runs'/run/'folds'/str(i)/'execution.json').read_text()) for i in range(1,6)]
        return [(v['actions_sha256'],v['private_sha256']) for v in streams]
    baseline_streams=digests(baseline_run)
    rows=[]; families=[]
    for family in plan['families']:
        feature=family['feature']
        center=records['fs-'+feature+'-center'][1]['metrics']['pnl']
        control=records['fs-'+feature+'-control'][1]['metrics']['pnl']
        center_streams=digests(records['fs-'+feature+'-center'][0])
        group=[]
        for variant in family['variants']:
            cid=variant['candidate']; run,out=records[cid]; metrics=out['metrics']
            comparison=compare(store,[run],baseline_run)
            fold_deltas=[f['metrics']['pnl']-b['metrics']['pnl'] for f,b in zip(out['folds'],baseline['folds'])]
            gain=metrics['pnl']-bm['pnl']; gain_pct=100*gain/abs(bm['pnl'])
            penalty_ok=metrics['breach_penalty']<=bm['breach_penalty']
            dd_ok=metrics['drawdown_sampled']<=bm['drawdown_sampled']
            wins=sum(d>0 for d in fold_deltas)
            advance=(variant['name']!='control' and gain_pct>=2 and wins>=3 and penalty_ok and dd_ok and metrics['pnl']>control)
            stats=[]
            for i in range(1,6):
                execution=json.loads((ROOT/'experiments/runs'/run/'folds'/str(i)/'execution.json').read_text())
                assert 'pattern_entries' in execution['strategy_stats']
                stats.append(execution['strategy_stats'])
            row=dict(feature=feature,setting=variant['name'],candidate=cid,run=run,params=variant['params'],
                     pnl=metrics['pnl'],delta_parent=gain,delta_center=metrics['pnl']-center,
                     gain_pct=gain_pct,wins=wins,penalty=metrics['breach_penalty'],drawdown=metrics['drawdown_sampled'],
                     fold_deltas=fold_deltas,filled_lots=metrics['traded_volume'],fills=metrics['fills'],
                     entries=sum(s['pattern_entries'] for s in stats),
                     active_pct=100*sum(s['pattern_active_us_observed'] for s in stats)/(out['validation_seconds']*1e6),
                     cap_changes=sum(s['pattern_cap_changes'] for s in stats),
                     pull_calls=sum(s['pattern_pure_open_pull_calls'] for s in stats),
                     improve_calls=sum(s['pattern_quote_improve_calls'] for s in stats),
                     runtime_seconds=out['runtime_seconds'],screen='advance' if advance else 'control' if variant['name']=='control' else 'stop',
                     screen_failures=[] if advance else [reason for fail,reason in
                        [(gain_pct<2,'gain <2%'),(wins<3,'wins <3/5'),(not penalty_ok,'penalty increased'),
                         (not dd_ok,'drawdown increased'),(metrics['pnl']<=control,'did not beat control')] if fail])
            row['execution_digests']=digests(run)
            row['same_execution_as_center']=row['execution_digests']==center_streams
            row['same_execution_as_parent']=row['execution_digests']==baseline_streams
            group.append(row); rows.append(row)
        candidates=[r for r in group if r['setting']!='control']
        best=max(candidates,key=lambda r:r['pnl'])
        passed=[r for r in candidates if r['screen']=='advance']
        fam=dict(feature=feature,center_pnl=center,control_pnl=control,best_setting=best['setting'],
                 best_run=best['run'],best_pnl=best['pnl'],best_delta=best['delta_parent'],
                 best_gain_pct=best['gain_pct'],best_wins=best['wins'],best_penalty=best['penalty'],
                 best_drawdown=best['drawdown'],advance_count=len(passed),
                 best_advancing=max(passed,key=lambda r:r['pnl'])['setting'] if passed else None)
        fam['distinct_execution_paths']=len({tuple(r['execution_digests']) for r in group})
        equivalent=[r['setting'] for r in group if r['setting']!='center' and r['same_execution_as_center']]
        fam['center_equivalent_settings']=equivalent
        families.append(fam)
        report=ROOT/'experiments'/family['hypothesis']/'README.md'
        text=report.read_text()
        body='''Completed the ten frozen settings on the same five expanding scored windows. These are reset-account sums, not a full-tape PnL. The original joint6 parent is '''+f'[{bm["pnl"]:.0f}](../runs/{baseline_run}/outcome.json).'+'''

| Setting | Net PnL | Δ parent | Δ center | Wins | Penalty | Max fold DD | Active % | Entries | Screen |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
'''
        body+='\n'.join(f'| [{r["setting"]}](../runs/{r["run"]}/outcome.json) | {r["pnl"]:.0f} | {r["delta_parent"]:+.0f} | {r["delta_center"]:+.0f} | {r["wins"]}/5 | {r["penalty"]:.0f} | {r["drawdown"]:.0f} | {r["active_pct"]:.2f} | {r["entries"]} | {r["screen"]} |' for r in group)
        body+=f'''\n
Best of the nine tested non-control settings: **{best['setting']}**, net PnL {best['pnl']:.0f}, {best['gain_pct']:+.3f}% against joint6, paired deltas {best['fold_deltas']}. {len(passed)} settings meet the predeclared development screen. Decision: **{'advance to further research' if passed else 'archive this fixed screen'}**; no automatic promotion or new grid. There are {fam['distinct_execution_paths']} distinct ordered execution paths among the ten settings. Center-equivalent settings (both action and private-event digests identical in all five folds): {equivalent or 'none'}. These are not independent confirmations. Full per-setting parameters, counts, risk failures and run links are in [the shared sensitivity table](../{plan['id']}/sensitivity.json).

Interpretation is within this single-feature family. These settings are not combined with other features or with each other. The largest observed PnL is selected from exposed development data, not a new independent estimate. Event means weight callbacks rather than elapsed time. Active % is detector-state elapsed time between observed callbacks, not executed inventory exposure. Cap changes count tightened capacity computations, pull calls count eligible side calls, and improve calls count changed targets; actual orders/fills are in the runner execution record. The timing control is not activation-matched. Unproven: optimal boundaries, later-round transfer and private-data robustness.
'''
        marker='Not run. Decision pending. Runner records will own metrics; retain every setting, failure and source snapshot. No submission.'
        generated='<!-- sensitivity-results:begin -->\n'+body+'\n<!-- sensitivity-results:end -->'
        if marker in text:
            text=text.replace(marker,generated)
        else:
            start=text.index('<!-- sensitivity-results:begin -->')
            stop=text.index('<!-- sensitivity-results:end -->')+len('<!-- sensitivity-results:end -->')
            text=text[:start]+generated+text[stop:]
        report.write_text(text)
    output=dict(baseline_run=baseline_run,baseline_metrics=bm,unique_cases=len(records),attempts=len(attempts),
                features=families,rows=rows,interpretation='Predeclared single-feature train development sensitivity; no stacking, no automatic promotion, no holdout access.')
    (HERE/'sensitivity.json').write_text(json.dumps(output,indent=2,allow_nan=False)+'\n')
    import csv
    columns=['feature','setting','pnl','delta_parent','delta_center','gain_pct','wins','penalty','drawdown','active_pct','entries','screen','run']
    with (HERE/'sensitivity.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,columns,extrasaction='ignore'); writer.writeheader(); writer.writerows(rows)
    index=HERE/'README.md'
    text=index.read_text()
    table='''Completed **92 unique configurations and 460 scored folds**, retaining every fixed setting. Disabled and flow-center parity passed before economic interpretation. [All values and parameters](sensitivity.json), [CSV](sensitivity.csv), [run identities](run_index.jsonl).

| Feature | Center PnL | Best tested setting | Best PnL | Δ joint6 | Wins | Penalty | Max fold DD | Advancing settings |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
'''
    table+='\n'.join(f'| [{f["feature"]}](../r3-20261108-005942z-feature-{f["feature"]}/README.md) | {f["center_pnl"]:.0f} | {f["best_setting"]} | {f["best_pnl"]:.0f} | {f["best_delta"]:+.0f} | {f["best_wins"]}/5 | {f["best_penalty"]:.0f} | {f["best_drawdown"]:.0f} | {f["advance_count"]} |' for f in families)
    table+='''

The center and paired one-factor changes are the measured mechanisms. A best setting at a tested boundary does not establish an optimum, and independently helpful settings must not be silently stacked. Advance flags apply the original 2%/three-wins/risk/control screen; they are a work filter. This study adds 90 development trials to earlier exposure, so ranking maxima is especially susceptible to selection and concentration effects. No validation/test, final confirmation, private evaluation or submission was opened.
'''
    text=text.replace('Not run. Preserve results in central runner records and refresh generated catalog views on main. Decision pending.',table)
    index.write_text(text)
    return output


def chart(output):
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots
    labels=['center','window-short','window-long','entry-loose','entry-strict','exit-fast','exit-slow','response-less','response-more','control']
    names=[f['feature'] for f in output['features']]
    lookup={(r['feature'],r['setting']):r for r in output['rows']}
    figure=make_subplots(rows=2,cols=1,subplot_titles=['Δ net PnL versus fixed joint6','Δ net PnL versus this feature’s center'])
    for panel,key in [(1,'delta_parent'),(2,'delta_center')]:
        z=[[lookup[f,s][key] for s in labels] for f in names]
        meta=[[f"Wins {lookup[f,s]['wins']}/5; penalty {lookup[f,s]['penalty']}; DD {lookup[f,s]['drawdown']}; {lookup[f,s]['screen']}" for s in labels] for f in names]
        bound=max(abs(v) for row in z for v in row) or 1
        figure.add_trace(go.Heatmap(z=z,x=labels,y=names,zmin=-bound,zmax=bound,zmid=0,
            colorscale=[[0,'#bb3838'],[.5,'#fafafa'],[1,'#218754']],customdata=meta,
            hovertemplate='%{y}: %{x}<br>Δ PnL %{z:,.0f}<br>%{customdata}<extra></extra>',showscale=False),row=panel,col=1)
    figure.update_layout(height=1000,title='Single-feature train sensitivity — 90 frozen settings; no stacking or holdout confirmation',template='plotly_white')
    directory=ROOT/'data/tape_toolbox/feature-sensitivity-v1'; directory.mkdir(parents=True,exist_ok=True)
    figure.write_html(directory/'sensitivity.html',include_plotlyjs=True)
    print('Offline chart:',directory/'sensitivity.html')


if __name__=='__main__':
    result=summary(); chart(result)
    print(json.dumps(result['features'],indent=2))
