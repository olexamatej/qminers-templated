"""Validate retained runner evidence and derive family comparisons for the frozen Yx queue."""
from pathlib import Path
import csv
import hashlib
import json
from datetime import datetime, timezone
import sys

ROOT=Path.cwd()
sys.path.insert(0,str(ROOT))
from experiment_tools.store import Store, json_bytes
from experiment_tools.workflow import compare
from experiment_tools.models import Attribution

def read(path):return json.loads(path.read_text())

def main():
    campaign=ROOT/'research/yx_20261107'
    state=read(campaign/'runtime.json'); ids=state['experiment_ids'];store=Store(ROOT)
    if (campaign/'ranking.json').exists():
        raise FileExistsError('This checkpoint already exists; preserve it and register a new revision.')
    queue=read(campaign/'queue.json')
    receipts=[json.loads(line) for line in (campaign/'launch-records.jsonl').read_text().splitlines()]
    assert len(receipts)==len(queue)==65
    assert {r['config'] for r in receipts}=={r['config'] for r in queue}
    assert len({r['run'] for r in receipts})==65
    requests={};outcomes={}
    for row in receipts:
        run=row['run'];folder=store.run_dir(run)
        request=read(folder/'request.json');outcome=read(folder/'outcome.json')
        assert request['segment']['name']=='train' and not request['final']
        assert request['attribution']==state['attribution']
        assert request['evaluation']['requested_spec']['folds']==(20 if row['stage']=='crash' else 5)
        assert outcome['status']=='completed' and outcome['completed_folds']==outcome['planned_folds']
        assert outcome['backend']=='simulator._engine_native'
        assert request['candidate']==read(ROOT/row['config'])
        for name,expected in request['candidate']['source_sha256'].items():
            assert hashlib.sha256((folder/'source'/name).read_bytes()).hexdigest()==expected,(run,name)
        for fold in outcome['folds']:
            f=folder/'folds'/str(fold['fold'])
            for name,expected in fold.get('output_sha256',{}).items():
                assert hashlib.sha256((f/name).read_bytes()).hexdigest()==expected
            if row['observe']:
                sidecar=read(f/'execution.json')
                assert sidecar['filled_lots']==fold['metrics']['traded_volume']
                assert sidecar['inventory_time_ge_us']['80']>=sidecar['inventory_time_ge_us']['90']>=sidecar['inventory_time_ge_us']['100']>=0
        requests[run]=request;outcomes[run]=outcome
    controls={r['label']:r['run'] for r in receipts if r['stage']=='controls'}
    parents={'Yx13':'hb5-strict','Yx16':'hb5-strict','Yx20':'hb8','Yx22':'hb8','Yx25':'hb8','Yx31':'hb8','Yx33':'touch-control'}
    comparisons=campaign/'comparisons';comparisons.mkdir(exist_ok=True)
    for family,parent in parents.items():
        runs=[r['run'] for r in receipts if r['family']==family and r['stage']=='main']
        for name,baseline in [('parent',controls[parent]),('hb8',controls['hb8']),('hb5',controls['hb5'])]:
            (comparisons/f'{family}-{name}.json').write_bytes(json_bytes(compare(store,runs,baseline)))
    for carrier in ('hb5','hb8'):
        runs=[r['run'] for r in receipts if r['stage']=='stress' and r['label'].startswith(carrier+'-')]
        (comparisons/f'Yx5-{carrier}.json').write_bytes(json_bytes(compare(store,runs,controls[carrier])))
    crash={r['label']:r['run'] for r in receipts if r['stage']=='crash'}
    (comparisons/'Yx3-crash.json').write_bytes(json_bytes(compare(store,list(crash.values()),crash['hb5'])))
    table=[]
    for row in receipts:
        run=row['run'];outcome=outcomes[run];request=requests[run];m=outcome['metrics']
        parent=controls[parents[row['family']]] if row['stage']=='main' else None
        paired=[];passed=False;risk=False;relative=None
        if parent:
            base=outcomes[parent]['metrics']; paired=[f['metrics']['pnl']-b['metrics']['pnl'] for f,b in zip(outcome['folds'],outcomes[parent]['folds'],strict=True)]
            relative=(m['pnl']-base['pnl'])/abs(base['pnl']) if base['pnl'] else None
            passed=(relative is not None and relative>=.01 and sum(x>0 for x in paired)>=4 and m['breach_penalty']<=base['breach_penalty'] and m['worst_fold_pnl']>=base['worst_fold_pnl'])
            risk=m['drawdown_sampled']>base['drawdown_sampled']*1.05
        stats=[];seconds={str(x):0 for x in (80,90,100)};types={'limit':{'orders':0,'requested_lots':0,'fill_matches':0,'filled_lots':0},'ioc':{'orders':0,'requested_lots':0,'fill_matches':0,'filled_lots':0}}
        rss=[]
        for f in outcome['folds']:
            folder=store.run_dir(run)/'folds'/str(f['fold'])
            rss.append(read(folder/'metadata.json')['process_max_rss_kib'])
            if row['observe']:
                sidecar=read(folder/'execution.json');stats.append(sidecar['strategy_stats'])
                for key in seconds: seconds[key]+=sidecar['inventory_time_ge_us'][key]/1e6
                for kind in types:
                    for key in types[kind]:types[kind][key]+=sidecar['by_order_type'][kind].get(key,0)
        perf=read(store.run_dir(run)/'performance.json')
        result={'family':row['family'],'label':row['label'],'stage':row['stage'],'run':run,'parent_run':parent,
           'fit':request['evaluation']['fit'],'config':row['config'],'params':request['candidate']['params'],
           'pnl':m['pnl'],'worst_fold_pnl':m['worst_fold_pnl'],'drawdown_sampled':m['drawdown_sampled'],
           'penalty':m['breach_penalty'],'penalty_seconds':m['breach_penalty']/10000,
           'fold_pnl':[f['metrics']['pnl'] for f in outcome['folds']], 'paired_deltas':paired,
           'paired_wins':sum(x>0 for x in paired) if parent else None,
           'delta_parent':sum(paired) if parent else None,'relative_delta_abs_parent':relative,
           'delta_hb8':m['pnl']-outcomes[controls['hb8']]['metrics']['pnl'] if row['stage']!='crash' else None,
           'delta_hb5':m['pnl']-outcomes[controls['hb5']]['metrics']['pnl'] if row['stage']!='crash' else None,
           'passes_economic_rule':passed,'drawdown_tradeoff':risk,
           'traded_volume':m['traded_volume'],'runtime_seconds':outcome['runtime_seconds'],'launch_wall_seconds':row['wall_seconds'],
           'peak_worker_rss_kib':max(rss),'strategy_bytes':(store.run_dir(run)/'source'/request['candidate']['strategy']).stat().st_size,
           'fit_seconds_sum':perf['seconds']['fit'],'replay_seconds_sum':perf['seconds']['replay'],
           'backend_seconds':perf['seconds']['backend'],'prepare_seconds':perf['seconds'].get('prepare'),
           'training_cache':perf['cache'].get('training'),'inventory_time_ge_seconds':seconds if row['observe'] else None,
           'order_types':types if row['observe'] else None,'final_fold_stats':stats if row['observe'] else None}
        table.append(result)
    # Compact derived surfaces reference the central records; they are not a second run archive.
    (campaign/'surface.json').write_bytes(json_bytes(table))
    for stage in ('main','controls','stress','crash'):
        values=[r for r in table if r['stage']==stage]
        keys=['family','label','run','fit','pnl','delta_parent','paired_wins','worst_fold_pnl','drawdown_sampled','penalty','traded_volume','runtime_seconds','passes_economic_rule','drawdown_tradeoff','params','fold_pnl','paired_deltas']
        with (campaign/f'{stage}-surface.csv').open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=keys);writer.writeheader()
            for row in sorted(values,key=lambda x:(x['family'],x['label'])):
                writer.writerow({k:json.dumps(row[k]) if isinstance(row[k],(list,dict)) else row[k] for k in keys})
    now=datetime.now(timezone.utc).isoformat()
    ranking=[]
    attribution=Attribution.model_validate(state['attribution'])
    for family,parent in parents.items():
        members=[r for r in table if r['stage']=='main' and r['family']==family]
        best=max(members,key=lambda r:r['pnl']); qualifying=[r for r in members if r['passes_economic_rule']]
        verdict='supported in this development grid' if qualifying else 'refuted within tested grid under the preregistered economic criterion'
        if not qualifying and any(r['delta_parent']>0 for r in members):
            verdict='inconclusive mechanism: some PnL gains, no configuration passes the full preregistered criterion'
        ranking.append({'family':family,'tested':len(members),'qualifying':len(qualifying),'best_run':best['run'],
                        'best_pnl':best['pnl'],'best_delta':best['delta_parent'],'verdict':verdict})
        ident=ids[family];report=ROOT/'experiments'/ident/'README.md'
        text=f'''\n### Actual remote grid — {now}\n\n{len(members)} / {len(members)} new configurations completed on Barbora2 cn3. Parent: {parent}, run `{controls[parent]}`. Every run is fixed with original pre-R2 weights, except the independently labelled HB25 control outside this grid. Compare accepts all reported parent/HB8/HB5 pairs; source/environment/data/settings/account/plan identities match.\n\nFamily verdict: **{verdict}**. {len(qualifying)} configurations satisfy the numeric rule; all are public development-selection evidence. Workflow: archive this completed grid; no active promotion or submission. Strict-capacity and ladder results establish only an isolated probe, and still require controlled transfer.\n\n| Config | PnL | Delta parent | Positive pairs | Worst fold | Penalty | Max sampled fold drawdown | Rule pass |\n| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |\n'''
        for r in sorted(members,key=lambda x:x['label']):
            text+=f'| [{r["label"]}](../runs/{r["run"]}/outcome.json) | {r["pnl"]:.2f} | {r["delta_parent"]:+.2f} | {r["paired_wins"]}/5 | {r["worst_fold_pnl"]:.2f} | {r["penalty"]:.2f} | {r["drawdown_sampled"]:.2f} | {r["passes_economic_rule"]} |\n'
        text+=f'''\nFull params/fold deltas/runtime/RSS/order-type counts/inventory durations and final expert stats: [surface](../../research/yx_20261107/surface.json). Guarded comparisons: [parent](../../research/yx_20261107/comparisons/{family}-parent.json), [HB8](../../research/yx_20261107/comparisons/{family}-hb8.json), [HB5](../../research/yx_20261107/comparisons/{family}-hb5.json). For negative parent PnL, the reported relative gain uses abs(parent); an improved losing probe is not a profitable production strategy. Equality is not a positive paired win. Best-point PnL {best['pnl']:.2f} does not establish a robust parameter plateau; the entire surface is retained.\n\nNo causal regime classifier, queue-at-fill, matured markout, callback latency distribution or new coefficient fit was measured here. Such unavailable diagnostics limit the economic explanation. All account/online state resets count; sampled drawdown is the maximum of individual fold curves (peak starts at zero), not a concatenated equity curve. Penalty duration is amount / 10000 per second. LIMIT/IOC counts refer to submission type, not passive/aggressive liquidity roles.\n\nAttribution for all attempts: LufyCZ / gpt-6-astra / xhigh. Exact source/data/environment and actual fit intervals are in every request/source/fold record. No errors/timeouts occurred in the 65-candidate queue; preflight errors remain in audit.json.\n'''
        with report.open('a') as f:f.write(text)
        report.write_text(report.read_text().replace(' — nepotvrdené\n',' — development grid completed\n',1))
        for phase in ('measure','evaluate'):state['nodes'][family+'.'+phase]={'state':'done','evidence':f'experiments/{ident}/README.md'}
        for row in members:
            note=f"Yx registered grid checkpoint: parent {row['parent_run']}; PnL delta {row['delta_parent']:.2f}, positive pairs {row['paired_wins']}/5, criterion pass={row['passes_economic_rule']}, >5% drawdown tradeoff={row['drawdown_tradeoff']}. Archive public development evidence; no promotion. Family verdict: {verdict}."
            store.add_note(row['run'],text=note,conclusion='supported' if row['passes_economic_rule'] else 'inconclusive',attribution=attribution)
    (campaign/'ranking.json').write_bytes(json_bytes(ranking))
    state['budget']['completed_main']=45
    state['budget']['completed_controls']=9
    state['budget']['completed_forecast_stress']=8
    state['budget']['completed_early_crash']=3
    state['checkpoint_utc']=now
    for family in ('Yx2','Yx3','Yx5'):
        for phase in ('measure','evaluate'):
            state['nodes'][family+'.'+phase]={'state':'done','evidence':'research/yx_20261107/surface.json'}
    state['nodes']['Yx59.prepare']={'state':'running','evidence':'research/yx_20261107/ranking.json'}
    (campaign/'runtime.json').write_bytes(json_bytes(state))
    print(json.dumps(ranking,indent=2))

if __name__=='__main__':main()
