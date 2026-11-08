"""Apply the preregistered information gate to frozen residual scores."""
import hashlib
import json
from pathlib import Path
import sys
from types import SimpleNamespace

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
import numpy as np
from tools import signal_lab as lab
import features as feature_module


if __name__ == '__main__':
    meta,f,e=lab.load_pack()
    assert f.timestamp_us.max() < 3_600_000_000
    _,folds=lab.folds_for(meta)
    problems=lab.causality_check(f,e,feature_module,[])
    assert not problems,problems
    obs=np.load(HERE/'observations.npz'); prefix=np.load(HERE/'prefix.npz')
    n=len(prefix['timestamp_us'])
    for key in prefix.files:
        assert np.array_equal(obs[key][:n],prefix[key],equal_nan=True),key
    values=feature_module.features(f)
    grid=lab.Grid(f,100,5,[1.,5.])
    report=lab.evaluate(values,grid,folds,[1.,5.],.95,base_names=('parent',))
    parent=lab.evaluate({'parent':values['parent']},grid,folds,[1.,5.],.95)['parent']
    differences=[a['ic']-b['ic'] for a,b in zip(report['raw']['1s']['folds'],parent['1s']['folds'])]
    edge=report['raw']['1s']
    passed=np.mean(differences)>0 and sum(x>0 for x in differences)>=3 and edge['edge_ticks']>0 and edge['edge_t']>=2
    result={'passed':bool(passed),'mean_ic_difference':float(np.mean(differences)),
        'fold_ic_differences':differences,'positive_folds':sum(x>0 for x in differences),
        'parent':parent,'report':report,'causality_problems':problems,
        'independent_prefix_samples_equal':n,
        'signal_lab_sha256':hashlib.sha256((ROOT/'tools/signal_lab.py').read_bytes()).hexdigest(),
        'observations_sha256':hashlib.sha256((HERE/'observations.npz').read_bytes()).hexdigest()}
    (HERE/'information-gate.json').write_text(json.dumps(result,indent=2)+'\n')
    args=SimpleNamespace(horizons=[1.,5.],grid_ms=100.,latency_ms=5.,quantile=.95,base='parent')
    (HERE/'signal-screen.md').write_text(lab.render(report,args,problems,folds))
    print(json.dumps({k:result[k] for k in ('passed','mean_ic_difference','fold_ic_differences','positive_folds')},indent=2))
    print(lab.render(report,args,problems,folds))
