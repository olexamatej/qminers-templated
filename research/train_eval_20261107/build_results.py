"""Build one canonical train/eval record per report from retained actual evidence."""
from pathlib import Path
import json
import os
import re
from collections import Counter

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
DATASET = '362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940'
HEADINGS = ['Hypotéza','Mechanismus','Podmínky a metriky','Výsledky a závěr','Historie a důkazy']


def read(path, default=None):
    return json.loads(path.read_text()) if path.exists() else default


def relative(path):
    return str(path.relative_to(ROOT))


def link(path, base, label):
    return f'[{label}]({os.path.relpath(path,base)})'


def metric(value):
    if value is None:return 'N/A'
    return f'{value:.6g}' if isinstance(value,float) else str(value)


def split_record(outcome=None, evidence=None, run=None, reason=None):
    outcome=outcome or {}
    return {'status':outcome.get('status','not-run'), 'metrics':outcome.get('metrics'),
            'runtime_seconds':outcome.get('runtime_seconds'),'backend':outcome.get('backend'),
            'run':run,'evidence':evidence,'reason':reason or outcome.get('error'),
            'analysis':{k:outcome[k] for k in ['baseline','r29','r30','r30m','stresses','rows','conclusion','flat_ending_relaxation','certificate','global_nonflat_certificate'] if k in outcome}}


def trade(outcome,run):
    return split_record(outcome, f'experiments/runs/{run}/outcome.json' if run else None,run,reason=None if outcome else 'Canonical split has no completed outcome; see retained run/driver receipts.')


def canonical_score(candidate, method):
    actual=method.get('aliases_to_other_implementations') or [method['id']]
    preferred={f'experiments/{identifier}/strategy.py' for identifier in actual}
    paths=[]
    for alias in candidate['aliases']:
        if alias['experiment'] != method['id']:continue
        paths.append(alias.get('original_path',''))
        paths.extend(x.get('path','') for x in alias.get('source_aliases',[]))
    return (not bool(preferred.intersection(paths)), bool(candidate.get('params')),
            not any(Path(p).name in ['template.py','fallback.py','control.py'] for p in paths),
            candidate.get('candidate',candidate.get('reuse',{}).get('candidate',candidate['identity'])))


def main():
    reports=sorted((ROOT/'experiments').glob('*/README.md'))
    inventory=read(HERE/'imports/runnable-inventory.json',{'methods':[]})
    methods={m['id']:m for m in inventory['methods']}
    plan=read(HERE/'imported-plan-v2.json',{'candidates':[]})
    candidates=plan['candidates']
    canonical={}
    for identifier,method in methods.items():
        choices=[c for c in candidates if any(a['experiment']==identifier for a in c['aliases'])]
        if choices:canonical[identifier]=min(choices,key=lambda c:canonical_score(c,method))
    # A canonical-only plan, when published by the worker, is the execution authority.
    for cp in sorted(HERE.glob('imported-plan-canonical*.json'),key=lambda p:('-v2' in p.name,p.name)):
        obj=read(cp,{})
        candidates += [c for c in obj.get('candidates',[]) if c.get('identity') not in {x.get('identity') for x in candidates}]
        for key in ['selected','selections','canonical','canonical_mapping']:
            rows=obj.get(key,[])
            if isinstance(rows,dict):rows=[{'id':k,'candidate':v} for k,v in rows.items()]
            for row in rows:
                if not isinstance(row,dict):continue
                identifier=row.get('experiment',row.get('id'))
                name=row.get('candidate')
                match=next((c for c in candidates if c.get('candidate',c.get('reuse',{}).get('candidate'))==name or c['identity']==name),None)
                if identifier and match:canonical[identifier]=match
    progress={}
    for f in sorted((HERE/'imported-progress').rglob('*.json')):
        obj=read(f,{})
        if 'candidate' not in obj:continue
        entry=progress.setdefault(obj['candidate'],{})
        if 'train_outcome' in obj:entry.update(obj)
        elif 'outcome' in obj:
            split='train' if f.stem.endswith('-train') else 'eval' if f.stem.endswith(('-validation','-eval')) else None
            if split:
                entry[split+'_outcome']=obj['outcome'];entry[split+'_run']=obj.get('run')
    for f in sorted(HERE.glob('imported-results*.json'),key=lambda p:('-v2' in p.name,p.name)):
        for obj in read(f,{}).get('results',[]):progress.setdefault(obj['candidate'],{}).update(obj)
    oldtrain=read(ROOT/'research/experiment_alignment_20261107/results.json',{'results':[]})
    oldeval=read(HERE/'existing-cohort-eval.json',{'results':[]})
    evalby={x['candidate']:x for x in oldeval['results']}
    existing={}
    for tr in oldtrain['results']:
        ev=evalby.get(tr['candidate'])
        pair={'candidate':tr['candidate'],'params':tr['params'],'train':trade(tr['outcome'],tr['run']),
              'eval':trade(ev['outcome'],ev['run']) if ev else split_record()}
        for a in tr['aliases']:
            identifier=re.sub(r'-r\d+$','',a['hypothesis_revision'])
            existing.setdefault(identifier,[]).append((a,pair))
            if a.get('original_strategy','').startswith('experiments/r1-20261107-125907z-legacy-mm/'):
                existing.setdefault('r1-20261107-125907z-legacy-mm',[]).append((a,pair))
    market=read(HERE/'market-diagnostics-attempt1/index.json',{'results':[]})
    marketby={(x['experiment'].upper(),x['split']):x for x in market['results']}
    oracle=read(HERE/'oracles/index.json',{'outcomes':[]})
    oracleby={x['split']:x for x in oracle['outcomes']}
    t18=next((p for pairs in existing.values() for a,p in pairs if a['label']=='r1-20261107-121500z-t18-C001'),None)
    ml=read(HERE/'ml-results.json',{})
    records=[]
    for report in reports:
        identifier=report.parent.name;node=identifier.rsplit('-',1)[-1].upper()
        record={'id':identifier,'report':relative(report),'kind':'strategy','canonical_selection':'latest top-level implementation and default params; independent of measured PnL','train':split_record(),'eval':split_record(),'limitations':[]}
        if identifier in methods:
            method=methods[identifier];record['kind']=method['kind'];record['limitations']+=method.get('unresolved',[])
            chosen=canonical.get(identifier)
            if chosen:
                name=chosen.get('candidate',chosen.get('reuse',{}).get('candidate'))
                done=progress.get(name,{})
                if not done and chosen.get('reuse'):
                    done={split+'_outcome':read(ROOT/f"experiments/runs/{chosen['reuse'][split+'_run']}/outcome.json",{}) for split in ['train','eval']}
                    done.update({split+'_run':chosen['reuse'][split+'_run'] for split in ['train','eval']})
                record.update(candidate=name,params=chosen['params'],effective_params=done.get('effective_params',chosen.get('effective_params')),selected_class=chosen.get('selected_class'),canonical_source=chosen.get('strategy'),source_sha256=chosen['strategy_sha256'],training_provenance=chosen.get('training_provenance'))
                for split in ['train','eval']:
                    record[split]=trade(done.get(split+'_outcome',{}),done.get(split+'_run'))
                    if done.get(split+'_status'):record[split]['status']=done[split+'_status']
                if done.get('status')=='cancelled-runtime-budget':
                    record['cancellation']=done.get('cancellation')
                    record['limitations'].append('Actual TRAIN worker cancelled after ~427 s for task runtime budget; not a 900 s engine timeout. Original failed(-15) outcome and cancellation receipt retained; EVAL not run after TRAIN cancellation. No completed metrics invented.')
                    record['eval']['reason']='EVAL not run because canonical TRAIN was cancelled for task runtime budget.'
                if method.get('training_requirement'):record['limitations'].append(method['training_requirement'])
            if method['kind'].startswith('planned-'):
                record['kind']='archived-no-implementation'
                for split in ['train','eval']:record[split]=split_record(reason='; '.join(method['unresolved']))
        if identifier in existing and identifier not in methods:
            pairs=existing[identifier]
            def preferred(item):
                a,p=item;label=a['label']
                rank=0 if label.endswith('-C001') else 1
                if identifier.endswith('inventory-mm-audit'):rank=0 if label.endswith('-C001') else 1
                if identifier.endswith('mm-capacity'):rank=0 if label.endswith('-C004') else 1
                if identifier.endswith('legacy-mm'):rank=0 if a.get('original_strategy','').endswith('/current.py') else 1
                return rank,label
            _,selected=min(pairs,key=preferred);record.update(selected)
        if (node,'train') in marketby:
            record['kind']='market-or-technical-diagnostic'
            for split in ['train','eval']:
                receipt=marketby.get((node,split))
                if receipt:record[split]=split_record(read(ROOT/receipt['path']),receipt['path'])
            if node=='S15':record['limitations'].append('TRAIN is in-sample for newly frozen OLS; EVAL uses unchanged TRAIN-fit coefficients. Historical expanding-fold receipt remains separate.')
            if node=='D05':record['limitations'].append('Exact event-time integral explicitly excludes initial interval before first measured event; grid metrics use reconstructed prefix.')
        if node in ['R29','R30','R30M'] and t18:
            record['kind']='trading-postprocess'
            for split in ['train','eval']:
                idx=read(HERE/f'existing-cohort-{split}-diagnostics/index.json',{'results':[]})
                match=next((x for x in idx['results'] if x['candidate']==t18['candidate']),None)
                if match:
                    data=read(ROOT/match['path']);record[split]=split_record(data,match['path']);record[split]['metrics']=data.get(node.lower())
            record['limitations'].append('Canonical T18 diagnostic; all 25 source-policy diagnostics retained in their indices. Fee stress and fill markout are not new strategy PnL.')
        if node in ['R25','R32']:
            trainbase=ROOT/'research/experiment_alignment_20261107/risk-checks/20261107T133411022787Z-a47cb2b24790'
            trainpath=trainbase/('r25.json' if node=='R25' else 'r32-v2.json')
            evalpaths=sorted((HERE/'risk-eval').glob('*/'+node.lower()+'.json'))
            record['kind']='latency-stress' if node=='R25' else 'retrospective-ablation'
            if trainpath.exists():record['train']=split_record(read(trainpath),relative(trainpath))
            if evalpaths:record['eval']=split_record(read(evalpaths[-1]),relative(evalpaths[-1]))
            record['limitations'].append('Intentional treatment differences; not pooled with common 5 ms strategy cohort. R32 is retrospective, not factorial attribution.')
        if any(word in identifier for word in ['pnl-bound','executable-hindsight','certified-pnl']):
            record['kind']='oracle-reference'
            for split in ['train','eval']:
                if split in oracleby:
                    out=oracleby[split];record[split]=split_record(out,relative(HERE/f'oracles/{split}/outcome.json'))
                    if not (HERE/f'oracles/{split}/outcome.json').exists():record[split]['evidence']=relative(HERE/'oracles/index.json')
            record['limitations'].append('Future information only within named slice; feasible hindsight lower bound and relaxed flat-ending upper bound. Global nonflat maximum proof is NOT established.')
        if 'mlofi-increment' in identifier or 'ridge-mid-signal' in identifier:
            kind='mlofi' if 'mlofi' in identifier else 'ridge-mid'
            rows=[x for x in ml.get('results',[]) if x['kind']==kind]
            record['kind']='prediction-model'
            for split in ['train','eval']:
                if rows:record[split]=split_record({'status':ml['status'],'metrics':{str(x['horizon_us']):x[split] for x in rows},'backend':ml['backend']},relative(HERE/'ml-results.json'))
            record['limitations'].append('Fresh TRAIN-only fit, frozen EVAL; TRAIN scores are in-sample. Prediction MSE/R²/correlation against QI and zero baselines; no trading PnL. Original historical fits retained separately.')
        if 'integration-artifacts' in identifier:
            record['kind']='aggregate-source-artifacts'
            for split in ['train','eval']:record[split]=split_record({'status':'completed'},relative(HERE/'imports/import-verification.json'))
            record['limitations'].append('Source integration receipt; economic results belong to the named GLFT/QAS/linear/MLOFI reports, not an independent strategy.')
        if 'overview-splits' in identifier:
            record['kind']='market-overview'
            for split in ['train','eval']:
                receipt=marketby.get(('D05',split))
                if receipt:record[split]=split_record(read(ROOT/receipt['path']),receipt['path'])
            record['limitations'].append('Canonical market overview reuses same split diagnostic receipts; no additional strategy profit claim.')
        if identifier.endswith('132300z-alignment'):
            record['kind']='aggregate-audit'
            record['train']=split_record({'status':'completed'},relative(ROOT/'research/experiment_alignment_20261107/results.json'))
            record['eval']=split_record({'status':'completed'},relative(HERE/'existing-cohort-eval.json'))
        record['status']='completed' if all(record[s]['status']=='completed' for s in ['train','eval']) else 'archived-no-implementation' if record['kind']=='archived-no-implementation' else 'runtime-cancelled' if any(record[s]['status'] in ['cancelled','failed','timeout','cancelled-runtime-budget','not-run-after-train-cancellation'] for s in ['train','eval']) else 'pending-or-failed'
        records.append(record)
    summary={'schema':'canonical-train-eval-report-v1','dataset':DATASET,'intervals_us':{'train':[8661,7200000000],'eval':[7200000000,9600000000]},'selection':'One canonical latest top-level implementation/default configuration per report; archived alternatives retained, sharedaliases reuse exact same runs. No selection by PnL.','common_trading_conditions':{'backend':'simulator._engine_native','account_mode':'flat-cold-start-market-history-eof-drain-v1','public_depth':20,'order_accept_delay_ms':5,'priority':'FIFO','max_position':100,'max_potential_position':1000,'position_breach_penalty_per_second':10000,'engine_fee_per_lot':0,'strategy_parameters':'Per-record frozen params/defaults; cap/size differences retained explicitly; R25 intentional latency treatments separately.'},'scope_reports':len(records),'counts':dict(Counter(r['status'] for r in records)),'reports':records,'limitations':['EVAL is validation 7200..9600 s, not reservedTEST. Earlier budget 12 superseded by explicit user all-method eval request.','Historical full-same-tape economic exposure is documented; this evaluation is not historically unseen.','Preserved embedded historical models are transfer replays unless fresh train-fit evidence explicitly exists.','Two unavailable blueprints are archived without invented metrics.']}
    (HERE/'results.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    table=['| Experiment | Typ | TRAIN | EVAL | PnL train / eval | DD train / eval | Penalty train / eval | Lots train / eval |','| --- | --- | --- | --- | --- | --- | --- | --- |']
    for r in records:
        def state(split):
            obj=r[split];p=ROOT/obj['evidence'] if obj.get('evidence') else None
            return link(p,HERE,obj['status']) if p else obj['status']
        def pair(key):return ' / '.join(metric((r[s].get('metrics') or {}).get(key)) for s in ['train','eval'])
        table.append('| '+ ' | '.join([link(ROOT/r['report'],HERE,r['id']),r['kind'],state('train'),state('eval'),pair('pnl'),pair('drawdown_sampled'),pair('breach_penalty'),pair('traded_volume')])+' |')
    readme='''# Všechny experimenty: společný TRAIN → EVAL

Jeden kanonický report na každé ID, žádný výběr vítěze podle PnL. Staré zdrojové varianty a předchozí výsledky zůstávají archivované; sdílené implementace používají stejné skutečné běhy. Tabulka uvádí pouze existující receipts, chybějící měření označuje výslovně.

Dataset `'''+DATASET+'''`, train `[0.008661,7200)` s; eval/validation `[7200,9600)` s. Test od 9600 s nebyl tímto novým hodnocením otevřen. U tradingu stejný native engine, účet, 5 ms / FIFO / depth 20; cap a size zůstávají explicitními parametry. N/A znamená, že analytika nemá tradingové PnL. Historická expozice celé stejné pásky vylučuje unseen garanci.

Historická vybraná validation kampaň zůstává samostatným pokusem; tento přehled je nová kohorta EVAL všech metod.

[Strojové výsledky a všech 16 tradingových metrik](results.json) · [diagnostické definice a omezení](DIAGNOSTICS.cs.md) · [zdrojový inventář](imports/runnable-inventory.json).

'''+f"Stav: **{summary['counts'].get('completed',0)}/{len(records)}** reportů má dokončenou dvojici; **{summary['counts'].get('archived-no-implementation',0)}** bez dostupné implementace; **{summary['counts'].get('runtime-cancelled',0)}** zrušeno nebo selhalo za běhu; **{summary['counts'].get('pending-or-failed',0)}** čeká.\n\n"+'\n'.join(table)+'\n\nS15 TRAIN metriky jsou in-sample pro zmrazený train fit; EVAL používá stejné koeficienty. D05 vykazuje úvodní chybějící část přesného časového integrálu. Oracle reference není kauzální strategie ani důkaz globálního maxima s otevřenou koncovou pozicí. Hypotetické fees nemění skutečný engine. Žádné nové povýšení nebo statistická významnost se netvrdí.\n'
    (HERE/'README.md').write_text(readme)
    for r in records:
        report=ROOT/r['report'];text=report.read_text()
        lines=['<!-- train-eval-canonical:begin -->','Aktuální kanonické TRAIN → EVAL vyhodnocení; historické alternativy jsou archivované.','',f"Typ: `{r['kind']}`; kandidát: `{r.get('candidate','N/A')}`; parametry `{json.dumps(r.get('params',{}),ensure_ascii=False)}`.",'','| Část | Stav / konkrétní důkaz | PnL | DD sampled | Penalty | Fills ID / matche / lots | Koncová I | Runtime s |','| --- | --- | ---: | ---: | ---: | --- | ---: | ---: |']
        for split in ['train','eval']:
            obj=r[split];m=obj.get('metrics') or {};receipt=obj.get('evidence');state=link(ROOT/receipt,report.parent,obj['status']) if receipt else obj['status']
            lines.append('| '+' | '.join([split.upper(),state,metric(m.get('pnl')),metric(m.get('drawdown_sampled')),metric(m.get('breach_penalty')),' / '.join(metric(m.get(k)) for k in ['fills','own_fill_events','traded_volume']),metric(m.get('inventory')),metric(obj.get('runtime_seconds'))])+' |')
            if obj.get('reason'):lines+=['',split.upper()+': '+str(obj['reason'])]
        if r['kind']=='oracle-reference':
            lines+=['','| Rozsah | Feasible hindsight lower | Relaxed flat-ending upper |','| --- | ---: | ---: |']
            for split in ['train','eval']:
                cert=r[split].get('analysis',{}).get('certificate',{})
                lines.append('| '+' | '.join([split.upper(),metric(cert.get('lower')),metric(cert.get('upper'))])+' |')
        if r['kind']=='latency-stress':
            lines+=['','| Část | Latence ms | PnL | Penalty |','| --- | ---: | ---: | ---: |']
            for split in ['train','eval']:
                analysis=r[split].get('analysis',{})
                for row in [analysis.get('baseline',{})]+analysis.get('stresses',[]):
                    if row:lines.append('| '+' | '.join([split.upper(),metric(row.get('latency_ms')),metric(row.get('metrics',{}).get('pnl')),metric(row.get('metrics',{}).get('breach_penalty'))])+' |')
        tm=r['train'].get('metrics') or {};em=r['eval'].get('metrics') or {}
        if 'pnl' in tm and 'pnl' in em:
            lines+=['',f"Naměřený PnL TRAIN **{metric(tm['pnl'])}**, EVAL **{metric(em['pnl'])}**. Jde o různě dlouhá pevná okna; absolutní PnL mezi okny neurčuje zlepšení strategie. Žádné doladění na EVAL."]
        elif r['kind']=='prediction-model':
            lines+=['','| Horizont µs | MSE TRAIN / EVAL | R² TRAIN / EVAL | QI MSE EVAL |','| ---: | --- | --- | ---: |']
            for h in tm:
                if h in em:lines.append('| '+' | '.join([h,metric(tm[h]['ridge']['mse'])+' / '+metric(em[h]['ridge']['mse']),metric(tm[h]['ridge']['r2'])+' / '+metric(em[h]['ridge']['r2']),metric(em[h]['qi']['mse'])])+' |')
        elif r['status']=='completed':
            lines+=['','Obě pevná okna byla skutečně vyhodnocena; analytické metriky jsou v odkazovaných receipts. N/A v tradingových sloupcích neznamená nulové PnL.']
        lines+=['','- '+ '\n- '.join(r['limitations'])] if r['limitations'] else []
        lines+=['',link(HERE/'results.json',report.parent,'Úplné metriky a evidence všech 78 ID')+' · '+link(HERE/'README.md',report.parent,'Společný přehled')+'. EVAL je `[7200,9600)` s; žádný reserved TEST. Historický full-tape přístup je doložen, nejde o unseen garanci.','<!-- train-eval-canonical:end -->','']
        body='\n'.join(lines)
        text=re.sub(r'(?<=## Výsledky a závěr\n).*?(?=\n## Historie a důkazy)', '\n'+body,text,flags=re.S)
        report.write_text(text)
    primary=ROOT/'experiments/README.md';text=primary.read_text();marker='<!-- canonical-train-eval:pointer -->';pointer=marker+'\nAktuální jednotné TRAIN → EVAL výsledky všech 78 ID: [společný přehled](../research/train_eval_20261107/README.md) a [strojová evidence](../research/train_eval_20261107/results.json). Historické katalogové tabulky níže zahrnují také starší pokusy.\n<!-- canonical-train-eval:pointer:end -->'
    if marker in text:text=re.sub(marker+r'.*?<!-- canonical-train-eval:pointer:end -->',pointer,text,flags=re.S)
    else:text=text.replace('\n','\n\n'+pointer+'\n',1)
    primary.write_text(text)
    print(json.dumps({'counts':summary['counts'],'remaining':[r['id'] for r in records if r['status'] in ['pending-or-failed','runtime-cancelled']]},ensure_ascii=False))


if __name__=='__main__':main()
