"""Explicit prefix-only HB25 take models with scalar/array deployment artifacts."""
import ast
import hashlib
import warnings
import numpy as np
from .hb25 import FEATURES, save
from .store import read_json

RECIPE = 'yx-model-v1'
PARAMETERS = ('MODEL','REG','LABEL_H','QUANTILE','BINS','MIN_CELL','SHRINK')


def validate_source(source):
    tree=ast.parse(source)
    node=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='_features')
    assignments=[n for n in node.body if isinstance(n,ast.Assign) and len(n.targets)==1
                 and isinstance(n.targets[0],ast.Attribute) and n.targets[0].attr=='feature_x']
    if len(assignments)!=1 or ast.dump(assignments[0].value)!=ast.dump(ast.Name(id='x',ctx=ast.Load())):
        raise ValueError('Expected a single audited feature-vector capture')
    node.body.remove(assignments[0])
    expected='620bbb2752228f7b03c64c9d2fda6878b9c01de52d7749df03badff790e5e06f'
    if hashlib.sha256(ast.dump(node,include_attributes=False).encode()).hexdigest()!=expected:
        raise ValueError('Model recipe requires unchanged HB25 features')


def fit(fold,cache,directory,strategy):
    from sklearn.linear_model import LogisticRegression,QuantileRegressor,Ridge,HuberRegressor
    from sklearn.exceptions import ConvergenceWarning
    if tuple(strategy.FEATS)!=FEATURES or strategy.COEF2 is not None:
        raise ValueError('Unsupported model feature contract')
    z=np.load(cache/'labels.npz')
    eligible=fold.training_mask(z['information_start'],z['information_end']) & z['label_available']
    ts=z['ts']
    # One first observation per absolute 50ms bin; deterministic, label-independent sampling.
    sample=np.r_[True,np.diff(ts//50000)!=0]
    mask=eligible & sample
    if mask.sum()<200: raise ValueError('At least200 eligible model samples required')
    x=np.load(cache/'features.npy',mmap_mode='r')[mask,1:]
    y=z['y'][mask]
    if not np.isfinite(x).all() or not np.isfinite(y).all(): raise ValueError('Nonfinite model training data')
    center=x.mean(axis=0); scale=np.maximum(x.std(axis=0),1e-6)
    xs=(x-center)/scale
    artifact={'kind':strategy.MODEL,'heads':[]}
    solver=[]
    export_errors=[]
    def export(model):
        coef=np.asarray(model.coef_).reshape(-1)/scale
        intercept=float(np.asarray(model.intercept_).reshape(-1)[0]-coef@center)
        if not np.isfinite(coef).all() or not np.isfinite(intercept): raise ValueError('Nonfinite exported model')
        expected=(model.decision_function(xs) if isinstance(model,LogisticRegression) else model.predict(xs))
        error=float(np.max(abs(x@coef+intercept-expected)))
        if error > 1e-8*(1+float(np.max(abs(expected)))): raise ValueError('Raw-unit export parity failed')
        export_errors.append(error)
        return {'coef':coef.tolist(),'intercept':intercept}
    def solve(model,target,weights=None):
        with warnings.catch_warnings():
            warnings.simplefilter('error',ConvergenceWarning)
            if weights is None: model.fit(xs,target)
            else: model.fit(xs,target,sample_weight=weights)
        solver.append({'class':type(model).__name__,'n_iter':np.asarray(getattr(model,'n_iter_',0)).tolist()})
        return model
    def logistic(target):
        if target.sum()<20 or (~target).sum()<20:
            # Prefix-only constant fallback; no later labels or historical classifier.
            p=float((target.sum()+1)/(len(target)+2))
            solver.append({'class':'constant-logistic','positive':int(target.sum()),'rows':len(target)})
            return dict(coef=[0.]*25,intercept=float(np.log(p/(1-p)))),np.full(len(x),p)
        model=solve(LogisticRegression(C=strategy.REG,solver='lbfgs',max_iter=1000,tol=1e-6),target)
        return export(model),model.predict_proba(xs)[:,1]
    if strategy.MODEL=='historical':
        pass
    elif strategy.MODEL=='logistic':
        probabilities=[];magnitudes=[]
        for sign in (1,-1):
            target=sign*y>strategy.LABEL_H
            head,prob=logistic(target);artifact['heads'].append(head);probabilities.append(prob)
            magnitudes.append([float((sign*y)[target].mean()) if target.any() else strategy.LABEL_H,
                               float((sign*y)[~target].mean()) if (~target).any() else 0.])
        artifact['magnitudes']=magnitudes
        artifact['gates']={str(q):[float(np.quantile(p,q)) for p in probabilities] for q in (.75,.9)}
    elif strategy.MODEL=='quantile':
        for q in (strategy.QUANTILE,1.-strategy.QUANTILE):
            model=solve(QuantileRegressor(quantile=q,alpha=strategy.REG,solver='highs',solver_options={'threads':1}),y)
            artifact['heads'].append(export(model))
    elif strategy.MODEL=='table':
        pred=strategy.INTERCEPT+x@np.asarray(strategy.COEF)
        edges=np.unique(np.quantile(pred,np.linspace(0,1,strategy.BINS+1)[1:-1]))
        indices=np.searchsorted(edges,pred,side='left')
        global_stats=np.array([y.mean(),(y>strategy.LABEL_H).mean(),(-y>strategy.LABEL_H).mean()])
        artifact.update(edges=edges.tolist(),cells=[],counts=[],fallback=[],conditional_distribution=[])
        for index in range(len(edges)+1):
            selected=indices==index; count=int(selected.sum())
            raw=np.array([y[selected].mean(),(y[selected]>strategy.LABEL_H).mean(),(-y[selected]>strategy.LABEL_H).mean()]) if count else global_stats
            weight=count/(count+strategy.SHRINK) if count>=strategy.MIN_CELL else 0.
            artifact['cells'].append((weight*raw+(1-weight)*global_stats).tolist())
            artifact['counts'].append(count);artifact['fallback'].append(weight==0.)
            values=y[selected] if count>=strategy.MIN_CELL else y
            artifact['conditional_distribution'].append(dict(quantiles=np.quantile(values,[.1,.25,.5,.75,.9]).tolist(),
                buy_win_mean=float(values[values>strategy.LABEL_H].mean()) if (values>strategy.LABEL_H).any() else None,
                buy_other_mean=float(values[values<=strategy.LABEL_H].mean()) if (values<=strategy.LABEL_H).any() else None,
                sell_win_mean=float((-values)[-values>strategy.LABEL_H].mean()) if (-values>strategy.LABEL_H).any() else None,
                sell_other_mean=float((-values)[-values<=strategy.LABEL_H].mean()) if (-values<=strategy.LABEL_H).any() else None))
    elif strategy.MODEL=='signmag':
        head,_=logistic(y>0);artifact['heads'].append(head)
        model=solve(Ridge(alpha=strategy.REG),np.log1p(abs(y)))
        artifact['heads'].append(export(model))
        artifact['smearing']=float(np.mean(np.exp(np.log1p(abs(y))-model.predict(xs))))
    else:
        model=(HuberRegressor(epsilon=1.35,alpha=strategy.REG,max_iter=1000,tol=1e-6)
               if strategy.MODEL=='huber' else Ridge(alpha=0. if strategy.MODEL=='ols' else strategy.REG))
        model=solve(model,y)
        if strategy.MODEL=='hetero':
            residual=y-model.predict(xs)
            variance=solve(Ridge(alpha=strategy.REG),np.log(np.maximum(.25,residual**2)))
            weights=1./np.clip(np.exp(variance.predict(xs)),.25,100.)
            model=solve(Ridge(alpha=strategy.REG),y,weights)
            artifact['scale_head']=export(variance)
        artifact['heads'].append(export(model))
    result={'mode':RECIPE,'artifact':artifact,'solver':solver,'export_max_abs_errors':export_errors,
            'parameters':{k:getattr(strategy,k) for k in PARAMETERS},
            'scaler':{'mean':center.tolist(),'scale':scale.tolist(),'export':'absorbed into raw-unit coefficients'},
            'training_rows':int(mask.sum()),'sampling_us':50000,'target_mean_removed':0.,
            'mask_sha256':hashlib.sha256(np.packbits(mask).tobytes()).hexdigest(),
            'first_training_us':int(ts[mask].min()),'last_training_us':int(ts[mask].max()),
            'information_start_us':int(z['information_start'][mask].min()),
            'information_end_us':int(z['information_end'][mask].max()),
            'information_intervals_contained':True,'fold':fold.to_dict(),
            'extraction':read_json(cache/'extraction.json')}
    save(directory/'fit.json',result)
    return result


def apply(strategy,fitted):
    if fitted['mode']!=RECIPE or fitted['artifact']['kind']!=strategy.MODEL:
        raise ValueError('Model artifact mismatch')
    for head in fitted['artifact']['heads']:
        if len(head['coef'])!=25 or not np.isfinite(head['coef']).all() or not np.isfinite(head['intercept']):
            raise ValueError('Invalid model coefficients')
    strategy.MODEL_ARTIFACT=fitted['artifact']
