"""Prefix-only monotone score transport; no return labels or scored-fold inputs."""
import hashlib
import json
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
CUTOFF=1_348_995_000


def quantile_map(source,target):
    q=np.arange(1,101)/100.
    xs,ys=np.quantile(np.abs(source),q),np.quantile(np.abs(target),q)
    knots=[[0.,0.]]
    for x,y in zip(xs,ys):
        if x>knots[-1][0]:
            knots.append([float(x),float(y)])
        elif x>0:
            knots[-1][1]=float(y)
    assert len(knots)>1 and np.all(np.diff(np.asarray(knots)[:,0])>0)
    assert np.all(np.diff(np.asarray(knots)[:,1])>=0)
    return knots


def calibrate(d):
    mask=(d['timestamp_us']<CUTOFF)&(d['spread']==1)&np.isfinite(d['parent'])&np.isfinite(d['delta'])
    maps=[]
    counts=[]
    for sign in (1,-1):
        states=[]
        for regime in (0,1):
            keep=mask&(d['regime']==regime)
            assert keep.sum()>=100
            states.append(quantile_map(d['parent'][keep]+sign*d['delta'][keep],d['parent'][keep]))
            if sign==1:
                counts.append(int(keep.sum()))
        maps.append(states)
    return {'maps':maps,'samples_by_regime':counts,'last_fitting_observation_us':int(d['timestamp_us'][mask].max()),
            'fit_cutoff_us':CUTOFF,'model_available_us':1_350_000_000}


if __name__ == '__main__':
    gate=json.loads((HERE/'information-gate.json').read_text())
    assert gate['passed'], 'Information gate failed; no calibration or policy run authorized by protocol'
    with np.load(HERE/'observations.npz') as data:
        result=calibrate(data)
    result['observation_sha256']=hashlib.sha256((HERE/'observations.npz').read_bytes()).hexdigest()
    result['fit_source_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    (HERE/'fit.json').write_text(json.dumps(result,indent=2)+'\n')
    p=HERE/'strategy.py';s=p.read_text()
    assert s.count('    RT_MAPS = None\n')==1
    s=s.replace('    RT_MAPS = None\n','    RT_MAPS = '+repr(result['maps'])+'\n')
    p.write_text(s)
    print(json.dumps({k:v for k,v in result.items() if k!='maps'},indent=2))
