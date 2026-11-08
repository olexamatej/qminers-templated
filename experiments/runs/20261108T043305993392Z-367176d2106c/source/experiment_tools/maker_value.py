"""Frozen M01 action-value prefix fitter; original C003 base weights stay fixed."""
import ast,hashlib
from pathlib import Path
import numpy as np
from .store import publish,json_bytes

FEATURES=('forecast','fv','spread','queue_log','touch_log','flow')
DATA_SHA='ce738fa5419ce781843d271232f3664c3429d4f0832bceae4334156553e60690'

def validate_source(source):
    # This economic experiment is allowed to alter submission policy, not base features.
    tree=ast.parse(source)
    methods={n.name:n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef)}
    expected={'_features':'818dba07dbe6e171ca79ac40665b5182e0bc01618e84364ed3b188a04c24b635',
              '_ingest_flow':'2db63dd31fb8128281afcf2ab1d8ea93d9e71b7545f46678070282c3081d3846'}
    for name,sha in expected.items():
        if name not in methods or hashlib.sha256(ast.dump(methods[name],include_attributes=False).encode()).hexdigest()!=sha:
            raise ValueError('Maker-value fitter requires audited C003 input features')

def fit(fold,candidate,directory):
    paths=[Path(p) for p in candidate.artifacts if p.endswith('/dataset.npz')]
    if len(paths)!=1 or hashlib.sha256(paths[0].read_bytes()).hexdigest()!=DATA_SHA:
        raise ValueError('Maker-value needs the exact frozen action-value dataset')
    a=np.load(paths[0])['rows'];ts=a[:,0].astype(np.int64)
    mask=np.zeros(len(a),dtype=bool)
    for lo,hi in fold.training:
        mask|=(ts>=lo)&(ts+1000000<hi)
    if mask.sum()<100:raise ValueError('Insufficient prefix labels')
    x=a[mask,2:8];y=np.column_stack([a[mask,8],a[mask,9]-a[mask,8]])
    mu=x.mean(0);scale=x.std(0);scale[scale<1e-12]=1
    z=np.column_stack([np.ones(len(x)),(x-mu)/scale]);ridge=np.eye(7)*32;ridge[0,0]=0
    beta=np.linalg.solve(z.T@z+ridge,z.T@y)
    result=dict(mode='maker-value-v1',feature_order=FEATURES,mu=mu.tolist(),scale=scale.tolist(),beta=beta.tolist(),training_rows=int(mask.sum()),last_label_us=int((ts[mask]+1000000).max()),fold=fold.to_dict(),dataset_sha256=DATA_SHA,base_weights='inherited fixed C003; available before first scored fold')
    assert result['last_label_us']<fold.validation[0]
    publish(directory/'fit.json',json_bytes(result));return result

def apply(strategy,fitted):
    strategy.maker_mu=tuple(fitted['mu']);strategy.maker_scale=tuple(fitted['scale']);strategy.maker_beta=tuple(tuple(row) for row in fitted['beta'])
