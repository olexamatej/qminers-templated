"""Register and replay preserved causal strategy variants on train then validation."""
from concurrent.futures import ThreadPoolExecutor, as_completed
import argparse
import ast
import inspect
import gzip
import hashlib
import shutil
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
HERE = Path('research/train_eval_20261107')
INVENTORY = HERE / 'imports/runnable-inventory.json'
DATASET = '362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940'
PREFIX = 'r1-20261107-135300z-imported-replays'


def register_hypothesis(store, method):
    reference = method['id'] + '-r1'
    try:
        store.hypothesis(reference)
        return reference
    except FileNotFoundError:
        pass
    for entry in method.get('hypotheses', []):
        original = entry.get('hypothesis', {})
        if original.get('revision') == 1 and original.get('id') == method['id']:
            allowed = {'id','revision','claim','rationale','success_criterion'}
            store.add_hypothesis({k:v for k,v in original.items() if k in allowed})
            return reference
    store.add_hypothesis({'id': method['id'], 'revision': 1,
        'claim': f'Reproduce the preserved executable variants of {method["id"]} under common train/evaluation conditions.',
        'rationale': 'Original historical research statements remain in archived report versions; this registration makes no invented historical success claim. Source report: ' + method['report_versions'][0]['path'],
        'success_criterion': 'Measure every preserved concrete source/parameter variant on Round1 train then validation with identical engine/accounting and all16metrics; disclose failures and risk differences. No retuning or reserved test.'})
    return reference


def content_identity(source_hash, params, seed, artifacts=None):
    from experiment_tools.store import fingerprint
    return fingerprint({'source':source_hash, 'params':params, 'seed':seed,
                        'dependencies':artifacts or {}})


def freeze(root, content):
    from experiment_tools.store import publish
    import hashlib
    sha = hashlib.sha256(content).hexdigest()
    name = HERE / 'imported-source' / f'{sha}.py'
    path = root / name
    if path.exists():
        if path.read_bytes() != content:
            raise ValueError('Frozen source hash collision')
    else:
        publish(path, content)
    return name.as_posix(), sha


def entry_inputs(method):
    for source in method.get('unique_runnable_variants', []):
        if source.get('method_kind') == 'causal-strategy':
            yield source, source.get('params', {}), source.get('seed', 0), None
    for config in method.get('registered_configs', []):
        value = config['json']
        if not config.get('resolved_strategy_path'):
            continue
        source = {'path': config['resolved_strategy_path'], 'executable_path': config['resolved_strategy_path'],
                  'original_path':value['strategy'], 'sha256': value['source_sha256'][value['strategy']],
                  'artifacts':config.get('artifacts', []), 'commit':config['commit'],
                  'source_aliases':[{'experiment':method['id'], 'path':config['original_path'], 'commit':config['commit']}],
                  'method_kind':'causal-strategy'}
        yield source, value.get('params', {}), value.get('seed', 0), value['candidate']


def prepare(root, plan_name='imported-plan.json'):
    from experiment_tools.runner import captured_backend, environment
    from experiment_tools.store import Store, digest, json_bytes, publish, read_json, utc_now
    from simulator.main import load_strategy_from_file
    store = Store(root)
    plan_path = root / HERE / plan_name
    if plan_path.exists():
        raise FileExistsError('imported-plan.json exists; never overwrite evidence')
    inventory = read_json(root / INVENTORY)
    old_plan = read_json(root / 'research/experiment_alignment_20261107/plan.json')
    old_train = read_json(root / 'research/experiment_alignment_20261107/results.json')
    old_eval = read_json(root / HERE / 'existing-cohort-eval.json')
    train_by = {r['candidate']:r['run'] for r in old_train['results'] if r['status']=='completed'}
    eval_by = {r['candidate']:r['run'] for r in old_eval['results'] if r['status']=='completed'}
    existing = {content_identity(c['strategy_sha256'],c['params'],c['seed']):
                {'candidate':c['candidate'],'train_run':train_by[c['candidate']],'eval_run':eval_by[c['candidate']]}
                for c in old_plan['candidates'] if c['candidate'] in train_by and c['candidate'] in eval_by}
    previously_registered = {}
    for previous_path in sorted((root / HERE).glob('imported-plan*.json')):
        previous = read_json(previous_path)
        previously_registered.update({c['identity']:c for c in previous['candidates'] if 'candidate' in c})
    unique = {}
    failures = []
    method_status = []
    for method in inventory['methods']:
        inputs = list(entry_inputs(method))
        method_status.append({'id':method['id'],'input_count':len(inputs), 'kind':method.get('kind'),
                              'unresolved':method.get('unresolved',[])})
        if not inputs:
            continue
        revision = register_hypothesis(store,method)
        for original, params, seed, original_candidate in inputs:
            alias = {'experiment':method['id'], 'original_path':original['original_path'],
                     'imported_path':original.get('path'), 'commit':original.get('commit'),
                     'source_aliases':original.get('source_aliases',[]),
                     'original_candidate':original_candidate, 'params':params,'seed':seed,
                     'hypothesis_revision':revision, 'original_sha256':original['sha256']}
            try:
                input_path = root / original.get('executable_path',original['path'])
                if digest(input_path) != original['sha256']:
                    raise ValueError('Imported source differs from archival hash')
                content = input_path.read_bytes()
                artifacts = original.get('artifacts',[])
                dependency_hashes = {name:digest(root/name) for name in artifacts}
                identity = content_identity(original['sha256'],params,seed,dependency_hashes)
                if identity in unique:
                    unique[identity]['aliases'].append(alias)
                    continue
                strategy, sha = freeze(root,content)
                instance = load_strategy_from_file(root/strategy,parameters=params)
                signature = inspect.signature(type(instance))
                bound=signature.bind(**params);bound.apply_defaults()
                effective = {k:v for k,v in bound.arguments.items()
                             if signature.parameters[k].kind not in (inspect.Parameter.VAR_POSITIONAL,inspect.Parameter.VAR_KEYWORD)}
                entry = {'identity':identity,'strategy':strategy,'strategy_sha256':sha,
                    'params':params,'seed':seed,'effective_params':effective,'artifacts':artifacts,
                    'dependency_sha256':dependency_hashes,'hypothesis_revision':revision,'aliases':[alias],
                    'selected_class':type(instance).__name__,
                    'training_provenance':'Archived constants/embedded fitted coefficients retained unchanged; this replay does not refit historical models. Validation is a transfer evaluation, not evidence of fresh training.'}
                if identity in existing:
                    entry.update(reuse=existing[identity])
                unique[identity]=entry
            except Exception as error:
                failures.append({'alias':alias,'status':'preparation-failed',
                                 'error':{'type':type(error).__name__,'message':str(error)}})
    number=1
    for entry in unique.values():
        if 'reuse' in entry:
            continue
        if entry['identity'] in previously_registered:
            previous = previously_registered[entry['identity']]
            for key in ('candidate', 'config', 'source_sha256'):
                entry[key] = previous[key]
            continue
        while (store.base/'configs'/f'{PREFIX}-I{number:03d}.json').exists():
            number+=1
        identifier=f'{PREFIX}-I{number:03d}'
        candidate=store.add_candidate({'candidate':identifier,'dataset':DATASET,
            **{k:entry[k] for k in ('hypothesis_revision','strategy','params','seed','artifacts')}})
        if captured_backend(candidate) != 'simulator._engine_native':
            raise ValueError('Active native build required')
        entry.update(candidate=identifier,config=f'experiments/configs/{identifier}.json',source_sha256=candidate.source_sha256)
        number+=1
    plan={'created_utc':utc_now(),'dataset':DATASET,'splits':['train','validation'],
        'train_interval_us':[8661,7200000000],'eval_interval_us':[7200000000,9600000000],
        'environment':environment(),'inventory_sha256':digest(root/INVENTORY),
        'script_sha256':digest(__file__),'baseline':{'train_run':train_by[old_plan['baseline']],
                                                   'eval_run':eval_by[old_plan['baseline']]},
        'methods':method_status,'candidates':list(unique.values()),'preparation_failures':failures,
        'authorization':'User requests all experiments train then eval; previous12configuration validation budget superseded; reserved test remains closed.',
        'criterion':'All preserved concrete variants and explicit configurations, no tuning, train before validation,16same metrics, expose risk differences; no promotion/unseen claim.'}
    publish(plan_path,json_bytes(plan))
    return plan


def archive_logs(root, run, outcome):
    """Keep original outcome hashes; remove owned bulk only after gzip roundtrip proof."""
    from experiment_tools.store import digest
    archives = []
    for name in ('run.jsonl', 'events.csv', 'book_deltas.csv', 'trades.csv'):
        path = root / 'logs/experiments' / run / name
        if not path.is_file():
            continue
        original = digest(path)
        expected = outcome.get('output_sha256', {}).get(name)
        if expected is not None and original != expected:
            raise ValueError(f'Bulk log changed before archival: {path}')
        target = path.with_name(name + '.gz')
        with path.open('rb') as source, target.open('xb') as output:
            with gzip.GzipFile(filename='', mode='wb', fileobj=output, compresslevel=1, mtime=0) as zipped:
                shutil.copyfileobj(source, zipped)
        with gzip.open(target, 'rb') as restored:
            if hashlib.file_digest(restored, 'sha256').hexdigest() != original:
                raise ValueError(f'Gzip roundtrip mismatch: {target}')
        archives.append({'original_path':path.relative_to(root).as_posix(),
            'archive_path':target.relative_to(root).as_posix(), 'original_sha256':original,
            'archive_sha256':digest(target), 'uncompressed_bytes':path.stat().st_size,
            'compressed_bytes':target.stat().st_size,
            'restore':'gzip -dk <archive_path>; verify original_sha256 before analysis',
            'outcome_hash_verified':expected is not None})
        path.unlink()
    return archives


def run(root,workers,plan_name='imported-plan.json'):
    from experiment_tools.runner import run_candidate,environment
    from experiment_tools.store import Store,digest,json_bytes,new_id,publish,read_json,utc_now
    from experiment_tools.workflow import compare
    store=Store(root);plan_path=root/HERE/plan_name;plan=read_json(plan_path)
    target=root/HERE/plan_name.replace('plan','results')
    if target.exists():raise FileExistsError('imported-results.json exists')
    if plan['dataset']!=DATASET or plan['splits']!=['train','validation'] or plan['eval_interval_us']!=[7200000000,9600000000]:
        raise ValueError('Only locked train then validation allowed')
    if plan['environment']!=environment():raise ValueError('Frozen environment differs')
    progress=root/HERE/'imported-progress'/new_id();progress.mkdir(parents=True)
    publish(progress/'execution.json',json_bytes({'created_utc':utc_now(),'plan':plan_path.relative_to(root).as_posix(),
        'plan_sha256':digest(plan_path),'driver_sha256':digest(__file__),
        'bulk_archival':'After each newly owned run, gzip bulk logs, prove original outcome SHA and gzip roundtrip SHA, then remove raw. Original outcome records stay unchanged.'}))
    def perform(entry):
        result={'identity':entry['identity'],'candidate':entry.get('candidate',entry.get('reuse',{}).get('candidate')),
                'aliases':entry['aliases'],'params':entry['params'],'effective_params':entry['effective_params'],
                'training_provenance':entry['training_provenance'],'reused':'reuse' in entry}
        if 'reuse' in entry:
            train=entry['reuse']['train_run'];evaluation=entry['reuse']['eval_run']
        else:
            train=run_candidate(store,config=root/entry['config'],split='train')
            train_outcome=read_json(store.run_dir(train)/'outcome.json')
            publish(progress/(entry['identity']+'-train.json'),json_bytes({'candidate':entry['candidate'],'run':train,'outcome':train_outcome}))
            train_archives=archive_logs(root,train,train_outcome)
            publish(progress/(entry['identity']+'-train-archives.json'),json_bytes({'run':train,'archives':train_archives}))
            if train_outcome['status']!='completed':
                result.update(status='train-failed',train_run=train,train_outcome=train_outcome)
                publish(progress/(entry['identity']+'.json'),json_bytes(result));return result
            evaluation=run_candidate(store,parent=train,split='validation')
            eval_outcome=read_json(store.run_dir(evaluation)/'outcome.json')
            eval_archives=archive_logs(root,evaluation,eval_outcome)
            publish(progress/(entry['identity']+'-validation-archives.json'),json_bytes({'run':evaluation,'archives':eval_archives}))
            result['bulk_archives']={'train':train_archives,'validation':eval_archives}
        a=read_json(store.run_dir(train)/'outcome.json');b=read_json(store.run_dir(evaluation)/'outcome.json')
        result.update(train_run=train,eval_run=evaluation,train_outcome=a,eval_outcome=b,
                      status='completed' if a['status']==b['status']=='completed' else 'eval-failed')
        publish(progress/(entry['identity']+'.json'),json_bytes(result));return result
    results=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures={pool.submit(perform,entry):entry for entry in plan['candidates']}
        for future in as_completed(futures):
            entry=futures[future]
            try:row=future.result()
            except Exception as error:
                row={'identity':entry['identity'],'aliases':entry['aliases'],'status':'orchestration-failed',
                     'error':{'type':type(error).__name__,'message':str(error)}}
                receipt=progress/(entry['identity']+'.json')
                if not receipt.exists():publish(receipt,json_bytes(row))
            results.append(row)
            print(row.get('candidate',row['identity'][:8]),row['status'],row.get('train_run'),row.get('eval_run'),flush=True)
    comparisons={};comparison_errors={}
    for split,field,baseline in [('train','train_run',plan['baseline']['train_run']),('validation','eval_run',plan['baseline']['eval_run'])]:
        try:comparisons[split]=compare(store,[r[field] for r in results if r['status']=='completed'],baseline)
        except ValueError as error:comparison_errors[split]=str(error)
    final={'finished_utc':utc_now(),'dataset':DATASET,'splits':['train','validation'],
           'plan_sha256':digest(plan_path),'results':sorted(results,key=lambda r:r['identity']),
           'comparisons':comparisons,'comparison_errors':comparison_errors,
           'preparation_failures':plan['preparation_failures'],
           'all_completed':all(r['status']=='completed' for r in results) and not comparison_errors and not plan['preparation_failures']}
    publish(target,json_bytes(final));return final


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=ROOT)
    sub=parser.add_subparsers(dest='command',required=True);prep=sub.add_parser('prepare');prep.add_argument('--plan',default='imported-plan.json')
    runner=sub.add_parser('run');runner.add_argument('--workers',type=int,default=8);runner.add_argument('--plan',default='imported-plan.json')
    args=parser.parse_args();root=args.root.resolve();sys.path.insert(0,str(root))
    if args.command=='prepare':
        plan=prepare(root,args.plan);print('prepared',len(plan['candidates']),'failures',len(plan['preparation_failures']))
    else:
        if not 1<=args.workers<=8:parser.error('Use1to8workers')
        result=run(root,args.workers,args.plan);print('completed',sum(r['status']=='completed' for r in result['results']),'all_completed',result['all_completed'])
        if not result['all_completed']:raise SystemExit(1)


if __name__=='__main__':main()
