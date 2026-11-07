"""Import HTTP summaries as explicitly incomplete client receipts, never worker archives."""
import hashlib
import json
from pathlib import Path

ROOT=Path('experiments/r2-20261107-211500z-jump-risk')
EVIDENCE=Path('experiments/evidence/r2-jump-risk')
DATASET='88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'
plan=json.loads((ROOT/'economic-plan.json').read_text())
manifest=json.loads(Path(f'experiments/datasets/{DATASET}.json').read_text())
hypothesis=json.loads(Path('experiments/hypotheses/r2-20261107-211500z-jump-risk/r1.json').read_text())


def retain(path,value):
    data=json.dumps(value,indent=2,ensure_ascii=False).encode()+b'\n'
    if path.exists():
        assert path.read_bytes()==data, f'Immutable evidence differs: {path}'
    else:
        path.write_bytes(data)


mapping={}
for name in ['baseline','flow-edge','same-time-null']:
    transport=EVIDENCE/f'http-{name}-20261107'
    receipt=json.loads((transport/'receipt.json').read_text())
    metadata=json.loads((transport/'upload-metadata.json').read_text())
    response=json.loads((transport/'response.json').read_text())
    assert receipt['http_status']==202
    assert response['outcome']['status']=='completed'
    run=response['run']
    source=(transport/'upload.py').read_bytes()
    sha=hashlib.sha256(source).hexdigest()
    assert sha==metadata['upload_sha256']
    cfg=json.loads(Path(f'experiments/configs/r2-jump-{name}.json').read_text())
    assert cfg['source_sha256'][cfg['strategy']]==sha
    outcome=response['outcome']
    assert outcome['completed_folds']==5
    assert outcome['execution_config']['order_accept_delay_ms']==5
    assert outcome['execution_config']['public_depth']==20
    assert outcome['execution_config']['max_position']==100
    assert outcome['execution_config']['max_potential_position']==1000
    assert outcome['execution_config']['position_breach_penalty_per_second']==10000
    assert [r['validation'] for r in outcome['folds']]==[f['validation'] for f in plan['folds']]
    target=Path('experiments/runs')/run
    target.mkdir(exist_ok=True)
    request={'id':run,'evidence_origin':'remote-http-client-receipt-v1',
             'candidate':cfg,'hypothesis':hypothesis,'dataset':manifest,
             'segment':manifest['segments'][0],
             'attribution':{'member':metadata['member'],'model':metadata['model'],'reasoning_effort':metadata['effort']},
             'final':False,'parent':None,'remote_job':receipt['job'],
             'evaluation':{'protocol':plan['protocol'],'scope':'train-only','folds':plan['folds'],
                           'requested_spec':plan['spec'],'fit_contract_locally_verified':'hb25-ols-v1'},
             'provenance_gaps':['Original worker request/environment/build and frozen source not available through API.',
                                'Actual per-fold fit.json coefficients and information intervals await SSH export.',
                                'Strict SSH host verification failed; no trust bypass attempted.'],
             'transport_receipt':str(transport/'receipt.json'),'upload_sha256':sha}
    retain(target/'request.json',request)
    retain(target/'outcome.json',outcome)
    (target/'source').mkdir(exist_ok=True)
    frozen=target/'source/strategy.py'
    if frozen.exists():
        assert frozen.read_bytes()==source
    else:
        frozen.write_bytes(source)
    for fold in outcome['folds']:
        directory=target/'folds'/str(fold['fold'])
        directory.mkdir(parents=True,exist_ok=True)
        retain(directory/'outcome.json',{'status':'completed',**fold,
                                         'evidence_origin':'remote-http-result-summary-v1'})
    mapping[name]={'remote_job':receipt['job'],'run':run,'upload_sha256':sha,
                   'frozen_upload':str(frozen),'request':str(target/'request.json'),
                   'outcome':str(target/'outcome.json'),'settings':outcome['execution_config'],
                   'fits':{'status':'unavailable-original-worker-archive','expected_recipe':'hb25-ols-v1'},
                   'pnl':outcome['metrics']['pnl'],'folds':[r['metrics']['pnl'] for r in outcome['folds']]}
retain(EVIDENCE/'remote-map.json',mapping)
print(json.dumps({name:{'run':r['run'],'pnl':r['pnl']} for name,r in mapping.items()},indent=2))
