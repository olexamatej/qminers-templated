"""Freeze two prefix-only residual trees and enforce the predeclared information gate."""
import hashlib
import json
from pathlib import Path
import sys
from types import SimpleNamespace

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from tools import signal_lab as lab
from strategy import HybridTakeReplace

SETTINGS=dict(loss='squared_error',learning_rate=.05,max_iter=100,max_leaf_nodes=7,
    max_depth=3,min_samples_leaf=200,l2_regularization=10,max_bins=64,
    early_stopping=False,random_state=0)
AVAILABLE=1_350_000_000


def export(model):
    trees=[]
    for predictors in model._predictors:
        assert len(predictors)==1
        nodes=predictors[0].nodes
        assert not nodes['is_categorical'].any()
        trees.append([[float(n['value']),int(n['feature_idx']),float(n['num_threshold']),
            int(n['left']),int(n['right']),int(n['missing_go_to_left']),int(n['is_leaf'])]
            for n in nodes])
    return [float(model._baseline_prediction[0,0]),trees]


def main():
    assert not (HERE/'fit.json').exists(), 'Preserve prior fit evidence'
    obs=np.load(HERE/'observations.npz');prefix=np.load(HERE/'prefix.npz')
    n=len(prefix['timestamp_us'])
    for key in prefix.files:
        assert np.array_equal(obs[key][:n],prefix[key],equal_nan=True),key
    finite=np.isfinite(obs['feature_us'])
    assert np.all(obs['feature_us'][finite]<=obs['timestamp_us'][finite])
    assert np.all(obs['timestamp_us'][finite]-obs['feature_us'][finite]<10000)
    manifest,f,_=lab.load_pack()
    assert f.timestamp_us.max()<3_600_000_000
    _,folds=lab.folds_for(manifest)
    grid=lab.Grid(f,100,5,[1.,5.])
    ix=np.searchsorted(obs['timestamp_us'],grid.times,side='right')-1
    x=obs['x'][np.maximum(ix,0)]
    p=obs['parent'][np.maximum(ix,0)]
    y=grid.labels[1.]['ret']
    valid=(ix>=0)&np.isfinite(x).all(1)&np.isfinite(p)&np.isfinite(y)
    training=valid&(grid.times>=60_000_000)&(grid.labels[1.]['end_us']<AVAILABLE)
    assert training.sum()>1000
    base=np.column_stack([np.ones(len(p)),p,x[:,2],x[:,3],p*x[:,4]])
    coef=np.linalg.lstsq(base[training],y[training],rcond=None)[0]
    residual=y-base@coef
    models=[]; predictions=[];parity=[]
    for columns in (28,10):
        model=HistGradientBoostingRegressor(**SETTINGS).fit(x[training,:columns],residual[training])
        out=np.full(len(p),np.nan)
        out[valid]=model.predict(x[valid,:columns])
        encoded=export(model)
        strategy=HybridTakeReplace()
        strategy.BOOK_MODELS=[encoded]
        test=x[valid,:columns][::max(1,valid.sum()//100)].copy()
        test=np.vstack([test,test[:columns]])
        for j in range(columns):
            test[-columns+j,j]=np.nan
        actual=np.array([strategy._book_predict(row,0) for row in test])
        error=float(np.max(np.abs(actual-model.predict(test))))
        assert error<1e-10,error
        models.append(encoded);predictions.append(.5*np.tanh(out/.5));parity.append(error)
    grid.rows=np.arange(len(grid.times))
    values={'parent':p,'full':p+predictions[0],'state_only':p+predictions[1]}
    report=lab.evaluate(values,grid,folds,[1.,5.],.95)
    deltas=[a['ic']-b['ic'] for a,b in zip(report['full']['1s']['folds'],report['parent']['1s']['folds'])]
    state_deltas=[a['ic']-b['ic'] for a,b in zip(report['full']['1s']['folds'],report['state_only']['1s']['folds'])]
    residual_ics=[lab.spearman(predictions[0][grid.mask(fold.validation)],residual[grid.mask(fold.validation)])
                  for fold in folds]
    edge=report['full']['1s']
    passed=(np.mean(deltas)>=.005 and sum(v>0 for v in deltas)>=4 and np.mean(residual_ics)>=.02
        and np.mean(state_deltas)>0 and sum(v>0 for v in state_deltas)>=3
        and edge['edge_ticks']>0 and edge['edge_t']>=2)
    fit={'passed':bool(passed),'settings':SETTINGS,'samples':int(training.sum()),
        'first_sample_us':int(grid.times[training].min()),'last_sample_us':int(grid.times[training].max()),
        'last_label_us':int(grid.labels[1.]['end_us'][training].max()),'model_available_us':AVAILABLE,
        'base_ols_coef':coef.tolist(),'export_max_errors':parity,'prefix_samples_equal':n,
        'mean_ic_gain':float(np.mean(deltas)),'fold_ic_gain':deltas,
        'mean_book_ablation_ic_gain':float(np.mean(state_deltas)),'book_ablation_ic_gain':state_deltas,
        'mean_residual_ic':float(np.mean(residual_ics)),'residual_ic':residual_ics,
        'report':report,'source_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest()
            for p in (HERE/'fit_screen.py',HERE/'observations.npz',HERE/'observer_source.py',ROOT/'tools/signal_lab.py')}}
    assert fit['last_label_us']<AVAILABLE
    (HERE/'models.json').write_text(json.dumps(models,separators=(',',':'))+'\n')
    (HERE/'fit.json').write_text(json.dumps(fit,indent=2)+'\n')
    np.savez_compressed(HERE/'predictions.npz',timestamp_us=grid.times,parent=p,full=values['full'],
                        state_only=values['state_only'],full_residual=predictions[0])
    args=SimpleNamespace(horizons=[1.,5.],grid_ms=100.,latency_ms=5.,quantile=.95,base='')
    (HERE/'signal-screen.md').write_text(lab.render(report,args,{},folds))
    if passed:
        path=HERE/'strategy.py';s=path.read_text()
        assert s.count('    BOOK_MODELS = None\n')==1
        path.write_text(s.replace('    BOOK_MODELS = None\n','    BOOK_MODELS = '+repr(models)+'\n'))
    print(json.dumps({k:fit[k] for k in ('passed','samples','last_label_us','mean_ic_gain',
        'fold_ic_gain','mean_book_ablation_ic_gain','book_ablation_ic_gain','mean_residual_ic','export_max_errors')},indent=2))
    print(lab.render(report,args,{},folds))


if __name__ == '__main__':
    main()
