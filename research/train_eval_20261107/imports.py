"""Recover source from cached Git objects without changing the active checkout."""
import ast
import hashlib
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT / 'research/train_eval_20261107/imports'
INVENTORY = ROOT / 'research/experiment_alignment_20261107/branch-inventory.json'


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def dump(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def main():
    inventory = json.loads(INVENTORY.read_text())
    records = inventory['additional_experiments']
    heads = inventory['ref_heads']
    timestamps = {ref: int(git('show', '-s', '--format=%ct', sha)) for ref, sha in heads.items()}
    methods = []
    for record in records:
        identifier = record['id']
        refs = sorted(record['owning_refs'], key=lambda ref: (timestamps[ref], heads[ref], ref), reverse=True)
        chosen_ref = refs[0]
        chosen_commit = heads[chosen_ref]
        base = DEST / identifier
        manifest = {'id': identifier, 'chosen_ref': chosen_ref, 'chosen_commit': chosen_commit,
                    'selection': 'newest cached owning-ref commit timestamp, then SHA/ref lexical order',
                    'report_versions': [], 'files': [], 'strategy_variants': [], 'scripts': [],
                    'configs': [], 'hypotheses': [], 'status': 'imported-not-run'}
        versions = {}
        for ref in refs:
            commit = heads[ref]
            tree = git('ls-tree', '-r', '-l', commit, '--', f'experiments/{identifier}').decode().splitlines()
            for line in tree:
                metadata, name = line.split('\t', 1)
                mode, kind, blob, size = metadata.split()
                if kind != 'blob':
                    continue
                suffix = Path(name).suffix
                source = suffix in ['.py', '.pyx', '.pxd', '.pxi', '.toml', '.lock']
                config = suffix == '.json' and not any(part in name.lower() for part in ['result', 'outcome', 'metadata', 'verification', 'summary', 'handoff', 'diagnostic', 'metrics', 'provenance', 'manifest'])
                report = name == f'experiments/{identifier}/README.md'
                if not (source or config or report):
                    continue
                key = (name, blob)
                if key in versions:
                    versions[key]['refs'].append(ref)
                    continue
                content = git('cat-file', 'blob', blob)
                relative = Path('versions') / commit / name
                target = base / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                if target.exists() and target.read_bytes() != content:
                    raise ValueError('Immutable import collision: ' + str(target))
                target.write_bytes(content)
                entry = {'original_path': name, 'git_blob': blob, 'sha256': hashlib.sha256(content).hexdigest(),
                         'path': str(target.relative_to(ROOT)), 'commit': commit, 'refs': [ref], 'bytes': len(content)}
                versions[key] = entry
                manifest['files'].append(entry)
                if report:
                    manifest['report_versions'].append(entry)
                elif suffix == '.py':
                    try:
                        tree = ast.parse(content)
                    except SyntaxError:
                        entry['syntax'] = 'invalid'
                        continue
                    classes = [node for node in tree.body if isinstance(node, ast.ClassDef)]
                    imports = [ast.unparse(node) for node in tree.body if isinstance(node, (ast.Import, ast.ImportFrom))]
                    entry['imports'] = imports
                    strategy_classes = [node.name for node in classes if any('Strategy' in ast.unparse(base) for base in node.bases)]
                    entry['strategy_classes'] = strategy_classes
                    if strategy_classes and not any(part in name.split('/') for part in ['simulator', 'tests']) and not Path(name).name.startswith('test_'):
                        entry['method_kind'] = 'causal-strategy'
                        if any(word in name.lower() for word in ['hindsight','oracle']):entry['method_kind'] = 'oracle-reference'
                        entry['params'] = {}
                        entry['parameter_source'] = 'constructor defaults/source constants; configuration variants separately preserved'
                        manifest['strategy_variants'].append(entry)
                    else:
                        manifest['scripts'].append(entry)
                elif config:
                    try:
                        obj = json.loads(content)
                    except (ValueError, UnicodeDecodeError):
                        continue
                    if isinstance(obj, dict) and any(k in obj for k in ['candidate', 'strategy', 'params', 'parameters', 'artifacts']):
                        entry['config'] = obj
                        manifest['configs'].append(entry)
                    if isinstance(obj, dict) and ('claim' in obj or 'hypothesis' in obj):
                        entry['hypothesis'] = obj
                        manifest['hypotheses'].append(entry)
        manifest['kind'] = 'strategy' if manifest['strategy_variants'] else ('script-or-technical' if manifest['scripts'] else 'planned-or-external-code')
        manifest['unresolved'] = [] if manifest['strategy_variants'] else ['No standalone strategy identified in experiment-local source; resolve report-linked helpers or technical/analytical entrypoint.']
        dump(base / 'manifest.json', manifest)
        methods.append(manifest)
        dump(DEST / 'runnable-inventory.json', {'schema': 'imported-methods-v1', 'status': 'incremental', 'methods': methods})
        print(identifier, len(manifest['strategy_variants']), len(manifest['scripts']), len(manifest['configs']), flush=True)
    dump(DEST / 'runnable-inventory.json', {'schema': 'imported-methods-v1', 'status': 'source-import-complete-needs-entrypoint-review', 'methods': methods})


def enrich():
    import ast,hashlib,json,re,subprocess,shutil
    from pathlib import Path
    ROOT=Path(__file__).resolve().parents[2];DEST=ROOT/'research/train_eval_20261107/imports';p=DEST/'runnable-inventory.json';x=json.loads(p.read_text());methods=x['methods'];byid={m['id']:m for m in methods}

    def git(*args):return subprocess.check_output(['git',*args])
    def write_json(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
    commits={m['chosen_commit'] for m in methods}; shared={}
    for commit in commits:
     base=DEST/'snapshots'/commit
     entries=[]
     listing=git('ls-tree','-r','-l',commit).decode().splitlines()
     for line in listing:
      meta,name=line.split('\t',1);mode,kind,blob,size=meta.split()
      if kind!='blob':continue
      parts=Path(name).parts;suffix=Path(name).suffix
      include=(name.startswith('finalization_tools/') and suffix=='.py') or name in ['hindsight_pnl.py','pnl_upper_bound.py','offline_basket.py'] or (name.startswith('strategies/') and suffix=='.py')
      include=include or (name.startswith('tests/') and any(t in name for t in ['hindsight','pnl_upper','basket','glft','finalization','learning']))
      if len(parts)>2 and parts[0]=='experiments' and parts[1] in byid:
       include= suffix in ['.py','.pyx','.pxd','.pxi'] or (suffix=='.json' and any(t in Path(name).name for t in ['parameters','fit','model','weights','selection','source','config']))
      # Registered metadata only, no run outcomes.
      if name.startswith('experiments/configs/') and suffix=='.json':
       content=git('cat-file','blob',blob)
       try:cfg=json.loads(content)
       except:continue
       include=any(cfg.get('hypothesis_revision','').startswith(m['id']+'-r') for m in methods)
      elif name.startswith('experiments/hypotheses/') and suffix=='.json':include=any('/'+m['id']+'/' in name for m in methods)
      if not include:continue
      target=base/name;target.parent.mkdir(parents=True,exist_ok=True);content=git('cat-file','blob',blob);target.write_bytes(content)
      entry={'original_path':name,'path':str(target.relative_to(ROOT)),'git_blob':blob,'sha256':hashlib.sha256(content).hexdigest(),'bytes':len(content),'commit':commit}
      if suffix=='.json':
       try:entry['json']=json.loads(content)
       except:pass
      entries.append(entry)
     shared[commit]=entries;write_json(base/'source-manifest.json',{'commit':commit,'files':entries,'engine':'Current repository native engine must be used; historical simulator files deliberately not restored to executable root.'})
    for m in methods:
     entries=shared[m['chosen_commit']];m['execution_root']=str((DEST/'snapshots'/m['chosen_commit']).relative_to(ROOT));m['dependency_manifest']=m['execution_root']+'/source-manifest.json'
     m['registered_configs']=[e for e in entries if e['original_path'].startswith('experiments/configs/') and e.get('json',{}).get('hypothesis_revision','').startswith(m['id']+'-r')]
     m['registered_hypotheses']=[e for e in entries if '/hypotheses/'+m['id']+'/' in e['original_path']]
     allfiles={e['original_path']:e for e in entries};unique={}
     for v in m['strategy_variants']:
      basename=Path(v['original_path']).name;classes=v['strategy_classes']
      if basename in ['record.py','calibrate.py','research.py','observer.py'] or all(any(k in c.lower() for k in ['observer','recorder','calibration','collector']) for c in classes):kind='diagnostic-observer'
      elif 'hindsight' in basename or 'hindsight' in m['id']:kind='oracle-reference'
      else:kind='causal-strategy'
      v['method_kind']=kind;v['artifacts']=[];v['dependencies']=[]
      if v['original_path'] in allfiles and allfiles[v['original_path']]['sha256']==v['sha256']:v['executable_path']=allfiles[v['original_path']]['path']
      else:v['executable_path']=v['path']
      v['seed']=0
      if kind!='causal-strategy':continue
      key=v['sha256'];unique.setdefault(key,{**v,'source_aliases':[]})['source_aliases'].append({'experiment':m['id'],'path':v['original_path'],'commit':v['commit']})
     m['unique_runnable_variants']=list(unique.values())
     for cfg in m['registered_configs']:
      obj=cfg['json'];strategy=obj.get('strategy');expected=obj.get('source_sha256',{}).get(strategy)
      matches=[f for z in methods for f in z['files'] if f['sha256']==expected] if expected else []
      if strategy in allfiles and (not expected or allfiles[strategy]['sha256']==expected):resolved=allfiles[strategy]['path']
      elif matches:resolved=matches[0]['path']
      else:resolved=None
      cfg['resolved_strategy_path']=resolved;cfg['params']=obj.get('params',{});cfg['seed']=obj.get('seed',0);cfg['artifacts']=obj.get('artifacts',[])
     # Exact test entrypoints available, not yet executed.
     m['technical_entrypoints']=[{'path':e['path'],'command':['.venv/bin/python','-m','unittest','discover','-s',str(Path(e['path']).parent),'-p',Path(e['path']).name,'-v'],'status':'not-run'} for e in entries if e['original_path'].startswith('experiments/'+m['id']+'/') and Path(e['original_path']).name.startswith('test_')]
     m['train_fit_commands']=[]
     for e in entries:
      if e['original_path'].startswith('experiments/'+m['id']+'/') and Path(e['original_path']).name in ['fit.py','fit_batch.py','prepare_new_data.py','calibrate.py','batch.py']:
       m['train_fit_commands'].append({'script':e['path'],'status':'requires-boundary-review','scope':'train-only fit, never oldsample model reused as Round1 fit'})
     m['unresolved'] = [] if m['unique_runnable_variants'] else m['unresolved']
     # Historical learned source may embed oldsample constants; preserve, disclose, and provide fit scripts.
     if any(s in m['id'] for s in ['l1-ofi','market-trade-flow','qi-withdrawal','cost-gated-ioc','linear-l1','mlofi','ridge-mid']):m['training_requirement']='Review train_fit_commands and refit only Round1 train; preserved historical embedded weights/thresholds are historical variants, not newly fitted Round1 models.'
     write_json(DEST/m['id']/'manifest.json',m)
    x['methods']=methods;x['status']='dependencies-and-entrypoints-enriched';x['shared_source_roots']={c:str((DEST/'snapshots'/c/'source-manifest.json').relative_to(ROOT)) for c in commits};write_json(p,x)
    print('methods',len(methods),'unique variants per report',sum(len(m['unique_runnable_variants']) for m in methods),'registered configs',sum(len(m['registered_configs']) for m in methods))


def finalize():
    from pathlib import Path
    import json,re,hashlib,ast
    ROOT=Path(__file__).resolve().parents[2];DEST=ROOT/'research/train_eval_20261107/imports';path=DEST/'runnable-inventory.json';data=json.loads(path.read_text());methods=data['methods'];byid={m['id']:m for m in methods}

    def write(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
    def file_entry(p,original,kind='causal-strategy'):
     return {'path':str(p.relative_to(ROOT)),'executable_path':str(p.relative_to(ROOT)),'original_path':original,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'method_kind':kind,'params':{},'seed':0,'artifacts':[],'dependencies':[],'source_aliases':[]}
    for m in methods:
     root=ROOT/m['execution_root'];identifier=m['id'];m['aliases_to_other_implementations']=[]
     if '121533z-' in identifier:
      target=identifier.replace('121533z-','123500z-');other=byid.get(target)
      if other:
       m['aliases_to_other_implementations']=[target];m['unique_runnable_variants']=other['unique_runnable_variants'];m['technical_entrypoints']=other['technical_entrypoints'];m['train_fit_commands']=other['train_fit_commands'];m['unresolved']=other['unresolved'];m['kind']='implementation-registration-alias'
     if '120000z-glft-event-ofi' in identifier:
      source=root/'strategies/glft_ofi.py';m['unique_runnable_variants']=[file_entry(source,'strategies/glft_ofi.py')];m['kind']='strategy';m['unresolved']=[]
     if '123500z-mlofi-increment' in identifier or '121533z-mlofi-increment' in identifier or '123500z-linear-l1-alpha' in identifier or '121533z-linear-l1-alpha' in identifier:
      m['kind']='train-fit-export';learner=root/'finalization_tools/learn.py';template=root/'experiments/r0-20261107-123500z-linear-l1-alpha/template.py';levels=3 if 'mlofi' in identifier else 1
      m['train_fit_commands']=[{'script':str(learner.relative_to(ROOT)),'levels':levels,'mode_variants':['ridge','zero','qi'],'template':str(template.relative_to(ROOT)),'steps':['bounded export of fixed train and eval with locked Round1 manifest','fit <TRAIN features> <model.json>','runtime <model.json> <template.py> <new strategy.py> --mode ridge|zero|qi','score frozen model on eval only after train fit'],'status':'requires bounded export adapter: do not call legacy prepare or change locked splits','fit_params':{'ridge_alpha':1.0,'label_us':55000,'order_delay_us':5000}}]
      m['unresolved']=['Source and exporter preserved; fit/export requires existing train/eval split adapter, not a missing model implementation.']
     if 'maker-validation-pair' in identifier:
      base=file_entry(root/'strategies/inventory_market_maker.py','strategies/inventory_market_maker.py');alpha=byid['r1-20261107-125300z-alpha-mm-combos'];cfg=next(c for c in alpha['registered_configs'] if c['json']['candidate'].endswith('-A2'));a=file_entry(ROOT/cfg['resolved_strategy_path'],cfg['json']['strategy']);a['params']=cfg['params'];a['source_aliases']=[{'experiment':identifier,'candidate':'A2'}];m['unique_runnable_variants']=[base,a];m['kind']='paired-strategy-replay';m['unresolved']=[]
     if 'improve-ablation' in identifier:
      cfg=m['registered_configs'][0];v=file_entry(ROOT/cfg['resolved_strategy_path'],cfg['json']['strategy']);v['params']=cfg['params'];m['unique_runnable_variants']=[v];m['kind']='paired-strategy-replay';m['unresolved']=[]
     if 'pnl-bound' in identifier:
      source=root/'pnl_upper_bound.py';m['kind']='oracle-reference';m['oracle_entrypoint']={'script':str(source.relative_to(ROOT)),'mode':'flat-ending relaxed volume bound','causal':False,'requires_adapter':'Bound CSV event iterator to selected train/eval window; do not scan test; retains lifetime/time relaxation disclaimer.'};m['unresolved']=[]
     if 'executable-hindsight' in identifier:
      source=root/'hindsight_pnl.py';m['kind']='oracle-reference';m['unique_runnable_variants']=[];m['oracle_entrypoint']={'script':str(source.relative_to(ROOT)),'mode':'feasible hindsight lower-bound benchmark','causal':False,'requires_adapter':'Bound quote tape and engine replay to same selected train/eval window; oracle future quotes must never cross selected window end.'};m['unresolved']=[]
     if 'deeplob-lite' in identifier:m['kind']='planned-no-delivered-source';m['unresolved']=['No delivered model architecture/trainer in cached experiment refs. External /home/metju/my-quant input is not in Git. New explicit implementation required.']
     if 'offline-basket' in identifier:m['kind']='planned-missing-multileg-data';m['unresolved']=['No delivered adapter in cached refs. Round1 has one anonymized instrument; synchronized independent target/hedge leg tapes are absent. A fabricated duplicate leg would not verify original basket hypothesis.']
     if any(k in identifier for k in ['order-lifecycle','validation-harness','glft-correctness','integration-artifacts']):m['technical_kind']='synthetic/engine contract controls plus source policy replay where applicable; not standalone predictive edge'
     if 'ridge-mid-signal' in identifier:m['kind']='prediction-analysis';m['unresolved']=['Adapt record.py to bounded train/eval feed; fit scalers/ridge only train, score frozen coefficients on eval; current fit.py assumes internal80min split.'];m['unique_runnable_variants']=[]
     # Preserve every report version exactly, choose by commit/ref rule.
     reports=m['report_versions'];chosen=next((r for r in reports if r['commit']==m['chosen_commit']),reports[0]);old=Path(chosen['path']).read_bytes();exp=ROOT/'experiments'/identifier;exp.mkdir(parents=True,exist_ok=True);archive=exp/'archive';archive.mkdir(exist_ok=True)
     chosen_archive=archive/'20261107-before-train-eval.md'
     if chosen_archive.exists() and chosen_archive.read_bytes()!=old:raise ValueError('archive collision')
     chosen_archive.write_bytes(old)
     for r in reports:
      ar=archive/('version-'+r['git_blob']+'.md');content=Path(r['path']).read_bytes()
      if ar.exists() and ar.read_bytes()!=content:raise ValueError('version collision')
      ar.write_bytes(content)
     s=old.decode();s=re.sub(r'<!-- experiment-catalog:begin -->.*?<!-- experiment-catalog:end -->','',s,flags=re.S)
     match=re.search(r'^## (?:1\. )?(?:Hypotéza|Hypothesis)\s*\n\s*(.*?)(?:\n\s*\n|\Z)',s,re.M|re.S);hypothesis=match.group(1).strip() if match else 'Původní otázka je zachována v archivovaném reportu; samostatná hypotéza chyběla (unknown).'
     title=s.splitlines()[0]
     text=f'''{title}

    Importováno ze zachovaných Git objektů bez změny původních větví. Vybraná verze: `{m['chosen_commit']}` z `{m['chosen_ref']}`; výběr podle nejnovějšího timestampu commitu, všechny ostatní verze zachovány.

    ## Hypotéza

    {hypothesis}

    Přesné původní kritérium a původní závěry: [nezměněný archiv](archive/20261107-before-train-eval.md).

    ## Mechanismus

    Typ: `{m['kind']}`. Zdrojové varianty, závislosti, parametry a fit/test entrypointy jsou v [konkrétním manifestu](../../research/train_eval_20261107/imports/{identifier}/manifest.json). Historická implementace není automaticky potvrzený predikční signál.

    ## Podmínky a metriky

    Společný Round 1 dataset `362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`; train `[8661,7200000000)` µs, eval/validation `[7200000000,9600000000)` µs. Fit, scaling a výběr parametrů pouze na train; vyhodnocení zmrazeného artefaktu na eval. Přímo autorizované vyhodnocení všech metod nahrazuje dřívější limit12 eval konfigurací. Test `[9600000000,11999999026)` µs se neotevírá.

    Trading: stejný nativní engine a společné účetnictví; PnL, drawdown, penalty, fills/matche/lots, pozice, runtime a explicitní risk. Predikce navíc vyžaduje label/horizont, počty, missing/purge a naivní baseline. Technické kontroly nemají smyšlený obchodní PnL. Oracle se označuje jako nekauzální reference; nepovažuje se za strategii.

    ## Výsledky a závěr

    Nové train/eval měření tohoto importu zatím `not run`. Import zdrojů ani historické výsledky nejsou novým změřením. Konkrétní vstupy a stav proveditelnosti: [manifest tohoto experimentu](../../research/train_eval_20261107/imports/{identifier}/manifest.json).
    '''
     if m['unresolved']:text+='\n'+'\n'.join('- '+z for z in m['unresolved'])+'\n'
     text+='\n## Historie a důkazy\n\n- [Původní report](archive/20261107-before-train-eval.md); SHA-256 `'+hashlib.sha256(old).hexdigest()+'`.\n- Všechny další zachované verze jsou v `archive/version-<git-blob>.md`.\n- [Přesné importované zdroje, konfigurace a původ](../../research/train_eval_20261107/imports/'+identifier+'/manifest.json).\n- [Všechny importované metody](../../research/train_eval_20261107/imports/runnable-inventory.json).\n- Relativní cesty uvnitř přesných archivů se vztahují k původnímu adresáři experimentu.\n'
     report=exp/'README.md'
     if report.exists() and 'Importováno ze zachovaných Git objektů' not in report.read_text():raise ValueError('Refusing to overwrite existing report '+str(report))
     if not report.exists():report.write_text(text)
     write(DEST/identifier/'manifest.json',m)
    data['methods']=methods;data['status']='38-imports-ready-with-method-kind-and-explicit-gaps';write(path,data)
    print('38 report wrappers+archives imported; aliases/model/oracle routing resolved')


if __name__ == '__main__':
    main()
    enrich()
    finalize()
