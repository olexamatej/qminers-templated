"""Derive the complete second policy surface from immutable central runner evidence."""
from pathlib import Path
import csv,json,sys,datetime
ROOT=Path.cwd();sys.path.insert(0,str(ROOT))
from experiment_tools.store import Store,json_bytes,publish
from experiment_tools.workflow import compare


def main():
    c=ROOT/'research/yx_20261107';store=Store(ROOT)
    state=json.loads((c/'runtime.json').read_text());ids=state['experiment_ids']
    rows=[json.loads(x) for x in (c/'tranche2-launch-records.jsonl').read_text().splitlines()]
    assert len(rows)==85
    control={r['label']:r['run'] for r in rows if r['stage']=='controls'}
    outcomes={r['run']:json.loads((store.run_dir(r['run'])/'outcome.json').read_text()) for r in rows}
    requests={r['run']:store.request(r['run']) for r in rows}
    for outcome in outcomes.values():assert outcome['status']=='completed' and outcome['completed_folds']==5
    def comparison(run,baseline):
        m,b=outcomes[run]['metrics'],outcomes[baseline]['metrics']
        paired=[f['metrics']['pnl']-g['metrics']['pnl'] for f,g in zip(outcomes[run]['folds'],outcomes[baseline]['folds'],strict=True)]
        ratio=(m['pnl']-b['pnl'])/abs(b['pnl']) if b['pnl'] else None
        passed=ratio is not None and ratio>=.01 and sum(x>0 for x in paired)>=4 and m['breach_penalty']<=b['breach_penalty'] and m['worst_fold_pnl']>=b['worst_fold_pnl']
        return dict(run=baseline,delta=sum(paired),paired=paired,wins=sum(x>0 for x in paired),relative=ratio,passes=passed)
    surface=[]
    for row in rows:
        run=row['run'];out=outcomes[run];q=requests[run];m=out['metrics'];stats=[];order_types={'ioc':{},'limit':{}};inventory={str(x):0 for x in (80,90,100)};rss=[]
        for fold in out['folds']:
            d=store.run_dir(run)/'folds'/str(fold['fold']);e=json.loads((d/'execution.json').read_text())
            assert e['filled_lots']==fold['metrics']['traded_volume']
            stats.append(e['strategy_stats'])
            for kind in order_types:
                for key in ('orders','requested_lots','filled_lots','fill_matches'):
                    order_types[kind][key]=order_types[kind].get(key,0)+e['by_order_type'][kind].get(key,0)
            for key in inventory:inventory[key]+=e['inventory_time_ge_us'][key]/1e6
            rss.append(json.loads((d/'metadata.json').read_text())['process_max_rss_kib'])
        parent=control['ladder'] if row['family']=='Yx34' else control['policy']
        result={**row,'params':q['candidate']['params'],'metrics':m,
            'fold_pnl':[f['metrics']['pnl'] for f in out['folds']],
            'parent':comparison(run,parent) if row['stage']=='main' else None,
            'delta_hb5':m['pnl']-outcomes[control['hb5']]['metrics']['pnl'],
            'delta_hb8':m['pnl']-outcomes[control['hb8']]['metrics']['pnl'],
            'delta_hb5_r2ref':m['pnl']-outcomes[control['hb5-r2ref']]['metrics']['pnl'],
            'runtime_seconds':out['runtime_seconds'],'peak_worker_rss_kib':max(rss),
            'order_types':order_types,'inventory_time_ge_seconds':inventory,'fold_stats':stats,
            'performance':json.loads((store.run_dir(run)/'performance.json').read_text())}
        surface.append(result)
    for row in surface:
        p=row['params'];base=None
        if row['family'] in ('Yx7','Yx8') and p['K']!=0:
            base=next(x['run'] for x in surface if x['family']=='Yx7' and x['params']['K']==0 and x['params']['H0']==p['H0'])
        if row['family']=='Yx9' and (p['DISCOUNT'] or p['VOL_ADD']):
            base=next(x['run'] for x in surface if x['family']=='Yx9' and x['params']['H0']==p['H0'] and x['params']['DISCOUNT']==0 and x['params']['VOL_ADD']==0)
        if row['family']=='Yx35':base=control['static-'+str(p['BAND'])]
        row['matched_mechanism']=comparison(row['run'],base) if base else None
    comparisons=c/'tranche2-comparisons';comparisons.mkdir(exist_ok=True)
    ranking=[]
    for family in sorted({r['family'] for r in rows if r['stage']=='main'},key=lambda x:int(x[2:])):
        group=[r for r in surface if r['family']==family];parent=control['ladder' if family=='Yx34' else 'policy']
        for label,baseline in [('parent',parent),('hb5',control['hb5']),('hb8',control['hb8']),('hb5-r2ref',control['hb5-r2ref'])]:
            publish(comparisons/f'{family}-{label}.json',json_bytes(compare(store,[r['run'] for r in group],baseline)))
        best=max(group,key=lambda x:x['metrics']['pnl']);passed=[r for r in group if r['parent']['passes']]
        mechanistic=[r for r in passed if r['matched_mechanism'] is None or r['matched_mechanism']['delta']>0 and r['matched_mechanism']['wins']>=4]
        if family in ('Yx7','Yx9'):mechanistic=[r for r in mechanistic if r['matched_mechanism'] is not None]
        verdict='supported' if mechanistic else ('refuted within tested grid' if best['parent']['delta']<=0 else 'inconclusive')
        if family=='Yx15':verdict='inconclusive' # Additional realized depth lots are unavailable in this observer version.
        record=dict(family=family,candidates=len(group),best=best['label'],run=best['run'],pnl=best['metrics']['pnl'],delta=best['parent']['delta'],passes=len(passed),mechanism_passes=len(mechanistic),verdict=verdict)
        ranking.append(record)
        report=ROOT/'experiments'/ids[family]/'README.md';text=report.read_text();text=text.replace('Not run. Verdict pending.','All preregistered tranche2 evaluations completed remotely; see detailed evidence below.')
        table='\n'.join(f"| {r['label']} | {r['metrics']['pnl']:.2f} | {r['parent']['delta']:+.2f} | {r['parent']['wins']}/5 | {r['metrics']['breach_penalty']:.2f} | {r['metrics']['worst_fold_pnl']:.2f} | {r['runtime_seconds']:.2f} | {r['parent']['passes']} |" for r in group)
        note=''
        if family in ('Yx7','Yx8','Yx9'):note='Matched same-H0 static controls are also compared in the surface. A higher static hurdle alone does not support dynamic indexing/hybrid adaptation.'
        if family=='Yx35':note='Every selective candidate is paired with its same-band static control in the surface; full-band PnL alone does not establish selective capacity value.'
        if family=='Yx15':note='Requested incremental depth lots and quoted surplus are in fold_stats. Actual fills by incremental price level and matured incremental markout are unavailable; this limits the mechanism verdict even if aggregate PnL passes.'
        if family=='Yx34':note='Forecast driver is a simple market touch-imbalance proxy, not a trained HB8 predictor. This independent ladder result is not transferred to HB5/HB8.'
        text+='\n### Complete tranche2 surface\n\n'+f'Family verdict: **{verdict}** within this declared grid. {len(passed)}/{len(group)} pass the registered economic screen against the isolated parent; {len(mechanistic)} also satisfy the applicable matched mechanism comparison. Workflow: archive research evidence; no active strategy change or submission. '+note+'\n\n'
        text+=f"Parent [{parent}](../runs/{parent}/outcome.json), exact controls and full params/fold deltas/execution counts/inventory/runtime/source identities are linked from [surface](../../research/yx_20261107/tranche2-surface.json) and [guarded comparisons](../../research/yx_20261107/tranche2-comparisons/{family}-parent.json).\n\n"
        text+='| Config | PnL | Delta parent | Positive folds | Penalty | Worst fold | Batch seconds | Economic pass |\n| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |\n'+table+'\n\n'
        text+='Sampled drawdown is max within each reset fold; penalty amount, time abs(I)>=80/90/100 and LIMIT/IOC requested/filled lots are in the surface. LIMIT is a submission type, not guaranteed passive. Queue-at-fill, callback p95 and matured fill markouts are unavailable in this source version. Timing includes prepare/fit/replay/cache; summed parallel phase CPU durations are not wall time. Maximum chosen grid point is development evidence only; no independent confirmation, no future-round claim.\n'
        text+=f"\n| {datetime.datetime.now(datetime.timezone.utc).isoformat()} / complete remote surface | LufyCZ / gpt-6-astra / xhigh | {len(group)} immutable five-fold candidates | {verdict}; archive |\n"
        report.write_text(text)
        for phase in ('measure','evaluate'):state['nodes'][family+'.'+phase]=dict(state='done',evidence=f'experiments/{ids[family]}/README.md')
    publish(c/'tranche2-surface.json',json_bytes(surface));publish(c/'tranche2-ranking.json',json_bytes(ranking))
    with (c/'tranche2-surface.csv').open('x',newline='') as f:
        writer=csv.writer(f);writer.writerow(['family','label','run','params','pnl','delta_parent','paired_wins','penalty','worst_fold','runtime_seconds'])
        for r in surface:writer.writerow([r['family'],r['label'],r['run'],json.dumps(r['params']),r['metrics']['pnl'],r['parent']['delta'] if r['parent'] else '',r['parent']['wins'] if r['parent'] else '',r['metrics']['breach_penalty'],r['metrics']['worst_fold_pnl'],r['runtime_seconds']])
    state['budget']['completed_main']=121;state['budget']['completed_controls']=18;state['budget']['completed_tranche2']=85
    state['checkpoint_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();(c/'runtime.json').write_bytes(json_bytes(state))
    print(json.dumps(dict(controls={k:outcomes[v]['metrics']['pnl'] for k,v in control.items()},families=ranking),indent=2))

if __name__=='__main__':main()
