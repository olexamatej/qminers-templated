"""Audit real run receipts, selector inputs and the canonical runner bridge."""
import json
import hashlib
import numpy as np
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from experiment_tools.store import digest
BASE=Path(__file__).parent
OUT=BASE/'runs/nested-v1'
GRID=(0.,.375,.75,1.125,1.5)

def read(p):
    return json.loads(p.read_text())

def winner(scores):
    return min(GRID,key=lambda k:(-scores[str(k)],abs(k-.75),k))

def main(canonical_id):
    summary=read(OUT/'summary.json')
    canonical=ROOT/'experiments/runs'/canonical_id
    canonical_out=read(canonical/'outcome.json')
    assert canonical_out['status']=='completed'
    assert canonical_out['completed_folds']==5
    extraction=read(OUT/'canonical-extraction.json')
    n=extraction['rows']
    labels=np.load(ROOT/'logs'/BASE.name/'features/labels.npz')
    for i in range(1,6):
        actual=read(OUT/f'prefix60/inner{i}/k0.75/result.json')
        reference=read(canonical/f'folds/{i}/result.json')
        assert actual==reference,(i,actual,reference)
        custom_req=read(OUT/f'prefix60/inner{i}/k0.75/request.json')
        ref_fit=read(canonical/f'folds/{i}/fit.json')
        assert custom_req['coef']==ref_fit['coef']
        assert custom_req['intercept']==ref_fit['intercept']
        cutoff=custom_req['fit_cutoff_us']
        mask=(labels['information_start']>=67)&(labels['information_end']<cutoff)&labels['label_available']
        assert not np.any(mask[n:])
        assert int(mask.sum())==ref_fit['training_rows']
        assert hashlib.sha256(np.packbits(mask[:n]).tobytes()).hexdigest()==ref_fit['mask_sha256']
        assert hashlib.sha256(np.packbits(mask).tobytes()).hexdigest()==custom_req['fit_mask_sha256']
    totals={name:0. for name in ('resubstitution','walk_forward','fixed_baseline')}
    for prefix in (60,80):
        folder=OUT/f'prefix{prefix}'
        selection=read(folder/'selection.json')
        resub={str(k):read(folder/f'resub/k{k}/outcome.json')['pnl'] for k in GRID}
        wf={str(k):sum(read(folder/f'inner{i}/k{k}/outcome.json')['pnl'] for i in range(1,6)) for k in GRID}
        assert resub==selection['resubstitution_scores']
        assert wf==selection['walk_forward_scores']
        assert winner(resub)==selection['selected']['resubstitution']
        assert winner(wf)==selection['selected']['walk_forward']
        for name,k in selection['selected'].items():
            totals[name]+=read(folder/f'outer/k{k}/outcome.json')['pnl']
        for k in GRID:
            assert (folder/'selection.json').stat().st_mtime_ns < (folder/f'outer/k{k}/request.json').stat().st_mtime_ns
    assert totals==summary['next_window_totals']
    requests=list(OUT.glob('**/request.json'))
    replays=0
    for path in requests:
        if path==OUT/'request.json':
            continue
        request=read(path)
        if request['role']!='resubstitution':
            assert request['fit_cutoff_us']<=request['score_us'][0]
        result=read(path.with_name('result.json'))
        outcome=read(path.with_name('outcome.json'))
        assert outcome['status']=='completed'
        assert result['pnl']==outcome['pnl']
        assert abs(result['pnl']-(result['cash']+result['inventory']*result['mark_price']-result['breach_penalty']))<1e-6
        replays+=1
    assert replays==77,replays
    for name,h in read(OUT/'request.json')['source_sha256'].items():
        assert digest(ROOT/name)==h
        assert digest(OUT/'source'/name)==h
    more=read(OUT/'more-data.json')
    assert len(more['rows'])==2
    result={'status':'passed','canonical_run':canonical_id,'canonical_folds_exact':5,
            'manual_replays':replays,'sealed_outer_selections':2,'data_sha256':read(OUT/'request.json')['data_sha256'],
            'checks':['canonical result and fit equality','training prefix containment','all candidates retained',
                      'selector recomputation','selection sealed before outer runs','accounting','source snapshot identity']}
    (OUT/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    main(sys.argv[1])
