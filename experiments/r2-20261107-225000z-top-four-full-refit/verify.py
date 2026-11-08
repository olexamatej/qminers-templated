"""Verify real exported models, independent OLS solution and full replay receipts."""
import ast
import csv
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import lstsq

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def strip_fit(source):
    tree = ast.parse(source)
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef))
    cls.body = [n for n in cls.body if not (isinstance(n, ast.Assign)
                and isinstance(n.targets[0], ast.Name)
                and n.targets[0].id in ('COEF', 'INTERCEPT'))]
    return ast.dump(tree, include_attributes=False)


def main():
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    request = read(HERE/'request.json')
    fit = read(HERE/'fit.json')
    for path, expected in request['sources'].items():
        assert sha(ROOT/path) == expected, path
    assert sha(Path(request['data'])) == request['data_sha256']
    cache = ROOT/'logs'/HERE.name/'recording.npz'
    assert sha(cache) == fit['recording_sha256']
    recorded = np.load(cache)
    rows, mids = recorded['rec'], recorded['mids']
    mask = (rows[:,0] >= 60_000_000) & (rows[:,0]+500_000 <= mids[-1,0])
    assert int(mask.sum()) == fit['training_rows']
    assert int(rows[mask][-1,0]+500_000) == fit['last_label_endpoint_us']
    assert fit['last_label_endpoint_us'] <= fit['last_valid_callback_us'] < request['range_us'][1]
    assert hashlib.sha256(np.packbits(mask)).hexdigest() == fit['mask_sha256']
    x = np.c_[rows[mask,5:],np.ones(mask.sum())]
    target = mids[np.searchsorted(mids[:,0],rows[mask,0]+500_000,side='right')-1,1]-rows[mask,1]
    independently_fitted,_,rank,_ = lstsq(x,target,lapack_driver='gelsy')
    beta = np.array([*fit['coef'],fit['intercept']])
    np.testing.assert_allclose(independently_fitted,beta,rtol=0,atol=1e-12)
    assert rank == 16
    results=[]
    for entry in read(HERE/'exports.json'):
        name=entry['name']
        source=HERE/'sources'/(name+'.py')
        model=HERE/'models'/(name+'.py')
        assert sha(source)==entry['sha256']
        assert sha(model)==entry['retrained_sha256']
        assert model.stat().st_size < 1024*1024
        assert strip_fit(source.read_text())==strip_fit(model.read_text())
        exported=load_strategy_from_file(model)
        assert tuple(exported.COEF)==tuple(fit['coef']) and exported.INTERCEPT==fit['intercept']
        original=load_strategy_from_file(source)
        assert tuple(original.COEF)!=tuple(exported.COEF)
        directory=HERE/'runs'/name
        outcome=read(directory/'outcome.json')
        assert outcome['exit_code']==0
        progress=read(directory/'progress.json')[-1]
        assert progress['done']==progress['total']==2193064 and progress['percent']==100
        metadata=read(directory/'metadata.json')
        for key,value in {'latency':.005,'position_limit':100,'max_potential_position':1000,
                          'position_breach_penalty_per_second':10000.}.items():
            assert metadata[key]==value
        result=read(directory/'result.json')
        assert all(np.isfinite(v) for v in result.values())
        assert abs(result['pnl']-(result['cash']+result['inventory']*result['mark_price']-
                                 result['breach_penalty'])) < 1e-8
        with (directory/'pnl.csv').open() as stream:
            curve=list(csv.DictReader(stream))
        assert abs(float(curve[-1]['pnl'])-result['pnl']) < 1e-8
        assert abs(float(curve[-1]['elapsed_s'])-5999.995946) < 1e-6
        result_sha=sha(directory/'result.json')
        results.append(dict(name=name,pnl=result['pnl'],result_sha256=result_sha,
                            strategy_sha256=sha(model),full_event_count_verified=True,
                            final_curve_matches_result=True,policy_unchanged=True))
    evidence=dict(status='passed',verified_models=results,training_rows=fit['training_rows'],
                  independent_qr_max_coefficient_error=float(np.max(np.abs(independently_fitted-beta))),
                  backend=ExchangeSimulator.__module__,
                  historical_prefix_parity=fit['historical_prefix_parity'],
                  limitation='Historical prefix literals not reproduced; current-source full-history fit verified.')
    prior=Path('/tmp/ifj-insert-information-diagnostic/prefix.npz')
    if prior.exists():
        earlier=np.load(prior)
        np.testing.assert_array_equal(rows[rows[:,0]<1350e6],earlier['rec'])
        np.testing.assert_array_equal(mids[mids[:,0]<1350e6],earlier['mids'])
        evidence['independent_prior_no_action_prefix_recording']=dict(
            path=str(prior),sha256=sha(prior),exact_feature_rows=len(earlier['rec']),
            exact_mid_change_rows=len(earlier['mids']))
    (HERE/'verification.json').write_text(json.dumps(evidence,indent=2)+'\n')
    print(json.dumps(evidence,indent=2))


if __name__=='__main__':
    main()
