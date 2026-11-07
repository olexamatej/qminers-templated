"""Check every exported fold, apply the registered rule, and retain all outcomes."""
import csv
import hashlib
import json
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
manifest = json.loads((HERE/'manifest.json').read_text())
jobs = json.loads((HERE/'remote-jobs.json').read_text())
assert len(manifest) == 175 and set(jobs) == {e['name'] for e in manifest}
base_id = jobs['baseline-vol']['run']
base = json.loads((ROOT/'experiments/runs'/base_id/'outcome.json').read_text())
expected_folds = [(f['fold'],f['validation']) for f in base['folds']]
rows=[]
for entry in manifest:
    name=entry['name']
    job=jobs[name]
    assert job['status'] in ('completed','failed'),name
    source=(ROOT/entry['strategy']).read_bytes()
    assert hashlib.sha256(source).hexdigest()==entry['sha256'],name
    run=job['run']
    folder=ROOT/'experiments/runs'/run
    assert (folder/'source/strategy.py').read_bytes()==source,name
    result=json.loads((folder/'remote-response.json').read_text())
    out=json.loads((folder/'outcome.json').read_text())
    assert out==result['outcome'],name
    row=dict(name=name,run=run,job=job['job'],params=entry['params'],sha256=entry['sha256'],status=out['status'])
    if out['status']=='completed':
        assert out['backend']=='simulator._engine_native',name
        assert out['completed_folds']==out['planned_folds']==len(out['folds'])==5,name
        assert [(f['fold'],f['validation']) for f in out['folds']]==expected_folds,name
        assert out['execution_config']==base['execution_config'],name
        folds=[f['metrics'] for f in out['folds']]
        pnl=[f['pnl'] for f in folds]
        delta=[f['pnl']-b['metrics']['pnl'] for f,b in zip(folds,base['folds'],strict=True)]
        assert abs(sum(pnl)-out['metrics']['pnl'])<1e-6,name
        maximum_dd=max(f['drawdown_sampled'] for f in folds)
        penalty=sum(f['breach_penalty'] for f in folds)
        assert abs(penalty-out['metrics']['breach_penalty'])<1e-6,name
        passed=(sum(pnl)>=max(1.05*base['metrics']['pnl'],base['metrics']['pnl']+1000)
            and sum(d>0 for d in delta)>=3 and sum(p>0 for p in pnl)>=4
            and penalty<=base['metrics']['breach_penalty']+500
            and maximum_dd<=1.10*base['metrics']['drawdown_sampled'])
        row.update(pnl=sum(pnl),delta=sum(delta),fold_pnl=pnl,fold_delta=delta,paired_wins=sum(d>0 for d in delta),
            positive_folds=sum(p>0 for p in pnl),penalty=penalty,max_drawdown=maximum_dd,
            fills=sum(f['fills'] for f in folds),volume=sum(f['traded_volume'] for f in folds),
            final_inventory=[f['inventory'] for f in folds],runtime_seconds=out['runtime_seconds'],passed=passed)
    else:
        row.update(error=out.get('error'),passed=False)
    rows.append(row)

completed=[r for r in rows if r['status']=='completed']
channels=[r for r in completed if r['params'].get('CB_ACTION',0)>0]
passed=[r for r in channels if r['passed']]
ranked=sorted(channels,key=lambda r:r['pnl'],reverse=True)
selected=None
if passed:
    max_pnl=max(r['pnl'] for r in passed)
    eligible=[r for r in passed if r['pnl']>=.98*max_pnl]
    selected=min(eligible,key=lambda r:(r['params'].get('CB_TARGET',75),-r['params'].get('CB_WINDOW_US',3_000_000),-r['pnl']))

groups={}
for family,predicate in [
    ('short',lambda r:r['name'].startswith('s-')),
    ('symmetric',lambda r:r['name'].startswith('both-')),
    ('long',lambda r:r['name'].startswith('long-')),
    ('contrarian',lambda r:r['name'].startswith('fade-')),
    ('protection',lambda r:r['name'].startswith('protect-'))]:
    group=[r for r in ranked if predicate(r)]
    groups[family]=dict(count=len(group),best=group[0] if group else None,
        median_pnl=median(r['pnl'] for r in group) if group else None,
        beats_baseline=sum(r['pnl']>base['metrics']['pnl'] for r in group),passes=sum(r['passed'] for r in group))
summary=dict(experiment=HERE.name,baseline_run=base_id,baseline=base['metrics'],
    completed=len(completed),failed=len(rows)-len(completed),scored_folds=5*len(completed),
    successful_channels=len(passed),selected=selected,best_by_pnl=ranked[0] if ranked else None,groups=groups,
    rows=rows,evidence_limitations=[
        'Client receipts, original uploaded sources and raw HTTP outcomes retained; remote original requests/source hashes/fit receipts/curves are not exported.',
        'Canonical compare cannot establish full evaluator identity: missing exported plan_sha256; comparison uses actual exported fold intervals/backend/engine settings and same contemporaneous service.',
        'All results are development measurements on one already-exposed public path; no private or holdout claim.'])
(HERE/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
with (HERE/'results.csv').open('w',newline='') as stream:
    fields=['name','status','run','pnl','delta','paired_wins','positive_folds','penalty','max_drawdown','fills','volume','runtime_seconds','passed']
    writer=csv.DictWriter(stream,fieldnames=fields,extrasaction='ignore',lineterminator='\n')
    writer.writeheader()
    writer.writerows(sorted(rows,key=lambda r:r.get('pnl',float('-inf')),reverse=True))
lines=['# All remote outcomes','',
    'Same exported scored intervals, native backend and engine settings. Original remote evaluator identities were not exported; see summary.json limitations.','',
    '| Configuration | PnL | Delta to baseline | Fold wins | Positive folds | Penalty | Max sampled drawdown | Passes |',
    '| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |']
for r in sorted(completed,key=lambda r:r['pnl'],reverse=True):
    lines.append(f"| [{r['name']}](../runs/{r['run']}/outcome.json) | {r['pnl']:.2f} | {r['delta']:+.2f} | {r['paired_wins']}/5 | {r['positive_folds']}/5 | {r['penalty']:.2f} | {r['max_drawdown']:.2f} | {r['passed']} |")
(HERE/'RESULTS.md').write_text('\n'.join(lines)+'\n')
print(json.dumps({k:summary[k] for k in ('completed','failed','scored_folds','successful_channels','selected','best_by_pnl','groups')},indent=2))
