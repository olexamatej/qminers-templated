"""Bounded, four-slot HTTP evaluator. No local economic replay and no capability in evidence."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import time
import urllib.error
import urllib.request

ROOT=Path('experiments/r2-20261107-214000z-ifj-fifo')
MANIFEST=json.loads((ROOT/'manifest.json').read_text())
BASE=Path('/tmp/jump-runner-base').read_text().strip().rstrip('/')
RUNS=Path('experiments/evidence/r2-ifj-fifo/runner-records')
DATASET='88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'
FOLDS=[[1350000041,1800000032],[1800000032,2250000024],[2250000024,2700000016],[2700000016,3150000008],[3150000008,3600000000]]


def save(path,obj):path.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')


def run_one(entry):
    name=entry['name'];directory=RUNS/('client-ifj-fifo-'+name)
    terminal=directory/'outcome.json'
    if terminal.exists():
        return name,json.loads(terminal.read_text())
    source=Path(entry['source']).read_bytes()
    assert hashlib.sha256(source).hexdigest()==entry['sha256']
    directory.mkdir(exist_ok=True)
    (directory/'source').mkdir(exist_ok=True)
    (directory/'source/strategy.py').write_bytes(source)
    request=directory/'request.json'
    if not request.exists():
        cfg=json.loads(Path('experiments/configs/ifj-fifo-'+name+'.json').read_text())
        save(request,{'id':directory.name,'evidence_origin':'remote-http-client-receipt-v1',
                      'candidate':cfg,'hypothesis':{'id':ROOT.name},'final':False,'parent':None,
                      'attribution':{'member':'Dominik Huml','model':'gpt-6.1-sol','reasoning_effort':'xhigh'},
                      'segment':{'name':'train','start_us':67,'end_us':3600000000},
                      'evaluation':{'protocol':'expanding-walk-forward-v1','folds':FOLDS,'initial_train_fraction':.375,
                                    'fit':'fixed-r2-prefix1350-ifj-ols','account_mode':'reset-per-fold'},
                      'upload_sha256':entry['sha256'],'params_baked_in_source':entry['params'],
                      'full_tape':{'status':'unavailable','pnl':None,'reason':'Full-mode API deferred by explicit user instruction','interval_us':[67,5999996014]},
                      'provenance_gap':'HTTP summary only; original worker source/build/fit archive unavailable.'})
    receipt=directory/'receipt.json'
    if receipt.exists():
        job=json.loads(receipt.read_text())['job']
    else:
        for attempt in range(20):
            req=urllib.request.Request(BASE+'/jobs',data=source,method='POST',headers={
                'Content-Type':'text/x-python','X-Member':'Dominik Huml','X-Model':'gpt-6.1-sol',
                'X-Reasoning-Effort':'xhigh','X-Hypothesis':f'{ROOT.name} {name}: exact same-price own FIFO conditional conservative quote retention; fixed R2 prefix1350 forecast, unchanged IOC/gate/risk'})
            try:
                with urllib.request.urlopen(req,timeout=40) as response:body=json.load(response);code=response.status
            except urllib.error.HTTPError as e:
                code=e.code;body=json.load(e)
            with (directory/'http-attempts.jsonl').open('a') as stream:
                stream.write(json.dumps({'attempt':attempt,'http_status':code,'job':body.get('job')})+'\n')
            if code==202:
                job=body['job'];save(receipt,{'job':job,'http_status':202,'upload_sha256':entry['sha256']});break
            if code in (409,429):time.sleep(3);continue
            raise RuntimeError(f'{name}: HTTP {code}: {body.get("error")}')
        else:raise RuntimeError(f'{name}: no runner slot after bounded retries')
    start=time.monotonic()
    while time.monotonic()-start<1050:
        with urllib.request.urlopen(BASE+'/jobs/'+job,timeout=40) as response:body=json.load(response)
        outcome=body.get('outcome',{})
        if outcome.get('status') in ('completed','failed'):
            save(directory/'response.json',body);save(terminal,outcome)
            if outcome['status']=='completed':
                assert outcome['completed_folds']==5
                assert [f['validation'] for f in outcome['folds']]==FOLDS
                settings=outcome['execution_config']
                assert (settings['order_accept_delay_ms'],settings['public_depth'],settings['max_position'],settings['max_potential_position'],settings['position_breach_penalty_per_second'])==(5,20,100,1000,10000)
                save(directory/'economic-report.json',{'strategy':name,'upload_sha256':entry['sha256'],
                    'dataset_sha256':DATASET,'remote_job':job,'remote_run':body['run'],
                    'full_tape':{'pnl':None,'status':'unavailable','interval_us':[67,5999996014],'reason':'Full-mode API deferred by user'},
                    'measured_segment':{'aggregate_pnl':outcome['metrics']['pnl'],'aggregate_is_continuous':False,
                                        'account_mode':'independent-reset-per-fold','folds':[{'fold':f['fold'],'interval_us':f['validation'],'pnl':f['metrics']['pnl']} for f in outcome['folds']]}})
            print(json.dumps({'name':name,'status':outcome['status'],'job':job,'pnl':outcome.get('metrics',{}).get('pnl')}),flush=True)
            return name,outcome
        time.sleep(3)
    raise TimeoutError(f'{name}: runner did not finish within client budget; job remains untouched')


def outcome(name):return json.loads((RUNS/('client-ifj-fifo-'+name)/'outcome.json').read_text())


def decide(wave):
    base=outcome('baseline');rows=[]
    for e in MANIFEST:
        if e['wave']>wave or e['name']=='baseline':continue
        path=RUNS/('client-ifj-fifo-'+e['name'])/'outcome.json'
        if not path.exists():continue
        o=json.loads(path.read_text())
        if o['status']!='completed':rows.append({'name':e['name'],'status':o['status']});continue
        delta=o['metrics']['pnl']-base['metrics']['pnl']
        paired=[a['metrics']['pnl']-b['metrics']['pnl'] for a,b in zip(o['folds'],base['folds'])]
        m=o['metrics'];bm=base['metrics']
        risk=m['breach_penalty']<=bm['breach_penalty']+250 and m['drawdown_sampled']<=1.25*bm['drawdown_sampled']
        rows.append({'name':e['name'],'pnl':m['pnl'],'delta':delta,'paired_deltas':paired,'paired_wins':sum(x>0 for x in paired),
                     'penalty':m['breach_penalty'],'drawdown':m['drawdown_sampled'],'lots':m['traded_volume'],
                     'screen_pass':e['wave']>0 and delta>=.01*bm['pnl'] and sum(x>0 for x in paired)>=3 and risk,
                     'final_pass':e['wave']>0 and delta>=.02*bm['pnl'] and sum(x>0 for x in paired)>=4 and m['worst_fold_pnl']>=bm['worst_fold_pnl']-1000 and risk})
    result={'wave':wave,'baseline_pnl':base['metrics']['pnl'],'rows':rows,
            'continue_registered_grid':any(r.get('screen_pass',False) for r in rows),'full_pnl':'unavailable; deferred API'}
    folder=Path('experiments/evidence/r2-ifj-fifo');folder.mkdir(exist_ok=True)
    save(folder/f'wave{wave}-decision.json',result)
    print(json.dumps(result,indent=2),flush=True)
    return result


def main():
    p=argparse.ArgumentParser();p.add_argument('wave',type=int,choices=[0,1,2]);args=p.parse_args()
    if args.wave>0:
        base,disabled=outcome('baseline'),outcome('disabled')
        assert base['status']==disabled['status']=='completed'
        assert base['metrics']==disabled['metrics'],'Disabled metrics mismatch'
        assert [f['output_sha256'] for f in base['folds']]==[f['output_sha256'] for f in disabled['folds']],'Disabled curve mismatch'
        assert base['metrics']['pnl']==171682,'Unexpected exact IFJ baseline; stop'
    if args.wave==2:
        previous=json.loads(Path('experiments/evidence/r2-ifj-fifo/wave1-decision.json').read_text())
        if not previous['continue_registered_grid']:
            raise RuntimeError('Preregistered weak-effect stop: wave 2 must not upload')
    entries=[e for e in MANIFEST if e['wave']==args.wave]
    with ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(run_one,entries))
    if args.wave>0:decide(args.wave)


if __name__=='__main__':main()
