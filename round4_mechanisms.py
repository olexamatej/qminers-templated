"""Test remaining Round 4 generation mechanisms against the original tape.

Run: uv run python round4_mechanisms.py > /tmp/round4-mechanisms.json
Replays the original tape once; no cached inputs or replacement tapes are used.
All temporal comparisons remain exploratory checks on this one recording.
"""

import json
import math
import random
from pathlib import Path

import numpy as np
import pandas as pd
from numpy.polynomial.legendre import leggauss
from scipy import optimize, signal, special, sparse, stats
from scipy.ndimage import uniform_filter1d
from scipy.optimize import minimize, least_squares
from scipy.special import gammaln, logsumexp
from sklearn.linear_model import LinearRegression, LogisticRegression, PoissonRegressor
from sklearn.metrics import log_loss, r2_score, roc_auc_score

from round4_forensics import find_chains
from round4_statistics import quiet_windows, _positive_fits
from round4_joint_statistics import (
    _without_quiet, _episode_intervals, fresh_quote_lean, load_native_observations,
    self_check as joint_self_check,
)
from simulator.models import MarketOperation, Side



def liquidity_chains(x):
    return find_chains(x.us.to_numpy(), x.Side.to_numpy(), x.Lifespan.eq('G').to_numpy(), 2000)


class RootQueueCapture:
    """Call observe BEFORE native event processing; no matching behavior is changed."""
    def __init__(self, x):
        self.roots = np.array([c[0] for c in liquidity_chains(x)])
        self.features = np.full((len(self.roots), 12), np.nan)
        self.lookup = {int(x.us.iloc[r]): k for k, r in enumerate(self.roots)}

    def observe(self, book, event):
        k = self.lookup.get(event.timestamp_us)
        if k is None:
            return
        side = event.side
        touch = book.best_opposite_order(Side.SELL if side == Side.BUY else Side.BUY)
        if touch is None:
            return
        levels = book._bids if side == Side.BUY else book._asks
        sign = 1 if side == Side.BUY else -1
        for d in range(2, 8):
            level = levels.get(touch.price-sign*d)
            qs = [o.remaining_quantity for o in level.queue if o.remaining_quantity] if level else []
            self.features[k, d-2] = sum(qs)
            self.features[k, d+4] = len(qs)


def rounded_uniform_mass(q, scale):
    return np.maximum(0, np.minimum(q+.5, 1.25*scale)-np.maximum(q-.5, .75*scale))/(.5*scale)


def fit_batch_scales(x, chains):
    q, sign, price = x.Volume.to_numpy(), np.where(x.Side.eq('B'), 1, -1), x.Price.to_numpy()
    lo = np.array([(q[c].max()-.5)/1.25 for c in chains])
    hi = np.array([(q[c].min()+.5)/.75 for c in chains])
    clean = (lo < hi) & np.array([len(c)>=3 and np.all(-sign[c[0]]*np.diff(price[c])>0) for c in chains])
    ids = np.flatnonzero(clean)
    nodes, weights = leggauss(32)
    scale = lo[ids, None]+(nodes+1)/2*(hi-lo)[ids, None]
    base = np.log((hi-lo)[ids, None]/2*weights)
    for j, ci in enumerate(ids):
        base[j] += np.log(np.maximum(rounded_uniform_mass(q[chains[ci], None], scale[j]), 1e-300)).sum(axis=0)
    lg = np.log(scale)
    train = x.Time.iloc[[chains[i][0] for i in ids]].to_numpy() < 3000
    def density(par, k):
        logits = np.r_[0, par[:k-1]]
        mu, sigma = par[k-1:2*k-1], np.exp(par[2*k-1:])
        comp = logsumexp(base[None]+stats.norm.logpdf(lg[None], mu[:, None, None], sigma[:, None, None])-lg[None], axis=2)
        return logsumexp((logits-logsumexp(logits))[:, None]+comp, axis=0)
    result = {'selected_chains': int(clean.sum()), 'selection': 'n>=3, strictly outward, jitter feasible', 'fits': {}}
    components = None
    for k in [1, 2]:
        initial = np.r_[np.zeros(k-1), np.linspace(np.log(46), np.log(215), k), np.full(k, np.log(.25))]
        loss = lambda par: -density(par, k)[train].mean()
        fit = minimize(loss, initial, method='Nelder-Mead', options={'maxiter': 1200, 'xatol': 1e-6})
        assert fit.success, fit.message
        par = fit.x
        weights = np.exp(np.r_[0, par[:k-1]]-logsumexp(np.r_[0, par[:k-1]]))
        result['fits'][str(k)] = {'weights': weights.tolist(), 'scale_medians': np.exp(par[k-1:2*k-1]).tolist(), 'scale_log_sd': np.exp(par[2*k-1:]).tolist(), 'train_nll_per_chain': float(loss(par)), 'second_half_nll_per_chain': float(-density(par,k)[~train].mean())}
        if k == 2:
            components = list(zip(np.exp(par[1:3]), np.exp(par[3:])))
            fixed = np.r_[par[0], np.log(45), np.log(215), np.log(.2), np.log(.25)]
            result['fixed_45_215_sd_0p2_0p25'] = {'train_nll': float(-density(fixed,2)[train].mean()), 'second_nll': float(-density(fixed,2)[~train].mean())}
            second = minimize(lambda p:-density(p,2)[~train].mean(), par, method='Nelder-Mead', options={'maxiter':1200,'xatol':1e-6})
            assert second.success, second.message
            result['second_half_refit'] = {'medians':np.exp(second.x[1:3]).tolist(), 'log_sd':np.exp(second.x[3:]).tolist(), 'nll_per_chain':float(second.fun)}
    result['fixed_scale_coverage'] = {str(pair):float(np.mean(np.any([(lo[lo<=hi]<=scale)&(hi[lo<=hi]>=scale) for scale in pair],axis=0))) for pair in [(45,215),(50,200)]}
    result['jitter_feasible_fraction_all_chains'] = float((lo<=hi).mean())
    result['scale_grid_compatibility'] = {str(step): float(np.mean(np.ceil(lo[lo<=hi]/step)*step<=hi[lo<=hi])) for step in [1,5,10,25,50,100]}
    return result, components


def remaining_mixture(x, chain_mask, components):
    q, time, g = x.Volume.to_numpy(), x.Time.to_numpy(), x.Lifespan.eq('G').to_numpy()
    model = stats.lognorm(1.79906, scale=14.2759)
    tailp = model.cdf(20.5)+model.sf(599.5)
    cap, result = 2000, {}
    bins = np.arange(1, cap+1)
    bg = model.cdf(bins+.5)-model.cdf(bins-.5)
    bg[0], bg[-1] = model.cdf(1.5), model.sf(cap-.5)
    nodes, weights = leggauss(64)
    u, w = .75+(nodes+1)*.25, weights/2
    masses = [bg]
    for med, sigma in components:
        upper = stats.norm.cdf((np.log(bins[:,None]+.5)-np.log(u)-np.log(med))/sigma)@w
        lower = stats.norm.cdf((np.log(bins[:,None]-.5)-np.log(u)-np.log(med))/sigma)@w
        mass = upper-lower
        mass[0], mass[-1] = upper[0], 1-lower[-1]
        masses.append(mass)
    spike = np.zeros(cap)
    spike[14] = 1
    P = np.stack(masses+[spike], axis=1)
    assert np.allclose(P.sum(axis=0), 1)
    for label, selection in [('all', np.ones(len(x),bool)), ('first', time<3000), ('second', time>=3000), ('all_free_background',np.ones(len(x),bool))]:
        selected = g & selection
        N = (selected & ((q<=20)|(q>=600))).sum()/tailp
        h = np.bincount(np.minimum(q[selected & ~chain_mask],cap).astype(int), minlength=cap+1)[1:]
        def loss(a):
            pred = P@(a*1000 if label=='all_free_background' else np.r_[N,a*1000])
            return np.sum(pred-h*np.log(np.maximum(pred,1e-300)))
        initial = [N/1000,12,20,.6] if label=='all_free_background' else [6,10,.3]
        fit = minimize(loss,initial,bounds=[(0,None)]*len(initial),method='Nelder-Mead',options={'maxiter':3000})
        assert fit.success, fit.message
        amplitudes = fit.x*1000 if label=='all_free_background' else np.r_[N,fit.x*1000]
        pred = P@amplitudes
        baseline = bg*len(x[selected & ~chain_mask])
        result[label] = {'remaining_orders': int(h.sum()), 'fitted_counts_bg_low_high_q15': amplitudes.tolist(), 'cdf_D': float(np.max(abs(h.cumsum()/h.sum()-pred.cumsum()/pred.sum()))), 'pure_background_cdf_D': float(np.max(abs(h.cumsum()/h.sum()-bg.cumsum()))), 'poisson_deviance': float(2*np.sum(np.where(h>0,h*np.log(np.maximum(h,1)/pred)-(h-pred),pred))), 'log_mass_gain_per_order_over_background': float(h@np.log((pred/pred.sum())/(baseline/baseline.sum()))/h.sum())}
    return result


def liquidity_mechanisms(x, replay, root_levels=None):
    """All inputs come from original tape and native simulator; no scratch dependency."""
    q, t, us, price = (x[c].to_numpy() for c in ['Volume','Time','us','Price'])
    sign = np.where(x.Side.eq('B'),1,-1)
    g = x.Lifespan.eq('G').to_numpy()
    f, samples = replay['inserts'], replay['samples']
    assert len(f)==len(x)
    chains = liquidity_chains(x)
    strict = find_chains(us,x.Side.to_numpy(),g,2000,price)
    mask = np.zeros(len(x),bool)
    for c in chains: mask[c] = True
    roots = np.array([c[0] for c in chains])
    rt, rs = t[roots], sign[roots]
    bm = np.array([q[c].mean() for c in chains])
    low = bm<100
    dep = sign*(np.where(sign>0,f[:,0],f[:,1])-price)
    model = stats.lognorm(1.79906,scale=14.2759)
    tailp = model.cdf(20.5)+model.sf(599.5)
    N = (g&((q<=20)|(q>=600))).sum()/tailp
    result = {'chains': {'exact_outward_orders': sum(map(len,strict)), 'same_side_2ms_orders': int(mask.sum()), 'same_side_2ms_chains': len(chains), 'length_counts': pd.Series(list(map(len,chains))).value_counts().sort_index().to_dict(), 'price_step_counts': pd.Series(np.concatenate([-sign[c[0]]*np.diff(price[c]) for c in chains])).value_counts().to_dict()}, 'remaining_excess': float((g&~mask).sum()-N), 'residual_by_depth': {}}
    for d in range(-1,10):
        sel = g&~mask&(dep==d)
        result['residual_by_depth'][str(d)] = {'n': int(sel.sum()), 'tail_calibrated_excess': float(sel.sum()-(sel&((q<=20)|(q>=600))).sum()/tailp)}
    result['adjacent_delay_negative_controls'] = {str(delay):sum(len(c)-1 for c in find_chains(us,x.Side.to_numpy(),g,delay)) for delay in [1900,1998,1999,2000,2001,2002,2100]}
    result['hierarchical_scales'], components = fit_batch_scales(x,chains)
    result['remaining_mixture'] = remaining_mixture(x,mask,components)
    ordinary = x.loc[~g&~x.meta]
    far = ordinary.groupby((ordinary.Time//10).astype(int)).touchdist.agg(lambda v:(v>=2).mean())
    starts, ends, _ = quiet_windows(x)
    allowed = np.ones(600,bool)
    for s,e in zip(starts,ends): allowed &= ~((np.arange(600)*10<e+10)&((np.arange(600)+1)*10>s-1))
    block = (rt//10).astype(int)
    pf = far.reindex(block).to_numpy()
    result['regimes'] = {}
    for name, selection in [('calm',pf<.3),('turbulent',pf>.6),('intermediate',(pf>=.3)&(pf<=.6))]:
        m = selection&allowed[block]
        result['regimes'][name] = {'chains':int(m.sum()), 'low_mode_fraction':float(low[m].mean()), 'qmean_quantiles':np.quantile(bm[m],[.1,.5,.9]).tolist()}
    result['length_law_checks'] = {}
    lengths = np.array(list(map(len,chains)))
    for name,mode in [('all',np.ones(len(rt),bool)),('low',low),('high',~low)]:
        vals = np.minimum(lengths[mode],6)
        stop = np.sum(vals<6)
        pstop = stop/(np.sum(vals-2)+stop)
        predicted = np.r_[pstop*(1-pstop)**np.arange(4),(1-pstop)**4]
        empirical = np.bincount(vals,minlength=7)[2:7]/len(vals)
        result['length_law_checks'][name] = {'stop_probability':float(pstop),'cdf_D':float(np.max(abs(empirical.cumsum()-predicted.cumsum()))),'chains_above_six':int(np.sum(lengths[mode]>6)),'probability_length_two':float(np.mean(lengths[mode]==2))}
    result['mode_lag_agreement'] = {str(k):float(np.mean(low[k:]==low[:-k])) for k in [1,2,5,10,100]}
    result['lagged_scale_prediction'] = {}
    completion=pd.Series([t[c[-1]] for c in chains])
    for k in [1,3,5,10]:
        pred = pd.Series(bm).shift().rolling(k,min_periods=k).median().to_numpy()
        known=completion.shift().rolling(k,min_periods=k).max().to_numpy()<rt
        valid = (rt>=3000)&np.isfinite(pred)&known
        result['lagged_scale_prediction'][str(k)] = float(r2_score(np.log(bm[valid]),np.log(pred[valid])))
    ratio = bm/np.where(low,50,200)
    train, test = rt<3000, rt>=3000
    result['timecycle_log_multiplier_r2'] = {}
    for period in [60,100,150,200,300,500,600,900,1000,1200,1500,2000,3000,6000]:
        X = np.c_[np.sin(2*np.pi*rt/period),np.cos(2*np.pi*rt/period)]
        reg = LinearRegression().fit(X[train],np.log(ratio[train]))
        result['timecycle_log_multiplier_r2'][str(period)] = float(r2_score(np.log(ratio[test]),reg.predict(X[test])))
    stm = samples[:,0]
    mid = samples[:,1:3].mean(axis=1)
    vol = np.sqrt(pd.Series(np.diff(mid,prepend=np.nan)**2).rolling(200,min_periods=1).mean().to_numpy()/.05)
    result['hazards_50ms'] = {}
    for side in [-1,1]:
        tr = rt[rs==side]
        idx = np.searchsorted(tr,stm,side='right')
        yy = np.searchsorted(tr,stm+.05,side='right')>idx
        age = stm-tr[np.maximum(idx-1,0)]
        age[idx==0] = stm[idx==0]
        touchcol, depthcol = (3,5) if side>0 else (4,6)
        X = pd.DataFrame({'logtouch':np.log1p(samples[:,touchcol]),'logdepth':np.log1p(samples[:,depthcol]),'spread':samples[:,2]-samples[:,1],'logage':np.log1p(age),'logvol':np.log1p(vol)})
        valid = np.isfinite(X).all(axis=1).to_numpy()&(stm>10)
        trn,tst = valid&(stm<3000),valid&(stm>=3000)
        out = {'baseline_logloss':float(log_loss(yy[tst],np.full(tst.sum(),yy[trn].mean())))}
        for names in [['logtouch','logdepth','spread'],['logage'],['logvol'],list(X)]:
            fit = LogisticRegression(max_iter=1000).fit(X.loc[trn,names],yy[trn])
            pred = fit.predict_proba(X.loc[tst,names])[:,1]
            out['+'.join(names)] = {'second_logloss':float(log_loss(yy[tst],pred)), 'second_auc':float(roc_auc_score(yy[tst],pred)), 'coefficients':fit.coef_[0].tolist(),'intercept':float(fit.intercept_[0])}
        result['hazards_50ms'][str(side)] = out
    if root_levels is not None:
        levels = np.asarray(root_levels)[:,:6]
        assert levels.shape==(len(chains),6)
        chosen = np.zeros_like(levels,dtype=bool)
        for i,c in enumerate(chains):
            d = dep[c[0]]-sign[c[0]]*(price[c]-price[c[0]])
            valid = (d>=2)&(d<=7)
            chosen[i,d[valid].astype(int)-2] = True
        valid = np.isfinite(levels).all(axis=1)
        result['before_batch_queues'] = {}
        for name,mode in [('all',np.ones(len(rt),bool)),('low',low),('high',~low)]:
            trn,tst = valid&mode&train,valid&mode&test
            threshold = min([0,1,10,25,50,75,100,150,200,250,300,400,500,750,1000],key=lambda v:np.mean((levels[trn]<v)!=chosen[trn]))
            result['before_batch_queues'][name] = {'fitted_threshold':threshold,'second_selection_error':float(np.mean((levels[tst]<threshold)!=chosen[tst])),'second_majority_error':float(min(chosen[tst].mean(),1-chosen[tst].mean())), 'selected_empty_fraction_by_depth': [float(np.mean(levels[valid&mode&chosen[:,d],d]==0)) for d in range(6)], 'skipped_empty_fraction_by_depth':[float(np.mean(levels[valid&mode&~chosen[:,d],d]==0)) for d in range(6)]}
            X = np.c_[np.log1p(levels.sum(axis=1)),np.log1p(levels.min(axis=1)),(levels==0).sum(axis=1)]
            reg = LinearRegression().fit(X[trn],np.log(bm[trn]))
            result['before_batch_queues'][name]['second_log_scale_r2'] = float(r2_score(np.log(bm[tst]),reg.predict(X[tst])))
            if name in ['low','high']:
                T = 100 if name=='low' else 400
                deficit = np.maximum(T-levels,0).mean(axis=1)/T
                past = np.clip(np.searchsorted(stm,rt,side='left')-1,0,len(stm)-1)
                result['before_batch_queues'][name]['base_times_one_plus_term'] = {}
                for label,terms in [('deficit',deficit[:,None]),('volatility',vol[past,None]),('both',np.c_[deficit,vol[past]])]:
                    def predict(par):return par[0]+np.log1p(terms@par[1:])
                    finite = np.isfinite(terms).all(axis=1)
                    fit = least_squares(lambda par:predict(par)[trn&finite]-np.log(bm[trn&finite]),np.r_[np.log(50 if name=='low' else 200),np.full(terms.shape[1],.01)],bounds=(np.r_[0,np.zeros(terms.shape[1])],np.r_[10,np.full(terms.shape[1],10)]))
                    result['before_batch_queues'][name]['base_times_one_plus_term'][label] = {'base':float(np.exp(fit.x[0])),'coefficients':fit.x[1:].tolist(),'second_log_scale_r2':float(r2_score(np.log(bm[tst&finite]),predict(fit.x)[tst&finite]))}
    return json.loads(json.dumps(result,default=lambda v:v.item() if isinstance(v,np.generic) else v))


def _liquidity_self_check():
    assert np.isclose(rounded_uniform_mass(np.arange(1,100),50).sum(),1)
    assert rounded_uniform_mass(10,50)==0
    assert np.isclose(rounded_uniform_mass(50,50),.04)
    fake = pd.DataFrame({'us':[0,500,2000,4000], 'Side':['B','A','B','B'],'Lifespan':['G']*4})
    assert liquidity_chains(fake)==[[0,2,3]]


_CANCEL_AGE_EDGES=np.array([.05,.1,.2,.4,.8,1.6,3.2,6.4])


def _cancel_category(a,edges):
    out=np.searchsorted(edges,np.nan_to_num(a,nan=np.inf),side='right')
    out[~np.isfinite(a)]=len(edges)+1
    return out


def _cancel_intervals(x,r,width=.05,stride=10,seed=None):
    # Deterministic systematic order sample; exact terminal censoring and exposure.
    sample=(np.arange(len(x))%stride==0) if seed is None else np.random.default_rng(seed).random(len(x))<1/stride
    pick=np.flatnonzero(x.Lifespan.eq('G').to_numpy()&sample)
    birth=x.Time.to_numpy()[pick]; observed=x.life.to_numpy()[pick]
    terminal=float(r['event_states'][-1,0]); life=np.where(np.isfinite(observed),observed,terminal-birth)
    width_us=int(round(width*1e6));life_us=np.rint(life*1e6).astype(np.int64)
    n=(life_us+width_us-1)//width_us;order=np.repeat(np.arange(len(pick)),n)
    start=np.repeat(np.cumsum(n)-n,n);age_us=(np.arange(n.sum())-start)*width_us;age=age_us/1e6
    duration=np.minimum(width_us,life_us[order]-age_us)/1e6
    assert np.all(duration>0) and np.allclose(np.bincount(order,weights=duration),life)
    event=(age_us+width_us>=life_us[order])&np.isfinite(observed[order])
    assert np.array_equal(np.bincount(order,weights=event),np.isfinite(observed).astype(int))
    t_us=np.rint(birth[order]*1e6).astype(np.int64)+age_us;t=t_us/1e6
    j=pick[order];sign=np.where(x.Side.to_numpy()[j]=='B',1,-1)
    state=r['event_states'];state_us=np.rint(state[:,0]*1e6).astype(np.int64)
    si=np.searchsorted(state_us,t_us,side='left')-1
    mid=np.full(len(t),np.nan); spread=mid.copy(); valid=si>=0
    mid[valid]=state[si[valid],1:].mean(axis=1);spread[valid]=state[si[valid],2]-state[si[valid],1]
    quotes=r['inserts'][j,:2]; bmid=quotes.mean(axis=1)
    depth=(mid-x.Price.to_numpy()[j])*sign; bdepth=(bmid-x.Price.to_numpy()[j])*sign
    first=r['first_fill'][j]; full=r['full_fill'][j]
    status=np.where(np.isfinite(full)&(full<t),2,np.where(np.isfinite(first)&(first<t),1,0))
    since=np.where(status>0,t-first,np.nan)
    columns={'age':_cancel_category(age,_CANCEL_AGE_EDGES),'side':(sign==1).astype(int),
      'size':_cancel_category(x.Volume.to_numpy()[j],[20.5,599.5]),
      'birth_depth':_cancel_category(bdepth,[0,1,2,4,8]),
      'birth_queue':_cancel_category(r['inserts'][j,4],[100,500,1500]),
      'birth_spread':_cancel_category(quotes[:,1]-quotes[:,0],[1.5,2.5,3.5]),
      'current_depth':_cancel_category(depth,[0,1,2,4,8]),
      'current_spread':_cancel_category(spread,[1.5,2.5,3.5]),
      'displacement':_cancel_category((mid-bmid)*sign,[-4,-2,-1,0,1,2,4]),
      'fill':status,'since_fill':_cancel_category(since,[.05,.15,.5]),
      'clock50ms':((t% .05)/.01).astype(int).clip(0,4)}
    columns['age_fill']=columns['age']*3+status
    columns['age_depth']=columns['age']*7+np.minimum(columns['current_depth'],6)
    return dict(columns=columns,duration=duration,event=event,order=order,birth=birth[order],pick=pick,
                age=age,life=life,observed=observed,width=width,
                before_split=t_us+np.minimum(width_us,life_us[order]-age_us)<=3_000_000_000)


def _cancel_design(columns,names):
    sizes=[int(columns[name].max())+1 for name in names]; offsets=np.cumsum([0]+sizes[:-1])
    rows=np.repeat(np.arange(len(next(iter(columns.values())))),len(names))
    cols=np.column_stack([columns[name]+o for name,o in zip(names,offsets)]).ravel()
    return sparse.csr_matrix((np.ones(len(rows)),(rows,cols)),shape=(len(rows)//len(names),sum(sizes)))


def _cancel_fit_hazard(X,dt,event,mask):
    a=X[mask]; duration=dt[mask]; y=event[mask].astype(float)
    def objective(theta):
        eta=a@theta; rate=np.exp(np.clip(eta,-20,20)); expected=duration*rate
        return (expected.sum()-y@eta+.5*np.sum(theta**2))/len(y),np.asarray(a.T@(expected-y)+theta)/len(y)
    fit=optimize.minimize(objective,np.zeros(X.shape[1]),jac=True,method='L-BFGS-B',options={'maxiter':400,'ftol':1e-9,'gtol':2e-6})
    assert fit.success,fit.message
    return np.exp(np.clip(X@fit.x,-20,20)),fit.x


def _cancel_evaluate(data,rate,mask):
    dt,y=data['duration'][mask],data['event'][mask]; p=-np.expm1(-rate[mask]*data.get('width',.05))
    likelihood=np.sum(dt*rate[mask]-y*np.log(rate[mask]))
    order=data['order'][mask]; H=np.bincount(order,weights=dt*rate[mask],minlength=len(data['pick']))
    present=np.bincount(order,minlength=len(data['pick']))>0; complete=present&np.isfinite(data['observed'])
    u=-np.expm1(-H[complete]); cells=[]
    observable=y|(dt>=data.get('width',.05)-1e-10);p=p[observable];q=y[observable]
    for lo,hi in zip([0,.05,.1,.2,.3,.5],[.05,.1,.2,.3,.5,1.01]):
        z=(p>=lo)&(p<hi)
        if z.any():cells.append({'predicted_mean':float(p[z].mean()),'observed':float(q[z].mean()),'n':int(z.sum())})
    return {'orders':int(present.sum()),'intervals':int(mask.sum()),'events':int(y.sum()),
      'nll_per_order':float(likelihood/present.sum()),'brier_interval':float(np.mean((p-q)**2)),
      'rescaling_uniform_D':float(stats.kstest(u,'uniform').statistic),
      'rescaling_quantiles':np.quantile(u,[.1,.25,.5,.75,.9,.99]).tolist(),'risk_calibration':cells}


def _cancel_hazard_laws(x,r):
    d=_cancel_intervals(x,r);train=d['birth']<3000;out={}
    names=['age']; birth=['side','size','birth_depth','birth_queue','birth_spread']
    state=['current_depth','current_spread','displacement','fill','since_fill','age_fill','age_depth']
    for label,features in [('age',names),('birth',names+birth),('state',names+birth+state),('clock',names+birth+state+['clock50ms'])]:
        X=_cancel_design(d['columns'],features)
        rate,theta=_cancel_fit_hazard(X,d['duration'],d['event'],train&d['before_split'])
        out[label]={'features':features,'first_to_second':_cancel_evaluate(d,rate,~train)}
        for group,z in [('small',x.Volume.to_numpy()[d['pick']][d['order']]<=20),('middle',(x.Volume.to_numpy()[d['pick']][d['order']]>20)&(x.Volume.to_numpy()[d['pick']][d['order']]<600)),('large',x.Volume.to_numpy()[d['pick']][d['order']]>=600)]:
            out[label]['first_to_second_'+group]=_cancel_evaluate(d,rate,(~train)&z)
        if label!='clock':
            back,_=_cancel_fit_hazard(X,d['duration'],d['event'],~train)
            out[label]['second_to_first']=_cancel_evaluate(d,back,train)
        if label=='state':out[label]['coefficients']=theta.tolist()
    out['sampling']={'stride':10,'width_seconds':.05,'orders':len(d['pick']),
      'terminal_censored':int(np.isnan(d['observed']).sum()),'missing_birth_quotes':int((d['columns']['birth_depth']==6).sum()),
      'missing_current_quotes':int((d['columns']['current_depth']==6).sum())}
    return out


def _cancel_postfill(x,r):
    result={}; limit=x.Lifespan.eq('G').to_numpy(); t=x.Time.to_numpy(); life=x.life.to_numpy()
    ordinary=limit&((x.Volume<=20)|(x.Volume>=600)).to_numpy()
    for label,selection in [('all_G',limit),('ordinary',ordinary)]:
        mask=selection&np.isfinite(r['full_fill'])&np.isfinite(life)
        z=t[mask]+life[mask]-r['full_fill'][mask]; early=t[mask]<3000
        assert np.all(z>0)
        fit={}
        for name,dist in [('lognormal',stats.lognorm),('gamma',stats.gamma),('weibull',stats.weibull_min),('exponential',stats.expon),('loglogistic',stats.fisk)]:
            parameters=dist.fit(z[early],floc=0)
            fit[name]={'parameters':list(map(float,parameters)),'second_half_mean_logpdf':float(dist.logpdf(z[~early],*parameters).mean()),'second_half_D':float(stats.kstest(z[~early],dist.cdf,args=parameters).statistic)}
        us=np.rint(z*1e6).astype(int)
        result[label]={'n':len(z),'quantiles':np.quantile(z,[0,.01,.1,.5,.9,.99,1]).tolist(),'fits_early_to_late':fit,
         'residue_zero_fraction':{str(grid):float((us%grid==0).mean()) for grid in [10,100,1000,5000,50000]},
         'within5us_of_constants':{str(c):int((np.abs(us-c)<=5).sum()) for c in [1000,5000,10000,50000,100000,200000,500000]},
         'most_frequent_exact_delay_us':pd.Series(us).value_counts().head(5).to_dict()}
        age=r['full_fill'][mask]-t[mask];by_age=[]
        for lower,upper in zip([0,.05,.1,.2,.4,.8,1.6],[.05,.1,.2,.4,.8,1.6,np.inf]):
            values=z[(age>=lower)&(age<upper)]
            by_age.append({'lower_age':lower,'upper_age':upper if np.isfinite(upper) else None,'n':len(values),'residual_p10_p50_p90':np.quantile(values,[.1,.5,.9]).tolist()})
        result[label]['by_full_fill_age']=by_age
        result[label]['age_residual_spearman']=float(stats.spearmanr(age,z).statistic)
    return result


def _cancel_barriers(x,r):
    limit=x.Lifespan.eq('G').to_numpy();ordinary=limit&((x.Volume<=20)|(x.Volume>=600)).to_numpy()
    selection=np.flatnonzero(ordinary&x.life.notna().to_numpy()&(np.arange(len(x))%83==0))
    state=r['event_states'];times=state[:,0].copy();mids=state[:,1:].mean(axis=1);features=r['inserts']
    rows=[]; labels=[f'{direction}{k}' for direction in ['signed_plus_','signed_minus_','absolute_'] for k in [1,2,4,8]]
    for j in selection:
        birth=x.Time.iloc[j];end=birth+x.life.iloc[j];sign=1 if x.Side.iloc[j]=='B' else -1
        bmid=np.mean(features[j,:2]);lo=np.searchsorted(times,birth,side='left');hi=np.searchsorted(times,end,side='left')
        if not np.isfinite(bmid):continue
        path=(mids[lo:hi]-bmid)*sign;stamp=times[lo:hi]
        row=[]
        for direction in [1,-1,0]:
            values=path*direction if direction else np.abs(path)
            for k in [1,2,4,8]:
                crosses=np.flatnonzero(values>=k);row.append(end-stamp[crosses[0]] if len(crosses) else np.nan)
        rows.append(row)
    array=np.asarray(rows);out={}
    for k,label in enumerate(labels):
        a=array[:,k];good=np.isfinite(a)
        out[label]={'n':len(a),'crossed_fraction':float(good.mean()),'cancel_within5ms_of_firstcross_all_orders':float((a<=.005).mean()),
          'cancel_within50ms_of_firstcross_all_orders':float((a<=.05).mean()),'cross_to_cancel_quantiles':np.quantile(a[good],[.1,.5,.9]).tolist() if good.any() else []}
    return out


def _cancel_clocks(x,r):
    c=r['cancels'][:,1];us=np.rint(c*1e6).astype(np.int64);gap=np.diff(us)
    out={'cancel_gaps_us_quantiles':np.quantile(gap,[0,.01,.1,.5,.9,.99]).tolist(),
         'fraction_gap_at_most_1us':float((gap<=1).mean()),'fraction_gap_at_most_10us':float((gap<=10).mean())}
    residues={}
    # A ten-second time envelope retains slow intensity shifts in phase diagnostics.
    for width in [1000,5000,10000,50000,100000,1000000]:
        phase=(us%width)/(width); hist=np.bincount(((us%width)*20//width),minlength=20)
        residues[str(width)]={'phase_bin_max_min_ratio':float(hist.max()/hist.min()),'phase_bin_counts':hist.tolist(),
          'circular_resultant':float(np.abs(np.exp(2j*np.pi*phase).mean()))}
    out['phase_tests']=residues
    return out


def _cancel_sensitivity(x,r):
    out={}; birth=['age','side','size','birth_depth','birth_queue','birth_spread']
    models={'birth':birth,'book':birth+['current_depth','current_spread','displacement'],
      'fill':birth+['fill','since_fill'],'simple':birth+['current_depth','fill'],
      'state':birth+['current_depth','current_spread','displacement','fill','since_fill','age_fill','age_depth']}
    for width,seed,labels in [(.05,None,['birth','book','fill','simple']),(.025,193478,['birth','simple','state'])]:
        d=_cancel_intervals(x,r,width=width,stride=10 if seed is None else 20,seed=seed)
        train=d['birth']<3000; result={}; rates={}
        for label in labels:
            X=_cancel_design(d['columns'],models[label])
            rate,theta=_cancel_fit_hazard(X,d['duration'],d['event'],train&d['before_split'])
            result[label]=_cancel_evaluate(d,rate,~train);rates[label]=rate
            if label=='simple':
                result[label]['features']=models[label];result[label]['coefficients']=theta.tolist()
                result[label]['category_sizes']=[int(d['columns'][name].max())+1 for name in models[label]]
        b=(d['birth']//100).astype(int); counts=np.bincount((x.Time.to_numpy()[d['pick']]//100).astype(int),minlength=60)
        result['block_bootstrap_gain_vs_birth']={}
        rng=np.random.default_rng(8483); weights=rng.multinomial(30,np.full(30,1/30),size=2000)
        for label in labels[1:]:
            gain=d['duration']*(rates['birth']-rates[label])-d['event']*np.log(rates['birth']/rates[label])
            sums=np.bincount(b[~train],weights=gain[~train],minlength=60)[30:]
            boot=weights@sums/(weights@counts[30:])
            result['block_bootstrap_gain_vs_birth'][label]={'nats_per_order':float(sums.sum()/counts[30:].sum()),'CI95':np.quantile(boot,[.025,.975]).tolist(),'block_seconds':100}
        out[str(width)]={'seed':seed,'n_orders':len(d['pick']),'models':result}
    return out


def _cancel_waves(x,r,ordinary=False):
    mask=x.Lifespan.eq('G')&x.life.notna()
    if ordinary:mask&=x.Volume.le(20)|x.Volume.ge(600)
    y=x.loc[mask];birth=y.Time.to_numpy();life=y.life.to_numpy()
    bd=(r['inserts'][mask,:2].mean(axis=1)-y.Price.to_numpy())*np.where(y.Side.eq('B'),1,-1)
    group=pd.MultiIndex.from_arrays([(birth//1).astype(int),y.Side,_cancel_category(bd,[0,1,2,4,8]),_cancel_category(y.Volume.to_numpy(),[20.5,599.5])]).factorize()[0]
    base=np.argsort(group,kind='stable');rng=np.random.default_rng(99187)
    def measure(cancel):
        out={}
        for w in [.01,.1,1]:
            cancel=cancel[(cancel>=0)&(cancel<6000)]
            count=np.bincount((cancel/w).astype(int),minlength=int(6000/w))
            out[str(w)]={'fano':float(count.var()/count.mean()),'p99':float(np.quantile(count,.99)),'max':int(count.max())}
        return out
    observed=measure(birth+life);permutations=[]
    for _ in range(10):
        shuffled=life.copy();shuffled[base]=life[np.lexsort((rng.random(len(life)),group))]
        permutations.append(measure(birth+shuffled))
    return {'observed':observed,'within_1s_birth_side_depth_size_lifetime_permutations':permutations}


def cancellation_mechanisms(x,replay):
    """Native cancellation diagnostics; all fits use start-of-interval information.

    Exact event exposures retain terminal right censoring. First/last halves are
    in-memory temporal-transfer evaluations; no alternative market tape is made.
    Predictive associations do not identify causal cancellation triggers.
    """
    assert len(x)==len(replay['inserts'])==len(replay['first_fill'])
    result={name:function(x,replay) for name,function in [
        ('hazard_laws',_cancel_hazard_laws),('postfill',_cancel_postfill),('barriers',_cancel_barriers),
        ('clocks',_cancel_clocks),('sensitivity',_cancel_sensitivity)]}
    result['waves']={'all_G':_cancel_waves(x,replay),'ordinary':_cancel_waves(x,replay,ordinary=True)}
    result['scope']={'all_G':int(x.Lifespan.eq('G').sum()),
      'observed_G_cancels':int((x.Lifespan.eq('G')&x.life.notna()).sum()),
      'terminal_G_censored':int((x.Lifespan.eq('G')&x.life.isna()).sum()),
      'hazard_sample':'G orders whose zero-based insertion index is divisible by 10; includes every size/ladder component',
      'sensitivity_sample':'independent seed193478 Bernoulli 5% of insertion indices, restricted to G',
      'barrier_sample':'ordinary G (quantity<=20 or>=600), observed cancel, insertion index divisible by83, finite native birth mid',
      'state_observation':'native post-event bid/ask immediately before each interval start; missing sides retained as a category',
      'hazard_training_cutoff':'Forward hazard fits use only intervals ending by 3000s; later birth cohorts are scored. Reverse fits score complete earlier birth cohorts.',
      'category_rule':'np.searchsorted(edges,value,side=right): edges are lower boundaries; nonfinite has a separate final category',
      'hazard_law':'piecewise-exponential: lambda=exp(sum categorical coefficients), exact observed/censored exposure; rate held across25/50ms',
      'causal_limit':'predictive transfer does not distinguish causal state triggers from latent pre-drawn timer marks or tape conversion'}
    json.dumps(result,allow_nan=False)
    return result


def passive_proxies(frame, width=.2):
    x = frame[frame.Lifespan.eq('G') & frame.Volume.le(20)].copy()
    x['depth'] = np.where(x.Side.eq('B'), x.bid-x.Price, x.Price-x.ask)
    x['bin'] = np.floor(x.us/(width*1e6)).astype(int)
    x['split'] = np.arange(len(x)) % 2
    index = np.arange(round(6000/width))
    pooled = x.groupby(['bin', 'Side']).depth.agg(['mean', 'count'])
    mean, count = pooled['mean'].unstack(), pooled['count'].unstack()
    lean = (mean.A-mean.B).where((count.A >= 3) & (count.B >= 3)).reindex(index).to_numpy()
    split = x.groupby(['bin', 'Side', 'split']).depth.mean().unstack(['Side', 'split']).reindex(columns=pd.MultiIndex.from_product([['A','B'],[0,1]]))
    a = (split['A'][0]-split['B'][0]).reindex(index).to_numpy()
    b = (split['A'][1]-split['B'][1]).reindex(index).to_numpy()
    return (index+1)*width, lean, a, b


def state_fraction(frame):
    f = frame[frame.Lifespan.eq('F') & ~frame.meta]
    count = np.histogram(f.Time, np.arange(6001))[0]
    deep = np.histogram(f.Time[f.touchdist >= 2], np.arange(6001))[0]
    fraction = uniform_filter1d(deep.astype(float), 5)/np.maximum(uniform_filter1d(count.astype(float), 5), 1)
    return fraction, np.column_stack([deep, count-deep])


def covariance_models(time, a, b, clean, regime, replicates=128):
    lags = np.array([0, 1, 2, 3, 5, 10, 15, 25, 35, 50, 75, 100])
    models = {
        'ou': (lambda h, a, tau: a*np.exp(-h/tau), [3, 2], ([0, .01], [100, 100])),
        'positive_two_ou': (lambda h, a, t, b, u: a*np.exp(-h/t)+b*np.exp(-h/u), [1,.2,2,3], ([0,.01,0,.01],[100,100,100,100])),
        'velocity_underdamped': (lambda h,a,g,w:a*np.exp(-g*h)*(np.cos(w*h)-g/w*np.sin(w*h)), [3,.3,.1], ([0,.001,.001],[100,20,20])),
        'velocity_overdamped': (lambda h,a,t,d:a*((t+d)*np.exp(-h/t)-t*np.exp(-h/(t+d)))/d, [3,2,15], ([0,.01,.01],[100,100,200])),
    }
    rng = np.random.default_rng(4619)
    weights = rng.multinomial(60, np.full(60, 1/60), size=replicates)
    result = {}
    for name, selected in [('all',clean),('calm',clean&(regime==0)),('turbulent',clean&(regime==1))]:
        rows = []
        for lag in lags:
            i = np.arange(len(time)-lag)
            ok = selected[i]&selected[i+lag]&np.isfinite(a[i])&np.isfinite(b[i+lag])
            ok &= ~((time[i]<3000)&(time[i+lag]>=3000))
            if lag:
                prefix = np.r_[0,np.cumsum(~clean)]
                ok &= prefix[i+lag+1]-prefix[i] == 0
            i = i[ok]
            blocks = np.minimum((time[i]//100).astype(int),59)
            moments = np.array([np.bincount(blocks, weights=w, minlength=60) for w in [np.ones(len(i)),a[i],b[i+lag],a[i]*b[i+lag]]]).T
            def covariance(m):
                return m[...,3]/m[...,0] - m[...,1]*m[...,2]/m[...,0]**2
            boot = covariance(weights@moments)
            rows.append({'lag':float(lag*.2),'n':len(i),'covariance':float(covariance(moments.sum(0))),
                         'block_interval':np.quantile(boot,[.025,.975]).tolist(),
                         'first':float(covariance(moments[:30].sum(0))), 'second':float(covariance(moments[30:].sum(0)))})
        h = lags[1:]*.2
        first, second = np.array([[row[k] for row in rows[1:]] for k in ['first','second']])
        fits = {}
        for label,(fn,initial,bounds) in models.items():
            fit = optimize.least_squares(lambda p: fn(h,*p)-first,initial,bounds=bounds,max_nfev=3000)
            assert fit.success
            fits[label]={'parameters':fit.x.tolist(),'first_rmse':float(np.sqrt(np.mean((fn(h,*fit.x)-first)**2))),
                         'second_rmse':float(np.sqrt(np.mean((fn(h,*fit.x)-second)**2)))}
        result[name]={'covariances':rows,'covariance_curve_fits':fits}
    return result


def ar_comparison(time, y, clean, regime, lattice=None):
    output = {}
    for label, selected in [('all',clean),('calm',clean&(regime==0)),('turbulent',clean&(regime==1))]:
        ids = np.arange(5,len(y))
        good = np.logical_and.reduce([selected[ids-j]&np.isfinite(y[ids-j]) for j in range(6)])
        ids=ids[good]
        if len(ids)<100: continue
        first=time[ids]<3000
        rows={}
        for order in [0,1,2,5]:
            x=np.column_stack([np.ones(len(ids))]+[y[ids-j] for j in range(1,order+1)])
            beta=np.linalg.lstsq(x[first],y[ids][first],rcond=None)[0]
            residual=y[ids]-x@beta
            sigma=residual[first].std()
            normal=-stats.norm.logpdf(residual[~first],0,sigma).mean()
            laplace=-stats.laplace.logpdf(residual[~first],0,abs(residual[first]).mean()).mean()
            shape,loc,scale=stats.t.fit(residual[first],floc=0)
            student=-stats.t.logpdf(residual[~first],shape,0,scale).mean()
            loss_key='second_mean_log_density_loss'
            if lattice is not None:
                lo,hi=residual[~first]-lattice/2,residual[~first]+lattice/2
                laws=[stats.norm(scale=sigma),stats.laplace(scale=abs(residual[first]).mean()),stats.t(shape,scale=scale)]
                normal,laplace,student=[-np.log(np.maximum(law.cdf(hi)-law.cdf(lo),1e-300)).mean() for law in laws]
                loss_key='second_mean_conditional_log_mass_loss'
            acf={}
            for lag in [1,2,5]:
                ok=(~first[:-lag])&(~first[lag:])&(ids[lag:]-ids[:-lag]==lag)
                acf[str(lag)]=float(np.corrcoef(residual[:-lag][ok],residual[lag:][ok])[0,1])
            row={'coefficients':beta.tolist(),'first_residual_sd':float(sigma),'second_mse':float(np.mean(residual[~first]**2)),
                 'second_excess_kurtosis':float(stats.kurtosis(residual[~first])),'second_residual_acf':acf,
                 loss_key:{'normal':float(normal),'laplace':float(laplace),'student':float(student)},'student_df':float(shape)}
            if order==2:
                roots=np.roots(np.r_[1,-beta[1:]])
                row['roots']=[[float(v.real),float(v.imag)] for v in roots]
            rows[str(order)]=row
        output[label]={'n':len(ids),'first_n':int(first.sum()),'second_n':int((~first).sum()),'models':rows}
    return output


def causal_state_transfer(frame, time, lean, samples, starts, ends):
    mids=samples[:,1:3].mean(1)
    mid=mids[np.clip(np.searchsorted(samples[:,0],time+1e-8,side='right')-1,0,len(mids)-1)]
    smooth=pd.Series(lean).ewm(alpha=.3,adjust=False,ignore_na=False).mean().to_numpy()
    momentum=mid-np.r_[np.full(5,np.nan),mid[:-5]]
    f=frame[frame.Lifespan.eq('F')&~frame.meta]
    bins=(f.us.to_numpy()//200000-1).astype(int)
    valid=(bins>=5)&(bins<len(lean))&_without_quiet(f.Time.to_numpy()-2,f.Time.to_numpy(),starts,ends)
    bins=np.clip(bins,0,len(lean)-1)
    states=np.column_stack([lean[bins],smooth[bins],momentum[bins]])
    valid&=np.isfinite(states).all(1)
    states=states[valid];y=f.Side.eq('B').to_numpy()[valid].astype(float);t=f.Time.to_numpy()[valid];first=t<3000
    output={}
    for label, columns in [('lean',[0]),('smoothed_lean',[1]),('lean_and_smoothed',[0,1]),('lean_smoothed_momentum',[0,1,2])]:
        x=np.column_stack([np.ones(len(y)),states[:,columns]])
        def loss(beta):
            z=x[first]@beta
            return np.mean(np.logaddexp(0,z)-y[first]*z)
        fit=optimize.minimize(loss,np.zeros(x.shape[1]),method='BFGS')
        assert fit.success
        probability=special.expit(x@fit.x);residual=y-probability
        ok=(~first[:-1])&(~first[1:])&(np.diff(t)<2)
        output[label]={'n':len(y),'coefficients':fit.x.tolist(),'second_log_loss':float(np.mean(np.logaddexp(0,x[~first]@fit.x)-y[~first]*(x[~first]@fit.x))),
                       'second_residual_lag1':float(np.corrcoef(residual[:-1][ok],residual[1:][ok])[0,1])}
    return output


def duration_fits(starts,ends,boundary=6000,minimum=6):
    left=starts==0
    values=(ends-starts)[~left].astype(float)
    censored=ends[~left]==boundary
    result={}
    for family in ['exponential','gamma','weibull','lognormal']:
        def rv(p):
            if family=='exponential': return stats.expon(scale=np.exp(p[0]))
            return {'gamma':stats.gamma,'weibull':stats.weibull_min,'lognormal':stats.lognorm}[family](np.exp(p[0]),scale=np.exp(p[1]))
        def loss(p):
            dist=rv(p);norm=dist.logsf(minimum-.5)
            mass=dist.sf(values[~censored]-.5)-dist.sf(values[~censored]+.5)
            return -np.log(np.maximum(mass,1e-300)).sum()+norm*(~censored).sum()-(dist.logsf(values[censored]) - norm).sum()
        initial=[np.log(values.mean())] if family=='exponential' else [0,np.log(values.mean())]
        fit=optimize.minimize(loss,initial,method='Nelder-Mead',options={'maxiter':3000});assert fit.success
        result[family]={'parameters':np.exp(fit.x).tolist(),'negative_log_likelihood':float(fit.fun),'aic':float(2*len(fit.x)+2*fit.fun)}
    return {'complete_n':int((~censored).sum()),'right_censored_n':int(censored.sum()),'left_censored_excluded_n':int(left.sum()),'minimum':minimum,'models':result}


def emission_hmm(obs,valid,iterations=25):
    rates=np.array([[.4,7.6],[8.,4.]])
    trans=np.array([[.995,.005],[.02,.98]])
    for _ in range(iterations):
        emission=obs@np.log(rates).T-rates.sum(1);emission[~valid]=0
        emission-=emission.max(1,keepdims=True);b=np.exp(emission)
        alpha=np.empty_like(b);scale=np.empty(len(b));alpha[0]=b[0]*.5
        scale[0]=alpha[0].sum();alpha[0]/=scale[0]
        for i in range(1,len(b)):
            alpha[i]=(alpha[i-1]@trans)*b[i];scale[i]=alpha[i].sum();alpha[i]/=scale[i]
        beta=np.ones_like(b)
        for i in range(len(b)-2,-1,-1): beta[i]=trans@(b[i+1]*beta[i+1])/scale[i+1]
        gamma=alpha*beta;gamma/=gamma.sum(1,keepdims=True)
        xi=alpha[:-1,:,None]*trans[None,:,:]*(b[1:]*beta[1:])[:,None,:]/scale[1:,None,None]
        trans=xi.sum(0);trans/=trans.sum(1,keepdims=True)
        rates=gamma[valid].T@obs[valid]/gamma[valid].sum(0)[:,None]
    assert np.allclose(gamma.sum(1),1) and np.allclose(trans.sum(1),1)
    change=np.diff(np.r_[False,gamma[:,1]>.5,False].astype(int))
    starts,ends=np.flatnonzero(change==1),np.flatnonzero(change==-1)
    return {'deep_shallow_rates':rates.tolist(),'transition_matrix':trans.tolist(),'episodes':len(starts),
            'starts':starts.tolist(),'durations':(ends-starts).tolist(),'duration_under_six':int(((ends-starts)<6).sum()),
            'fraction_posterior_between_point1_and_point9':float(((gamma[:,1]>.1)&(gamma[:,1]<.9)).mean())}


def quiet_mechanisms(frame,samples,refined):
    small=frame[frame.Lifespan.eq('G')&frame.Volume.le(20)].Time.to_numpy()
    ordinary=frame[frame.Lifespan.eq('G')].Time.to_numpy()
    rows=[]
    for label,times,rate in [('all_G',ordinary,180),('small_G',small,104.4)]:
        fit_starts=[];intervals=[];duration_scores=[]
        duration_grid=np.arange(2.8,3.201,.001)
        for a,b in refined:
            local=times[(times>a-1)&(times<b+1)]
            onset_grid=np.arange(a-.5,a+.501,.001)
            low_count=np.searchsorted(local,onset_grid[None,:]+duration_grid[:,None])-np.searchsorted(local,onset_grid[None,:])
            duration_scores.append((low_count*np.log(.3)+rate*.7*duration_grid[:,None]).max(1))
            candidates=np.arange(a-.5,a+.5,.001)
            count=np.searchsorted(local,candidates+3)-np.searchsorted(local,candidates)
            score=count*np.log(.3)
            best=candidates[np.argmax(score)]
            fit_starts.append(best)
            # Profile onset with end fixed at its independently estimated boundary.
            grid=np.arange(a-.5,a+.5,.001)
            n=np.searchsorted(local,b)-np.searchsorted(local,grid)
            loglike=n*np.log(.3)+rate*.7*(b-grid)
            support=grid[loglike>=loglike.max()-1.92]
            intervals.append([float(support.min()),float(support.max())])
        gaps=np.diff(fit_starts)
        pooled=np.array(duration_scores).sum(0)
        profile=duration_grid[pooled>=pooled.max()-1.92]
        rows.append({'population':label,'fixed_three_second_starts':fit_starts,'gap_min':float(gaps.min()),'gaps_below150':int((gaps<150).sum()),
                     'uniform150_300_cdf_error':float(stats.kstest(gaps,'uniform',args=(150,150)).statistic),'onset_profile_support':intervals,
                     'common_duration_profile_best':float(duration_grid[pooled.argmax()]),'duration_three_likelihood_loss':float(pooled.max()-pooled[200]),
                     'common_duration_profile_support':[float(profile.min()),float(profile.max())]})
    gaps=np.diff(refined[:,0]);dur=refined[:,1]-refined[:,0]
    mid=samples[:,1:3].mean(1);time=samples[:,0];jump=[]
    for end in refined[:,1]:
        jump.append(np.nanmedian(mid[(time>=end+.15)&(time<end+.45)])-np.nanmedian(mid[(time>=end-.4)&(time<end-.1)]))
    jump=np.array(jump)
    return {'quiet_count':len(refined),'duration_mean':float(dur.mean()),'duration_sd':float(dur.std()),'duration_range':[float(dur.min()),float(dur.max())],
            'start_gap_range':[float(gaps.min()),float(gaps.max())],'first_half_gap_mean':float(gaps[refined[1:,0]<3000].mean()),
            'second_half_gap_mean':float(gaps[refined[1:,0]>=3000].mean()),'gap_lag1':float(np.corrcoef(gaps[:-1],gaps[1:])[0,1]),
            'constant_duration_and_gap_sensitivity':rows,'jump_n':len(jump),'jump_mean':float(jump.mean()),'jump_sd':float(jump.std()),
            'jump_vs_previous_gap_correlation':float(np.corrcoef(jump[1:],gaps)[0,1]),'jump_vs_quiet_duration_correlation':float(np.corrcoef(jump,dur)[0,1]),
            'jump_sign_lag1':float(np.corrcoef(np.sign(jump[:-1]),np.sign(jump[1:]))[0,1])}


def level_model_transfer(time, price, clean):
    ids=np.arange(2,len(time))
    ids=ids[clean[ids]&clean[ids-1]&np.isfinite(price[ids])&np.isfinite(price[ids-1])&np.isfinite(price[ids-2])]
    first=time[ids]<3000
    y=price[ids]-price[ids-1]
    level=price[ids-1]-10000
    momentum=price[ids-1]-price[ids-2]
    result={}
    for name,cols in [('random_walk_drift',[]),('fixed_level_ou',[level]),('local_trend_ar1',[momentum]),('level_and_trend',[level,momentum])]:
        x=np.column_stack([np.ones(len(ids))]+cols)
        beta=np.linalg.lstsq(x[first],y[first],rcond=None)[0]
        result[name]={'coefficients':beta.tolist(),'second_mse':float(np.mean((y[~first]-x[~first]@beta)**2))}
    return result


def latent_statistics(frame,samples):
    starts,ends,refined=quiet_windows(frame)
    fraction,obs=state_fraction(frame)
    time,lean,a,b=passive_proxies(frame)
    clean=_without_quiet(time-.2,time,starts,ends)
    regime=np.where(fraction>.6,1,np.where(fraction<.2,0,-1))[np.minimum((time-.1).astype(int),5999)]
    t=np.arange(1,6000);mid=samples[:,1:3].mean(1)
    price=mid[np.searchsorted(samples[:,0],t+1e-8,side='right')-1]
    returns=np.diff(price,prepend=np.nan)
    clean1=_without_quiet(t-6,t,starts,ends)
    regime1=np.where(fraction>.6,1,np.where(fraction<.2,0,-1))[t-1]
    high_start,high_end=_episode_intervals(fraction>.4)
    low_start=np.r_[0,high_end[:-1]];low_end=high_start
    valid=_without_quiet(np.arange(6000),np.arange(6000)+1,starts,ends)
    return {'cross_proxy_covariance':covariance_models(time,a,b,clean,regime),
            'lean_ar_200ms':ar_comparison(time,lean,clean,regime),
            'level_vs_local_trend_1s':level_model_transfer(t,price,clean1),
            'midpoint_return_ar_1s':ar_comparison(t,returns,clean1,regime1,lattice=.5),
            'causal_ioc_state_transfer':causal_state_transfer(frame,time,lean,samples,starts,ends),
            'turbulent_dwell_censored':duration_fits(high_start,high_end),
            'calm_dwell_censored':duration_fits(low_start,low_end),
            'alternative_two_state_hmm':emission_hmm(obs,valid),
            'quiet_and_jumps':quiet_mechanisms(frame,samples,refined)}


def latent_mechanisms(frame, replay):
    return latent_statistics(frame, np.asarray(replay['samples']))


def _latent_self_check():
    obs=np.array([[0,8],[0,7],[8,4],[7,5]]*5)
    model=emission_hmm(obs,np.ones(len(obs),bool),iterations=2)
    assert np.allclose(np.array(model['transition_matrix']).sum(1),1)
    fit=duration_fits(np.array([10,50,5990]),np.array([20,70,6000]))
    assert fit['complete_n']==2 and fit['right_censored_n']==1
    frame=pd.DataFrame({'Lifespan':['G']*12,'Volume':[1]*12,'Side':['A','B']*6,'bid':[99]*12,'ask':[101]*12,
                        'Price':[103,98]*6,'us':np.arange(12)*1000})
    _,lean,_,_=passive_proxies(frame)
    assert lean[0]==1
    from unittest.mock import patch
    with patch.dict(globals(), latent_statistics=lambda frame, samples: samples.shape):
        assert latent_mechanisms(None, {'samples': [[0, 99, 101]]}) == (1, 3)


def match_prefix(draws, target, offsets=1024, max_stride=8):
    starts = np.flatnonzero(draws[:offsets] == target[0])
    best = 0 if not len(starts) else 1
    detail = None
    for stride in range(1, max_stride + 1):
        candidates = starts.copy()
        for j in range(1, len(target)):
            candidates = candidates[draws[candidates+j*stride] == target[j]]
            if not len(candidates):
                break
            if j+1 > best:
                best = j+1
                detail = {'offset': int(candidates[0]), 'stride': stride}
    return best, detail


def seed_candidates(target, seed_count=10000, offsets=1024, max_stride=8):
    target = np.asarray(target, dtype=np.int64)[:12]
    count = offsets + (len(target)-1)*max_stride
    seeds = list(range(seed_count)) + [12345, 123456, 1234567, 12345678,
                                     123456789, 314159, 20250601, 20261108, 2**32-1]
    factories = {
        'numpy_PCG64': lambda seed: np.random.Generator(np.random.PCG64(seed)),
        'numpy_MT19937': lambda seed: np.random.Generator(np.random.MT19937(seed)),
        'numpy_RandomState_MT19937': np.random.RandomState,
        'python_Random_lognormvariate': random.Random,
    }
    output = {}
    for name, factory in factories.items():
        best = 0
        best_case = None
        at_least = np.zeros(len(target)+1, dtype=int)
        for seed in seeds:
            rng = factory(seed)
            if name.startswith('python'):
                values = np.fromiter((rng.lognormvariate(math.log(60), 1.4)
                                      for _ in range(count)), dtype=float, count=count)
            else:
                values = rng.lognormal(math.log(60), 1.4, count)
            draws = np.maximum(1, np.rint(values)).astype(np.int64)
            length, detail = match_prefix(draws, target, offsets, max_stride)
            at_least[:length+1] += 1
            if length > best:
                best = length
                best_case = {'seed': seed, **(detail or {})}
        output[name] = {'seed_count': len(seeds), 'longest_exact_prefix': best,
                        'best_case': best_case,
                        'seeds_with_prefix_at_least': {str(j): int(at_least[j]) for j in range(2,len(target)+1)}}
    model = stats.lognorm(1.4, scale=60)
    mass = model.cdf(target+.5)-model.cdf(np.where(target==1,0,target-.5))
    alignments = len(seeds)*len(factories)*offsets*max_stride
    return {'target_first_ordinary_ioc_quantities': target.tolist(),
            'seed_range': [0,seed_count-1], 'extra_seeds': seeds[seed_count:],
            'offset_range': [0,offsets-1], 'stride_range': [1,max_stride],
            'candidate_alignments': alignments, 'algorithms': output,
            'iid_expected_matching_alignments': {
                str(k): float(alignments*np.prod(mass[:k])) for k in [3,4,6,8,12]},
            'limitation': 'Only separate size streams with fixed normal-draw stride; unknown parameters, RNG versions, shared heterogeneous draws, arbitrary seeds and varying interleaving are not covered.'}


def _rng_self_check():
    draws = np.arange(100)
    n, detail = match_prefix(draws, [13,16,19,22], offsets=20, max_stride=5)
    assert n == 4 and detail == {'offset':13,'stride':3}
    assert match_prefix(draws, [1000,1001], offsets=20, max_stride=5)[0] == 0


def immediate_mechanism(x,tape,replay):
    us=np.rint(tape.Time.to_numpy()*1e6).astype(np.int64)
    insert=tape.Operation.eq('Insert').to_numpy()
    loc=np.flatnonzero((np.diff(us)==1)&insert[1:])+1
    loc=loc[(tape.Volume.iloc[loc].to_numpy()==15)&(tape.Lifespan.iloc[loc].to_numpy()=='G')]
    previous_ioc=(tape.Operation.iloc[loc-1].to_numpy()=='Insert')&(tape.Lifespan.iloc[loc-1].to_numpy()=='F')
    previous_cancel=tape.Operation.iloc[loc-1].to_numpy()=='Cancel'
    flags=np.zeros(len(x),bool)
    selected=loc[previous_ioc|previous_cancel]
    assert np.all(selected>=2)
    ix=tape.OrderId.iloc[selected].to_numpy()-x.OrderId.min()
    flags[ix]=True
    q15=x.loc[flags].copy()
    sign=np.where(q15.Side.eq('B'),1,-1)
    prior_states=replay['event_states'][selected-2,1:]
    after_states=replay['event_states'][selected-1,1:]
    before_touch=np.where(sign==1,prior_states[:,0],prior_states[:,1])
    after_touch=np.where(sign==1,after_states[:,0],after_states[:,1])
    ordinary=x.loc[x.Lifespan.eq('G') & x.Volume.eq(15) & ~flags]
    result={'n':len(q15), 'insertion_time_quantiles':q15.Time.quantile([0,.25,.5,.75,1]).tolist(),
            'prior_event_changes_same_side_touch':int(np.count_nonzero(before_touch!=after_touch)),
            'prior_event_changes_either_touch':int(np.any(prior_states!=after_states,axis=1).sum()),
            'all_q15_limit_count':int((x.Lifespan.eq('G') & x.Volume.eq(15)).sum()),
            'immediate_lifetimes':_positive_fits(q15.life.dropna()),
            'other_q15_lifetimes':_positive_fits(ordinary.life.dropna()),
            'immediate_fill_fraction':float((replay['filled'][ix]>0).mean()),
            'positive_life_medians_by_trigger':{}, 'intensity_by_second':{}}
    for name,mask in [('after_ioc',previous_ioc),('after_cancel',previous_cancel)]:
        ids=tape.OrderId.iloc[loc[mask]].to_numpy()-x.OrderId.min()
        prior=tape.OrderId.iloc[loc[mask]-1].to_numpy()-x.OrderId.min()
        result['positive_life_medians_by_trigger'][name]={
            'median':float(x.life.iloc[ids].median()),
            'same_price_as_prior_order':int((x.Price.iloc[ids].to_numpy()==x.Price.iloc[prior].to_numpy()).sum())}
        if name=='after_cancel':
            remaining=np.full(len(x),np.nan)
            remaining[replay['cancels'][:,0].astype(int)]=replay['cancels'][:,4]
            result['positive_life_medians_by_trigger'][name].update(
                prior_cancel_already_dead=int((remaining[prior]==0).sum()),
                prior_cancel_remaining_quantiles=np.quantile(remaining[prior],[0,.25,.5,.75,1]).tolist())
    life=q15.life.to_numpy()
    grid=np.linspace(0,3,61)
    result['lifetime_cdf']={'seconds':grid.tolist(),
                            'empirical':[float((life<=v).mean()) for v in grid]}
    result['candidate_exp_mean_0_6_D']=float(stats.kstest(life,'expon',args=(0,.6)).statistic)
    result['time_halves']={label:{'n':int(mask.sum()),'mean':float(life[mask].mean()),
         'candidate_exp_mean_0_6_D':float(stats.kstest(life[mask],'expon',args=(0,.6)).statistic)}
         for label,mask in [('first',q15.Time.to_numpy()<3000),('second',q15.Time.to_numpy()>=3000)]}
    block=(q15.Time.to_numpy()//100).astype(int)
    sizes=np.bincount(block,minlength=60);sums=np.bincount(block,weights=life,minlength=60)
    weights=np.random.default_rng(9113).multinomial(60,np.full(60,1/60),size=2000)
    result['block_bootstrap_mean_95pct']=np.quantile((weights@sums)/(weights@sizes),[.025,.975]).tolist()
    # Full-data 10-second exposure bins compare two independently observed clocks.
    bins=np.arange(0,6001,10)
    count=np.histogram(q15.Time,bins)[0]
    ioc=x.loc[x.Lifespan.eq('F') & ~x.meta]
    n=np.histogram(ioc.Time,bins)[0]
    far=np.histogram(ioc.Time[ioc.touchdist.ge(2)],bins)[0]
    fraction=far/np.maximum(n,1)
    for name,valid in [('calm',fraction<.3),('turbulent',fraction>.6)]:
        result['intensity_by_second'][name]={'events':int(count[valid].sum()),'exposure_seconds':int(valid.sum()*10),
            'rate':float(count[valid].sum()/(valid.sum()*10))}
    return result


def _sched_chains(x):
    return find_chains(x.us.to_numpy(),x.Side.to_numpy(),x.Lifespan.eq('G').to_numpy(),2000)


class SchedulerCapture:
    """RootQueueCapture replacement; root_orders/child_orders retain prior chain IDs only."""
    def __init__(self,x):
        chains=_sched_chains(x)
        self.roots=np.array([c[0] for c in chains])
        self.features=np.full((len(chains),12),np.nan)
        self.root_orders=[[] for _ in range(len(chains)*6)]
        self.child_indices,self.child_orders=[],[]
        self.lookup={int(x.us.iloc[r]):i for i,r in enumerate(self.roots)}
        self.tag=np.zeros(len(x),bool)
        for c in chains:self.tag[c]=1
        self.offset=int(x.OrderId.min())

    def observe(self,book,event):
        if event.operation!=MarketOperation.INSERT:return
        j=int(event.order_id)-self.offset
        k=self.lookup.get(event.timestamp_us)
        levels=book._bids if event.side==Side.BUY else book._asks
        if k is not None:
            touch=book.best_opposite_order(Side.SELL if event.side==Side.BUY else Side.BUY)
            sign=1 if event.side==Side.BUY else -1
            if touch:
                for d in range(2,8):
                    level=levels.get(touch.price-sign*d)
                    live=[o for o in level.queue if o.remaining_quantity] if level else []
                    self.features[k,d-2]=sum(o.remaining_quantity for o in live)
                    self.features[k,d+4]=len(live)
                    self.root_orders[k*6+d-2]=[int(o.order_id)-self.offset for o in live if self.tag[int(o.order_id)-self.offset]]
        if self.tag[j]:
            level=levels.get(event.price)
            live=[int(o.order_id)-self.offset for o in level.queue if o.remaining_quantity and self.tag[int(o.order_id)-self.offset]] if level else []
            self.child_indices.append(j)
            self.child_orders.append(live)


def _sched_patterns(y,clean,low,t):
    pat=np.array([[bool(i&(1<<d)) for d in range(6)] for i in range(64)])
    pat=pat[pat.sum(axis=1)>=2]
    code=(pat*2**np.arange(6)).sum(axis=1)
    rows=np.flatnonzero(clean)
    target=np.searchsorted(code,(y[rows]*2**np.arange(6)).sum(axis=1))
    train=t[rows]<3000
    out={}
    for label,mode in [('all',np.ones(len(rows),bool)),('low',low[rows]),('high',~low[rows])]:
        out[label]={}
        for name,X in [('independent_depths',pat.astype(float)),('neighbor_interaction',np.c_[pat,(pat[:,:-1]&pat[:,1:]).sum(axis=1)])]:
            def loss(par,sel):
                logits=X@par
                return -(logits-logsumexp(logits))[target[sel]].mean()
            fit=minimize(loss,np.zeros(X.shape[1]),args=(train&mode,),method='BFGS')
            lp=X@fit.x-logsumexp(X@fit.x)
            contiguous=np.array([np.flatnonzero(v)[-1]-np.flatnonzero(v)[0]+1==v.sum() for v in pat])
            out[label][name]={'train_nll':float(loss(fit.x,train&mode)),'second_nll':float(loss(fit.x,~train&mode)),'coefficients':fit.x.tolist(),'predicted_contiguous_fraction':float(np.exp(lp)[contiguous].sum())}
    return out


def _sched_capacity(x,replay,tag,children,reps=10):
    ids=np.flatnonzero(tag)
    t=x.Time.to_numpy()[ids]
    life=x.life.to_numpy()[ids]
    full=replay['full_fill'][ids]
    end=np.minimum(t+np.nan_to_num(life,nan=6000),np.where(np.isfinite(full),full,6000))
    duration=end-t
    side=x.Side.to_numpy()[ids]
    price=x.Price.to_numpy()[ids]
    f=replay['inserts'][ids]
    depth=np.where(side=='B',f[:,0]-price,price-f[:,1])
    groups=pd.Series(np.arange(len(ids))).groupby(pd.MultiIndex.from_arrays([side,price]),sort=False).indices
    def count(dur):
        result=np.zeros(len(ids),int)
        for rows in groups.values():
            rows=np.asarray(rows)
            result[rows]=np.arange(len(rows))-np.searchsorted(np.sort(t[rows]+dur[rows]),t[rows],side='left')
        return result
    observed=count(duration)
    native=children[np.isin(children[:,0],ids)]
    assert np.array_equal(native[:,0],ids)
    assert np.array_equal(observed,native[:,3]),'Native counts and interval accounting disagree'
    # A freed observed slot is censored once its absoluteprice leaves depths2..7.
    states=replay['event_states']
    si=np.maximum(np.searchsorted(states[:,0],end,side='right')-1,0)
    deathdepth=np.where(side=='B',states[si,1]-price,price-states[si,2])
    before=np.zeros(len(ids),int)
    nextdelay=np.full(len(ids),np.inf)
    for rows in groups.values():
        rows=np.asarray(rows)
        before[rows]=np.searchsorted(t[rows],end[rows],side='left')-np.searchsorted(np.sort(end[rows]),end[rows],side='left')
        j=np.searchsorted(t[rows],end[rows],side='right')
        good=j<len(rows)
        nextdelay[rows[good]]=t[rows[j[good]]]-end[rows[good]]
    exitdelay=6000-end
    for sidevalue,column,sg in [('B',1,1),('A',2,-1)]:
        quotes=states[:,column]
        changed=np.r_[True,quotes[1:]!=quotes[:-1]]
        ct,cq=states[changed,0],quotes[changed]
        for j in np.flatnonzero((side==sidevalue)&(deathdepth>=2)&(deathdepth<=7)):
            k=np.searchsorted(ct,end[j],side='right')
            while k<len(ct) and np.isfinite(cq[k]) and 2<=sg*(cq[k]-price[j])<=7:k+=1
            if k<len(ct):exitdelay[j]=ct[k]-end[j]
    at_risk=(deathdepth>=2)&(deathdepth<=7)&(end<5990)
    out_reactivation={}
    rng=np.random.default_rng(438011)
    out={'children':len(ids),'before_child_count_histogram':pd.Series(observed).value_counts().sort_index().to_dict(),'fraction_at_least_three':float(np.mean(observed>=3)),'exceptions':ids[observed>=3].tolist(),'permutations':{}}
    for width,dep in [(10,False),(100,False),(100,True)]:
        keys=[side,price,t//width]+([depth] if dep else [])
        strata=pd.Series(np.arange(len(ids))).groupby(pd.MultiIndex.from_arrays(keys),sort=False).indices
        samples=[]
        for _ in range(reps):
            dur=duration.copy()
            for rows in strata.values():
                if len(rows)>1:dur[rows]=rng.permutation(dur[rows])
            cc=count(dur)
            samples.append([np.mean(cc>=3),np.mean(cc>=4),cc.mean()])
        out['permutations'][f'{width}s_depth_{dep}']={'swappable_orders':sum(len(r) for r in strata.values() if len(r)>1),'range_atleast3_atleast4_mean':np.array([np.min(samples,axis=0),np.max(samples,axis=0)]).tolist(),'replicates':reps}
    for k in [1,2,3]:
        sel=at_risk&(before==k)
        delay=np.minimum(nextdelay[sel],exitdelay[sel])
        event=nextdelay[sel]<exitdelay[sel]
        out_reactivation[str(k)]={'n':int(sel.sum()),'birth_before_price_exit':float(event.mean()),'next_birth_before_exit_within_5_10_50ms':[float(np.mean(event&(delay<=h))) for h in [.005,.01,.05]],'median_observed_reactivation_seconds':float(np.median(delay[event]))}
    out['slot_release_reactivation']=out_reactivation
    return out


def _sched_hazards(x,replay,roots,sign):
    times=x.Time.to_numpy()[roots]
    samples=replay['samples']
    tm=samples[:,0]
    ordinary=x.loc[x.Lifespan.eq('F')&~x.meta]
    far=ordinary.groupby((ordinary.Time//1).astype(int)).touchdist.agg(lambda v:(v>=2).mean())
    bf=far.reindex(np.floor(tm).astype(int)).to_numpy()
    state=np.digitize(bf,[.3,.6])
    starts,ends,_=quiet_windows(x)
    valid=np.isfinite(samples[:,1:3]).all(axis=1)&np.isfinite(bf)&(tm>10)
    for start,end in zip(starts,ends):valid&=~((tm<end+10)&(tm>start-1))
    out={}
    for side in [-1,1]:
        tr,opp=times[sign[roots]==side],times[sign[roots]!=side]
        yy=np.searchsorted(tr,tm+.05,side='right')-np.searchsorted(tr,tm,side='right')
        ages=[]
        for arrival in [tr,opp]:
            pos=np.searchsorted(arrival,tm,side='right')-1
            age=tm-arrival[np.maximum(pos,0)]
            age[pos<0]=tm[pos<0]
            ages.append(np.log1p(age))
        X=np.c_[np.eye(3)[state],np.log1p(samples[:,5 if side==1 else 6]),np.log1p(samples[:,3 if side==1 else 4]),samples[:,2]-samples[:,1],ages[0],ages[1]]
        train,test=valid&(tm<3000),valid&(tm>=3000)
        out[str(side)]={}
        for label,cols in [('state',[0,1,2]),('state_book',list(range(6))),('plus_same_age',list(range(7))),('plus_opposite_age',list(range(6))+[7]),('both_ages',list(range(8)))]:
            model=PoissonRegressor(alpha=.00001,max_iter=500).fit(X[train][:,cols],yy[train])
            pred=model.predict(X[test][:,cols])
            out[str(side)][label]={'second_nll_50ms':float(np.mean(pred-yy[test]*np.log(pred)+gammaln(yy[test]+1))),'coefficients':model.coef_.tolist()}
    return out


def _sched_trigger_delays(x,replay,roots,tag):
    us=x.us.to_numpy()
    side=x.Side.to_numpy()
    states=replay['event_states']
    cancels=replay['cancels']
    ids=cancels[:,0].astype(int)
    out={}
    for value,column in [('B',1),('A',2)]:
        rr=us[roots[side[roots]==value]]
        quote=states[:,column]
        changed=np.r_[False,np.isfinite(quote[1:])&np.isfinite(quote[:-1])&(quote[1:]!=quote[:-1])]
        sources={'ordinary_ioc':us[x.Lifespan.eq('F').to_numpy()&~x.meta.to_numpy()], 'same_side_cancel':np.rint(cancels[side[ids]==value,1]*1e6).astype(int), 'same_side_known_cancel':np.rint(cancels[(side[ids]==value)&tag[ids],1]*1e6).astype(int),'same_side_quote_move':np.rint(states[changed,0]*1e6).astype(int)}
        out[value]={}
        for name,source in sources.items():
            source=np.sort(source)
            ix=np.searchsorted(source,rr,side='left')-1
            delay=rr[ix>=0]-source[ix[ix>=0]]
            out[value][name]={'nearest_prior_delay_us_quantiles':np.quantile(delay,[0,.1,.5,.9,1]).tolist(),'exact_delay_hits':{str(lag):int(np.isin(rr-lag,source).sum()) for lag in [1,2,1000,1900,1999,2000,2001,2100,5000,10000]}}
    return out


def scheduler_statistics(x,replay,root_levels=None):
    t,us,q,p=(x[k].to_numpy() for k in ['Time','us','Volume','Price'])
    sign=np.where(x.Side.eq('B'),1,-1)
    f=replay['inserts']
    own=np.where(sign>0,f[:,0],f[:,1])
    depth=sign*(own-p)
    chains=_sched_chains(x)
    roots=np.array([c[0] for c in chains])
    ends=np.array([c[-1] for c in chains])
    low=np.array([q[c].mean()<100 for c in chains])
    clean=np.array([np.all(own[c]==own[c[0]]) and np.all(np.diff(depth[c])>0) and min(depth[c])>=2 and max(depth[c])<=7 and (max(q[c])-.5)/1.25<=(min(q[c])+.5)/.75 for c in chains])
    tag=np.zeros(len(x),bool)
    for i,c in enumerate(chains):tag[c]=clean[i]
    y=np.zeros((len(chains),6),bool)
    inside=y.copy()
    for i in np.flatnonzero(clean):
        d=depth[chains[i]].astype(int)-2
        y[i,d]=1
        inside[i,d.min():d.max()+1]=1
    holes=inside&~y
    if isinstance(root_levels,SchedulerCapture):
        cap=root_levels
        known=np.array([tag[ids].sum() for ids in cap.root_orders]).reshape(len(chains),6)
        children=np.array([(j,len(ids),0,tag[ids].sum()) for j,ids in zip(cap.child_indices,cap.child_orders)],dtype=int)
        levels=cap.features[:,:6]
        root_levels={'levels':levels,'known_counts':known,'children':children}
    elif root_levels is not None and not isinstance(root_levels,dict):root_levels={'levels':np.asarray(root_levels)[:,:6]}
    out={'selected_stable_outward_feasible_chains':int(clean.sum()),'contiguous_fraction':float(np.mean(~holes[clean].any(axis=1))),'internal_holes':int(holes.sum()),'chains_with_holes':int(holes.any(axis=1).sum()),'subset_models':_sched_patterns(y,clean,low,t[roots]),'root_hazards':_sched_hazards(x,replay,roots,sign)}
    if root_levels is not None:
        levels=np.asarray(root_levels['levels'])[:,:6]
        out['interior_holes_empty']=int(np.sum((levels==0)&holes))
        deeper=np.arange(2,8)[None,:]>depth[ends,None]
        shallower=np.arange(2,8)[None,:]<depth[roots,None]
        out['deeper_empty_at_termination_fraction']=float(np.mean(((levels==0)&deeper)[clean].any(axis=1)))
        out['shallower_empty_at_start_count']=int(np.sum(((levels==0)&shallower)[clean].any(axis=1)))
        if 'known_counts' in root_levels:
            known=np.asarray(root_levels['known_counts'])
            rows,yy,bt=[],[],[]
            for i in np.flatnonzero(clean):
                for j,c in enumerate(chains[i][1:],start=1):
                    d=int(depth[c])
                    if d>=7:continue
                    rem=np.arange(d-1,6)
                    rows.append(np.r_[np.eye(4)[d-3],np.eye(5)[min(j-1,4)],low[i],np.log1p(levels[i,d-1]),known[i,d-1],known[i,rem].mean(),known[i,rem].min(),np.any(levels[i,rem]==0)])
                    yy.append(j==len(chains[i])-1)
                    bt.append(t[c])
            X,yy,bt=np.array(rows),np.array(yy),np.array(bt)
            train=bt<3000
            out['termination_models']={}
            for label,cols in [('constant',[]),('age',list(range(4,9))),('depth',list(range(4))),('depth_age_mode',list(range(10))),('plus_native_queue',list(range(11))+[14]),('plus_known_occupancy',list(range(10))+[11,12,13]),('all',list(range(15)))]:
                feat=X[:,cols] if cols else np.ones((len(X),1))
                fit=LogisticRegression(max_iter=1000).fit(feat[train],yy[train])
                pred=fit.predict_proba(feat[~train])[:,1]
                out['termination_models'][label]={'second_logloss':float(log_loss(yy[~train],pred)),'second_auc':float(roc_auc_score(yy[~train],pred))}
            out['stop_by_next_known_count']=pd.DataFrame({'count':X[:,11],'stop':yy}).groupby('count').stop.agg(['size','mean']).to_dict()
        if 'children' in root_levels:out['provider_capacity']=_sched_capacity(x,replay,tag,np.asarray(root_levels['children']))
    out['trigger_delay_checks']=_sched_trigger_delays(x,replay,roots,tag)
    lookup={int(us[i]):int(i) for i in np.flatnonzero(x.Lifespan.eq('G').to_numpy())}
    clock={int(us[r]):i for i,r in enumerate(roots)}
    out['near_clock_repaired_continuations']={}
    for delay in [1995,1998,1999,2000,2001,2002,2005,2100]:
        hits=0
        for i,j in enumerate(ends):
            k=lookup.get(int(us[j]+delay))
            if k is not None and sign[j]==sign[k] and p[k]*sign[j]<p[j]*sign[j] and (max(q[chains[i]].max(),q[k])-.5)/1.25<=(min(q[chains[i]].min(),q[k])+.5)/.75:hits+=1
        out['near_clock_repaired_continuations'][str(delay)]=hits
    out['cross_side_serialization_matches']={}
    for label,origin in [('root',roots),('end',ends)]:
        counts={}
        for n in range(11):
            for jitter in [-2,-1,0,1,2]:
                delay=n*2000+jitter
                if delay<=0:continue
                count=sum(int(us[j]+delay) in clock and sign[roots[clock[int(us[j]+delay)]]]!=sign[roots[i]] for i,j in enumerate(origin))
                if count:counts[str(delay)]=count
        out['cross_side_serialization_matches'][label]=counts
    return json.loads(json.dumps(out,default=lambda value:value.item(),allow_nan=False))


def _sched_self_check():
    x=pd.DataFrame({'us':[0,500,2000,4000],'Side':['B','A','B','B'],'Lifespan':['G']*4})
    assert _sched_chains(x)==[[0,2,3]]
    starts=np.array([0.,1.,2.,3.]);ends=np.array([2.5,2.5,2.5,4.])
    assert np.array_equal(np.arange(4)-np.searchsorted(np.sort(ends),starts,side='left'),[0,1,2,0])


_WAVE_STEP=10000


_WAVE_N=600000


_WAVE_AGES=np.r_[0,.01,.02,.03,.05,.075,.1,.15,.2,.3,.4,.6,.8,1.2,1.6,2.5,4,6,10,20,np.inf]


def _wave_hist(us,weight=None):
    k=np.asarray(us,dtype=np.int64)//_WAVE_STEP;valid=(k>=0)&(k<_WAVE_N)
    return np.bincount(k[valid],weights=None if weight is None else np.asarray(weight)[valid],minlength=_WAVE_N)


def _wave_past(a,n):
    c=np.r_[0,np.cumsum(a)];i=np.arange(len(a));return c[i]-c[np.maximum(0,i-n)]


def _wave_risk(x,r,postfill=False,cutoff=3000):
    cut_us=cutoff*1e6
    g=x.Lifespan.eq('G').to_numpy();birth=np.rint(x.Time.to_numpy()[g]*1e6).astype(np.int64)
    life=x.life.to_numpy()[g];death=np.where(np.isfinite(life),birth+np.rint(np.nan_to_num(life)*1e6),6e9).astype(np.int64)
    cls=np.searchsorted([20.5,100.5,599.5],x.Volume.to_numpy()[g]);train=birth<cut_us
    observed=np.isfinite(life);printed_death=death.copy();full=r['full_fill'][g];filled=np.isfinite(full)
    if postfill:
        death=np.minimum(death,np.where(filled,np.rint(np.nan_to_num(full)*1e6),6e9).astype(np.int64));life=(death-birth)/1e6;observed&=~filled
    ends=np.minimum(death,int(cut_us));age=(ends-birth)/1e6;event=observed&(death<=cut_us)
    baseline=np.zeros((_WAVE_N,4));hazards=[]
    for c in range(4):
        rows=cls==c;rates=[]
        for lo,hi in zip(_WAVE_AGES[:-1],_WAVE_AGES[1:]):
            exposure=np.maximum(0,np.minimum(age[train&rows],hi)-lo).sum()
            failures=np.sum(event&rows&(life>=lo)&(life<hi));rate=(failures+.5)/(exposure+.25);rates.append(rate)
            begin=birth[rows]+int(round(lo*1e6));end=np.minimum(death[rows],birth[rows]+int(round(hi*1e6))) if np.isfinite(hi) else death[rows]
            valid=end>begin;left=(begin[valid]+_WAVE_STEP-1)//_WAVE_STEP;right=(end[valid]+_WAVE_STEP-1)//_WAVE_STEP
            left+=(lo==0)&(begin[valid]%_WAVE_STEP==0);right+=(end[valid]==death[rows][valid])&(end[valid]%_WAVE_STEP==0)
            diff=np.bincount(np.minimum(left,_WAVE_N),minlength=_WAVE_N+1)-np.bincount(np.minimum(right,_WAVE_N),minlength=_WAVE_N+1)
            baseline[:,c]+=np.cumsum(diff[:-1])*(-np.expm1(-rate*.01))
        hazards.append(rates)
    counts=np.zeros_like(baseline)
    for c in range(4):counts[:,c]=_wave_hist(printed_death[(cls==c)&np.isfinite(x.life.to_numpy()[g])])
    law={'age_edges':_WAVE_AGES[:-1].tolist(),'class_rates':hazards,'classes':['quantity<=20','21..100','101..599','>=600']}
    if postfill:
        fu=np.rint(full[filled]*1e6).astype(np.int64);end=printed_death[filled];res=(end-fu)/1e6;early=fu<cut_us;evt=early&(end<=cut_us)
        data=stats.CensoredData(uncensored=res[evt],right=(np.minimum(end[early&~evt],cut_us)-fu[early&~evt])/1e6)
        par=stats.fisk.fit(data,floc=0);law['post_fullfill_loglogistic']=list(map(float,par))
        left=fu//_WAVE_STEP+1;right=np.minimum(end//_WAVE_STEP+1,_WAVE_N);n=np.maximum(0,right-left);j=np.repeat(np.arange(len(fu)),n)
        bins=np.repeat(left,n)+np.arange(n.sum())-np.repeat(np.cumsum(n)-n,n);a=(bins*_WAVE_STEP-fu[j])/1e6
        prob=-np.expm1(stats.fisk.logsf(a+.01,*par)-stats.fisk.logsf(a,*par));cl=cls[filled]
        for c in range(4):baseline[:,c]+=np.bincount(bins[cl[j]==c],weights=prob[cl[j]==c],minlength=_WAVE_N)
    return baseline,counts,law


def _wave_features(x,r,cutoff=3000):
    g=x.Lifespan.eq('G').to_numpy();us=x.us.to_numpy();state=r['event_states'];grid=np.arange(_WAVE_N)*_WAVE_STEP
    si=np.searchsorted(np.rint(state[:,0]*1e6).astype(np.int64),grid,side='left')-1;valid=si>=0
    mid=np.full(_WAVE_N,np.nan);spread=mid.copy();mid[valid]=state[si[valid],1:].mean(axis=1);spread[valid]=state[si[valid],2]-state[si[valid],1]
    change=np.r_[0,np.abs(np.diff(mid))];change[~np.isfinite(change)]=0
    f=~g;full=r['full_fill'];ff=g&np.isfinite(full)
    flow={'ioc':_wave_hist(us[f]),'ioc_volume':_wave_hist(us[f],r['filled'][f]),'birth':_wave_hist(us[g]),'fullfill':_wave_hist(np.rint(full[ff]*1e6).astype(np.int64)),'midchange':change}
    chains=find_chains(us,x.Side.to_numpy(),g,2000,x.Price.to_numpy());flow['batchroot']=_wave_hist(us[[c[0] for c in chains]])
    means=[]
    for side in ['B','A']:
        a=g&(x.Volume.to_numpy()<=20)&x.Side.eq(side).to_numpy();count=_wave_past(_wave_hist(us[a]),20);total=_wave_past(_wave_hist(us[a],x.Price.to_numpy()[a]),20)
        means.append(np.divide(total,count,out=np.full_like(total,np.nan),where=count>0))
    lean=(means[0]+means[1])/2-mid;flow['abslean']=np.abs(lean)
    samples=r['samples'];p=np.searchsorted(np.rint(samples[:,0]*1e6).astype(np.int64),grid,side='left')-1;p=np.maximum(p,0)
    depth=samples[p,5]+samples[p,6]
    values=[np.log1p(_wave_past(flow[k],10)) for k in ['ioc_volume','fullfill','birth','midchange']]
    values += [spread,np.log1p(depth),np.abs(lean)]
    names=['IOC_executed_100ms','fullfills_100ms','G_births_100ms','mid_abschange_100ms','current_spread','lagged_depth8','abs_passive_lean200ms']
    X=np.column_stack(values);missing=~np.isfinite(X);train=(grid>=100000000)&(grid<cutoff*1e6)
    center=np.nanmean(X[train],axis=0);scale=np.nanstd(X[train],axis=0);X=(X-center)/np.maximum(scale,.01);X[missing]=0
    X=np.c_[np.ones(len(X)),X,missing.any(axis=1)];names=['intercept']+names+['missing_state_or_lean']
    return X,names,flow,chains


def _wave_cox(mu,X,y,train):
    a=X[train];b=mu[train];v=y[train]
    def loss(theta):
        eta=a@theta;pred=b*np.exp(np.clip(eta,-15,15));err=pred-v
        return float((pred-v*(np.log(np.maximum(b,1e-20))+eta)).mean()+.5e-5*np.sum(theta[1:]**2)),a.T@err/len(v)+np.r_[0,1e-5*theta[1:]]
    fit=optimize.minimize(loss,np.zeros(X.shape[1]),jac=True,method='L-BFGS-B',options={'maxiter':200,'gtol':1e-7,'ftol':1e-10});assert fit.success,fit.message
    return mu*np.exp(np.clip(X@fit.x,-15,15)),fit.x


def _wave_hawkes(mu,y,train):
    memories=np.column_stack([(1-np.exp(-.01/tau))*signal.lfilter([0,1],[1,-np.exp(-.01/tau)],y) for tau in [.05,.2,1]])
    X=np.c_[mu,memories];a=X[train];v=y[train]
    def loss(theta):
        pred=np.maximum(a@theta,1e-20);return float(np.mean(pred-v*np.log(pred))),a.T@(1-v/pred)/len(v)
    fit=optimize.minimize(loss,[.8,.1,.05,.05],jac=True,method='SLSQP',bounds=[(1e-6,None)]+[(0,.98)]*3,constraints=[{'type':'ineq','fun':lambda t:.98-t[1:].sum(),'jac':lambda t:np.r_[0,-np.ones(3)]}],options={'maxiter':100,'ftol':1e-10});assert fit.success,fit.message
    return np.maximum(X@fit.x,1e-20),fit.x


def _wave_score(y,p,test):
    a=y[test];b=p[test];res=a-b;out={'nll_per_10ms':float(np.mean(b-a*np.log(np.maximum(b,1e-20))+special.gammaln(a+1))), 'observed_mean':float(a.mean()),'predicted_mean':float(b.mean()),'residual_fano':{},'residual_acf':{}}
    for n in [1,10,100]:
        m=len(a)//n;yy=a[:m*n].reshape(m,n).sum(axis=1);rr=res[:m*n].reshape(m,n).sum(axis=1);mm=b[:m*n].reshape(m,n).sum(axis=1);out['residual_fano'][str(n*.01)]=float(rr.var()/mm.mean());out.setdefault('pearson_dispersion',{})[str(n*.01)]=float(np.mean(rr**2/np.maximum(mm,1e-20)))
    for lag in [1,2,5,10,50]:out['residual_acf'][str(lag*.01)]=float(np.corrcoef(res[:-lag],res[lag:])[0,1])
    return out


def _wave_count_models(base,y,X,names,semi=None,cutoff=3000,test_end=6000):
    t=np.arange(len(y))*.01;train=(t>=100)&(t<cutoff);test=(t>=cutoff)&(t<test_end);out={};pred={}
    pred['constant']=np.full(len(y),y[train].mean());pred['timer'],coef=_wave_cox(base,X[:,:1],y,train)
    pred['state'],coef=_wave_cox(base,X,y,train);out['state_coefficients']=dict(zip(names,map(float,coef)))
    pred['history'],coef=_wave_hawkes(pred['timer'],y,train);out['history_coefficients']=coef.tolist()
    pred['state_history'],coef=_wave_hawkes(pred['state'],y,train);out['state_history_coefficients']=coef.tolist()
    if semi is not None:
        pred['fill_clock'],_= _wave_cox(semi,X[:,:1],y,train)
        pred['fill_state'],_= _wave_cox(semi,X,y,train)
        pred['fill_clock_history'],coef=_wave_hawkes(pred['fill_clock'],y,train);out['fill_clock_history_coefficients']=coef.tolist()
        pred['fill_state_history'],coef=_wave_hawkes(pred['fill_state'],y,train);out['fill_state_history_coefficients']=coef.tolist()
    for name,p in pred.items():out[name]=_wave_score(y,p,test)
    out['blocked_gain_vs_timer']={};rng=np.random.default_rng(48761);nb=int((test_end-cutoff)/100);weights=rng.multinomial(nb,np.full(nb,1/nb),size=2000)
    for name in [k for k in pred if k not in ['constant','timer']]:
        gain=pred['timer']-pred[name]-y*np.log(np.maximum(pred['timer'],1e-20)/np.maximum(pred[name],1e-20));blocks=gain[test].reshape(nb,10000).mean(axis=1);boot=weights@blocks/nb
        out['blocked_gain_vs_timer'][name]={'nats_per_10ms':float(blocks.mean()),'CI95':np.quantile(boot,[.025,.975]).tolist()}
    gain=pred['state']-pred['state_history']-y*np.log(np.maximum(pred['state'],1e-20)/np.maximum(pred['state_history'],1e-20));blocks=gain[test].reshape(nb,10000).mean(axis=1);boot=weights@blocks/nb
    out['history_gain_given_state']={'nats_per_10ms':float(blocks.mean()),'CI95':np.quantile(boot,[.025,.975]).tolist()}
    return out,pred


def _wave_crosscorr(y,baseline,flow):
    def demean(v):
        a=np.nan_to_num(v).reshape(-1,1000);return (a-a.mean(axis=1,keepdims=True)).ravel()
    residual=demean(y-baseline);out={};n=len(y)
    for name in ['ioc','ioc_volume','fullfill','batchroot','midchange','abslean']:
        v=demean(flow[name]);row={}
        for lag in [-50,-20,-10,-5,-2,-1,0,1,2,5,10,20,50]:
            left=max(0,lag);right=min(n,n+lag);row[str(lag*.01)]=float(np.corrcoef(residual[left:right],v[left-lag:right-lag])[0,1])
        out[name]=row
    return out


def _wave_fine_lags(x,r,baselines):
    step=5000;N=1200000;g=x.Lifespan.eq('G').to_numpy();q=x.Volume.to_numpy();full=r['full_fill'];us=x.us.to_numpy();life=x.life.to_numpy()
    def hist(t,w=None):
        k=np.rint(np.asarray(t)*1e6).astype(np.int64)//step;v=(k>=0)&(k<N);return np.bincount(k[v],weights=None if w is None else np.asarray(w)[v],minlength=N)
    sources={'IOC_volume':hist(x.Time.to_numpy()[~g],r['filled'][~g])}
    for name,mask in [('all_G',g),('ordinary',g&((q<=20)|(q>=600)))]:
        v=mask&np.isfinite(full);sources['fullfill_'+name]=hist(full[v])
    def centered(a):
        b=a.reshape(-1,2000);return (b-b.mean(axis=1,keepdims=True)).ravel()
    out={};lags=np.arange(-20,41)
    for name,mask in [('all_G',g),('ordinary',g&((q<=20)|(q>=600)))]:
        v=mask&np.isfinite(life);y=hist(x.Time.to_numpy()[v]+life[v]);res=centered(y-np.repeat(baselines[name],2)/2);out[name]={}
        for period,lo,hi in [('first',20000,600000),('second',600000,1200000)]:
            a=res[lo:hi];rows={}
            for key,value in sources.items():
                b=centered(value)[lo:hi];cc=signal.correlate(a,b,method='fft',mode='full');values=cc[len(b)-1+lags]/(len(a)*a.std()*b.std());peak=int(np.argmax(values));rows[key]={'peak_lag_seconds':float(lags[peak]*.005),'peak_correlation':float(values[peak]),'lags_seconds':(lags*.005).tolist(),'correlations':values.tolist()}
            out[name][period]=rows
    return out


def _wave_batch_controls(x,r,chains):
    chains=[c for c in chains if len(c)>=3 and np.isfinite(x.life.to_numpy()[c]).all()];life=x.life.to_numpy();time=x.Time.to_numpy();q=x.Volume.to_numpy();sign=np.where(x.Side.eq('B'),1,-1);bmid=r['inserts'][:,:2].mean(axis=1)
    use=np.concatenate(chains);mode=np.zeros(len(x),int)
    for c in chains:mode[c]=int(q[c].mean()>=100)
    depth=(bmid-x.Price.to_numpy())*sign
    group=pd.MultiIndex.from_arrays([(time[use]//1).astype(int),sign[use],mode[use],np.searchsorted([0,1,2,4,8],np.nan_to_num(depth[use],nan=999))]).factorize()[0];base=np.argsort(group,kind='stable');rng=np.random.default_rng(8746)
    first=np.array([c[0] for c in chains]);last=np.array([c[-1] for c in chains]);sizes=np.array([len(c) for c in chains]);mode_root=mode[first];out={}
    def measure(v,m):
        f,l=first[m],last[m];span=np.array([np.ptp(time[c]+v[c]) for c,k in zip(chains,m) if k])
        return {'n_chains':int(m.sum()),'first_last_loglife_corr':float(np.corrcoef(np.log(v[f]),np.log(v[l]))[0,1]),'cancel_span_p10_p50_p90':np.quantile(span,[.1,.5,.9]).tolist(),'all_cancel_within50ms':float((span<=.05).mean())}
    for name,m in [('low',mode_root==0),('high',mode_root==1)]:out[name]={'observed':measure(life,m),'permutations':[]}
    for _ in range(10):
        shuffled=life.copy();shuffled[use[base]]=life[use[np.lexsort((rng.random(len(use)),group))]]
        for name,m in [('low',mode_root==0),('high',mode_root==1)]:out[name]['permutations'].append(measure(shuffled,m))
    full=r['full_fill'];first_fill=r['first_fill'];cm=np.full(len(x),np.nan);cancel=r['cancels'];cm[cancel[:,0].astype(int)]=cancel[:,2:4].mean(axis=1)
    for name,m in [('low',mode_root==0),('high',mode_root==1)]:
        out[name]['observed_cluster_context']={}
        for label,clustered in [('span_at_most50ms',True),('span_above50ms',False)]:
            chosen=[c for c,k in zip(chains,m) if k and (np.ptp(time[c]+life[c])<=.05)==clustered]
            out[name]['observed_cluster_context'][label]={'n_chains':len(chosen),'none_ever_filled':float(np.mean([np.isnan(first_fill[c]).all() for c in chosen])),'all_fully_filled':float(np.mean([np.isfinite(full[c]).all() for c in chosen])),'same_cancel_midpoint':float(np.mean([np.ptp(cm[c])==0 for c in chosen]))}
    out['permutation_scope']={'conditioning':'birth1s,side,low/high batch mode,birth depth bins0/1/2/4/8','group_count':int(np.unique(group).size),'orders_in_singleton_groups':int((pd.Series(group).map(pd.Series(group).value_counts())==1).sum()),'orders':len(use),'limitations':'coarse descriptive control; shuffled lifetimes do not preserve the native subsequent fill/price path'}
    return out


def _wave_timer_components(x,r,chains):
    life=x.life.to_numpy();time=x.Time.to_numpy();q=x.Volume.to_numpy();mode=np.zeros(len(x),int)
    for c in chains:mode[c]=1 if q[c].mean()<100 else 2
    masks={'ladder_low':mode==1,'ladder_high':mode==2,'small_unlinked':x.Lifespan.eq('G').to_numpy()&(q<=20)&(mode==0),'middle_unlinked':x.Lifespan.eq('G').to_numpy()&(q>20)&(q<600)&(mode==0)};out={}
    for label,m in masks.items():
        birth=time[m];duration=np.where(np.isfinite(life[m]),life[m],6000-birth);early=birth<3000;obs=early&np.isfinite(life[m])&(birth+duration<=3000);censored=np.minimum(duration[early&~obs],3000-birth[early&~obs]);data=stats.CensoredData(uncensored=duration[obs],right=censored)
        late=(~early)&np.isfinite(life[m]);v=duration[late];fits={}
        for name,dist in [('lognormal',stats.lognorm),('gamma',stats.gamma),('weibull',stats.weibull_min),('exponential',stats.expon)]:
            par=dist.fit(data,floc=0);fits[name]={'parameters':list(map(float,par)),'late_mean_logpdf':float(dist.logpdf(v,*par).mean()),'late_D':float(stats.kstest(v,dist.cdf,args=par).statistic)}
        out[label]={'orders':int(m.sum()),'early_observed':int(obs.sum()),'early_right_censored':len(censored),'late_observed':len(v),'quantiles':np.quantile(duration[np.isfinite(life[m])],[.1,.5,.9,.99]).tolist(),'fits':fits}
    return out


def _wave_cleanup_consistency(x,r):
    g=x.Lifespan.eq('G').to_numpy();q=x.Volume.to_numpy();f=r['full_fill'];end=x.Time.to_numpy()+x.life.to_numpy();out={}
    for name,base in [('all_G',g),('ordinary',g&((q<=20)|(q>=600)))]:
        mask=base&np.isfinite(f)&np.isfinite(end);ff=f[mask];last=end[mask];delay=last-ff;early=ff<3000;event=early&(last<3000)
        data=stats.CensoredData(uncensored=delay[event],right=3000-ff[early&~event]);p=stats.fisk.fit(data,floc=0);shape,_,scale=p
        row={'loglogistic_shape':float(shape),'scale_seconds':float(scale),'density_mode_seconds':float(scale*((shape-1)/(shape+1))**(1/shape)),'modal_5ms_bins':{}}
        for label,m in [('first',early),('second',~early)]:
            hist,edges=np.histogram(delay[m],np.arange(0,.205,.005));k=int(hist.argmax());row['modal_5ms_bins'][label]={'lower':float(edges[k]),'upper':float(edges[k+1]),'count':int(hist[k]),'counts20to45ms':hist[4:9].tolist()}
        out[name]=row
    return out


def wave_statistics(x,replay):
    assert len(x)==len(replay['inserts']);base,y,law=_wave_risk(x,replay);semi,_,slaw=_wave_risk(x,replay,postfill=True);X,names,flow,chains=_wave_features(x,replay);out={'baseline_hazard':law,'fill_clock_hazard':slaw,'count_models':{}}
    for name,idx in [('all_G',[0,1,2,3]),('ordinary',[0,3])]:
        target=y[:,idx].sum(axis=1);baseline=base[:,idx].sum(axis=1);out['count_models'][name],pred=_wave_count_models(baseline,target,X,names,semi[:,idx].sum(axis=1))
        if name=='all_G':out['crosscorrelation']=_wave_crosscorr(target,pred['timer'],flow)
        if name=='all_G':baselines={'all_G':pred['timer']}
        else:baselines[name]=pred['timer']
    out['fine_5ms_lags']=_wave_fine_lags(x,replay,baselines);out['cleanup_density_consistency']=_wave_cleanup_consistency(x,replay)
    eb,ey,elaw=_wave_risk(x,replay,cutoff=1500);es,_,_=_wave_risk(x,replay,postfill=True,cutoff=1500);EX,_,_,_=_wave_features(x,replay,cutoff=1500);out['first_half_transfer']={}
    for name,idx in [('all_G',[0,1,2,3]),('ordinary',[0,3])]:out['first_half_transfer'][name],_=_wave_count_models(eb[:,idx].sum(axis=1),ey[:,idx].sum(axis=1),EX,names,es[:,idx].sum(axis=1),cutoff=1500,test_end=3000)
    out['batch_controls']=_wave_batch_controls(x,replay,chains);out['component_timers']=_wave_timer_components(x,replay,chains)
    out['scope']={'bin_seconds':.01,'expected_count':'sum alive-before-bin-start order cancellation probabilities over next10ms under training-only component-age hazards; size classes at birth; not future cancel count or birth convolution','state_model':'timer expected count times exp(7 standardized known-state factors plus missing indicator/intercept); weak ridge1e-5','history_model':'kappa*timer_or_state_expected_count + nonnegative exponentially weighted prior cancel-count averages(50/200/1000ms); added weights sum<=.98; not literal branching ratio because baseline already uses cancellation history','dispersion':'Fano=variance(sum(Y-MU))/mean(sum(MU)); Pearson=mean((sum(Y-MU))^2/sum(MU)); reported at10/100/1000ms on same heldout bins','first_half_transfer':'fit100..1500, all age/cleanup exposure censored1500, score1500..3000; native covariate standardization refitted before1500','fit_time':'100<=t<3000s; component hazard exposure censored at3000s','heldout_time':'3000<=t<6000s','riskset':'alive at bin start; component uses only birth quantity; new within-bin births omitted and intercept calibrated','forecast_covariates':'strictly past flows and immediately prior native book; missing native state explicit','positive_crosscorrelation_lag':'signal precedes cancellation; 10s block means removed','history_limit':'additive positive count history is predictive, not proof of causal self-excitation; riskset baseline already depends on past cancellations','batch_limit':'exact outward chains and low/high labels use full observed batch; selected-cohort diagnostics, not an online label'}
    json.dumps(out,allow_nan=False);return out


def _wave_selfcheck():
    a=np.arange(5);assert np.array_equal(_wave_past(a,2),[0,0,1,3,5]);assert _wave_hist([0,9999,10000,-1,6000000000]).sum()==3


def _scale_kalman(times,y,n,parameters,extra):
    mu,logsd,logtau=parameters[:3];variance=np.exp(2*logsd);tau=np.exp(logtau)
    noise=np.exp(2*parameters[3]) if extra else 0
    m=0.;P=variance;prior=times[0];loss=[];pred=[];innov=[]
    for time,value,count in zip(times,y,n):
        decay=np.exp(-(time-prior)/tau)
        m*=decay;P=variance+(P-variance)*decay**2
        R=.25**2/(3*count)+noise
        error=value-mu-m;V=P+R
        pred.append(mu+m);innov.append(error/np.sqrt(V))
        loss.append(.5*(np.log(2*np.pi*V)+error**2/V))
        m+=P/V*error;P*=R/V;prior=time
    return np.array(loss),np.array(pred),np.array(innov)


def _scale_dynamic_fits(times,meanq,lengths):
    result={}
    for mode,select in [('low',meanq<100),('high',meanq>=100)]:
        order=np.argsort(times[select]);t=times[select][order];y=np.log(meanq[select][order]);n=lengths[select][order]
        first=t<3000;mu=y[first].mean();sd=y[first].std()
        result[mode]={'n_first':int(first.sum()),'n_second':int((~first).sum()),
            'iid_normal_logmean':{'mu':float(mu),'sd':float(sd),
                'second_nll':float(-stats.norm.logpdf(y[~first],mu,sd).mean()),
                'second_mse':float(np.mean((y[~first]-mu)**2))}}
        for extra in [False,True]:
            initial=[mu,np.log(sd*.8),np.log(2.)]+([np.log(sd*.4)] if extra else [])
            bounds=[(2,7),(-5,1),(-5,6)]+([(-7,1)] if extra else [])
            alternatives=[]
            for tau in [.05,2.,100.]:
                start=np.array(initial);start[2]=np.log(tau)
                fitted=optimize.minimize(lambda p:_scale_kalman(t[first],y[first],n[first],p,extra)[0].mean(),start,
                                         method='L-BFGS-B',bounds=bounds)
                if fitted.success:alternatives.append(fitted)
            assert alternatives,'No scale-state optimizer converged'
            fit=min(alternatives,key=lambda fitted:fitted.fun)
            loss,pred,z=_scale_kalman(t,y,n,fit.x,extra)
            result[mode]['ou_plus_batch_noise' if extra else 'ou_jitter_only']={
                'mean_log_scale':float(fit.x[0]),'stationary_log_sd':float(np.exp(fit.x[1])),
                'timescale_seconds':float(np.exp(fit.x[2])),'extra_log_noise_sd':float(np.exp(fit.x[3])) if extra else 0.,
                'train_nll':float(fit.fun),'second_nll':float(loss[~first].mean()),
                'second_mse':float(np.mean((y[~first]-pred[~first])**2)),
                'second_innovation_lag1':float(np.corrcoef(z[~first][:-1],z[~first][1:])[0,1]),
                'second_innovation_normal_D':float(stats.kstest(z[~first],'norm').statistic),
                'multistart_train_losses':[float(f.fun) for f in alternatives]}
    return result


def scale_statistics(x,replay):
    chains=liquidity_chains(x);q=x.Volume.to_numpy();sign=np.where(x.Side.eq('B'),1,-1);p=x.Price.to_numpy();t=x.Time.to_numpy()
    chains=[c for c in chains if len(c)>=3 and np.all(-sign[c[0]]*np.diff(p[c])>0) and (q[c].max()-.5)/1.25<(q[c].min()+.5)/.75]
    roots=np.array([c[0] for c in chains]);completion=np.array([t[c[-1]] for c in chains]);rt=t[roots]
    meanq=np.array([q[c].mean() for c in chains]);lo=np.array([(q[c].max()-.5)/1.25 for c in chains]);hi=np.array([(q[c].min()+.5)/.75 for c in chains])
    nodes,weights=leggauss(32);S=lo[:,None]+(nodes+1)/2*(hi-lo)[:,None]
    base=np.log((hi-lo)[:,None]/2*weights)
    for i,c in enumerate(chains):base[i]+=np.log(np.maximum(rounded_uniform_mass(q[c,None],S[i]),1e-300)).sum(0)
    first=rt<3000; fits={}
    for family in ['lognormal','gamma','weibull','positive_normal']:
        def density(par,mask):
            center=np.exp(par[1:3]);width=np.exp(par[3:]);s=S[mask][None];a=center[:,None,None];b=width[:,None,None]
            if family=='lognormal':lp=stats.lognorm.logpdf(s,b,scale=a)
            elif family=='gamma':lp=stats.gamma.logpdf(s,1/b**2,scale=a*b**2)
            elif family=='weibull':lp=stats.weibull_min.logpdf(s,1/b,scale=a)
            else:lp=stats.norm.logpdf(s,a,a*b)-stats.norm.logsf(0,a,a*b)
            comp=special.logsumexp(base[mask][None]+lp,axis=2)
            logw=np.r_[0,par[0]];logw-=special.logsumexp(logw)
            return special.logsumexp(logw[:,None]+comp,axis=0)
        initial=np.r_[np.log(.085/.915),np.log([46,215]),np.log([.2,.25])]
        fitted=optimize.minimize(lambda par:-density(par,first).mean(),initial,method='L-BFGS-B',bounds=[(-7,7),(np.log(10),np.log(1000)),(np.log(10),np.log(1000)),(-4,1),(-4,1)])
        assert fitted.success,fitted.message
        lw=np.r_[0,fitted.x[0]];w=np.exp(lw-special.logsumexp(lw));med=np.exp(fitted.x[1:3]);width=np.exp(fitted.x[3:])
        fits[family]={'weights':w.tolist(),'centers':med.tolist(),'widths':width.tolist(),'train_nll':float(fitted.fun),'second_nll':float(-density(fitted.x,~first).mean())}
    lean=fresh_quote_lean(x)
    L=(x.us.iloc[roots]//200000-1).map(lean).to_numpy()
    features=pd.DataFrame({'price':x.mid.iloc[roots].to_numpy()/10000,'own_lean':sign[roots]*L,'abs_lean':abs(L),
        'birth_depth':sign[roots]*(np.where(sign[roots]>0,x.bid.iloc[roots],x.ask.iloc[roots])-p[roots]),
        'log_touch':np.log1p(np.where(sign[roots]>0,replay['inserts'][roots,2],replay['inserts'][roots,3])),
        'log_target':np.log1p(replay['inserts'][roots,4])})
    # Prior completed batch estimates are observable; unfinished batches are excluded.
    prior=np.full((len(chains),2),np.nan)
    for i in range(1,len(chains)):
        eligible=np.flatnonzero((rt[:i]>=rt[i]-5)&(completion[:i]<rt[i]))
        for side in [0,1]:
            j=eligible[(sign[roots[eligible]]==sign[roots[i]])==bool(side)]
            if len(j):prior[i,side]=np.log(meanq[j[-1]])
    features['prior_same_logq']=prior[:,1];features['prior_other_logq']=prior[:,0]
    regressions={}
    for mode,select in [('all',np.ones(len(rt),bool)),('low',meanq<100),('high',meanq>=100)]:
        candidate={'price':['price'],'lean':['own_lean','abs_lean'],'placement':['birth_depth','log_touch','log_target'],
                   'prior_scales':['prior_same_logq','prior_other_logq'],'all':list(features)}
        # Same eligible observations for every comparison within this table.
        valid=select&np.isfinite(features).all(axis=1).to_numpy();train=valid&first;test=valid&~first
        table={}
        for name,columns in candidate.items():
            fit=LinearRegression().fit(features.loc[train,columns],np.log(meanq[train]))
            predicted=fit.predict(features.loc[test,columns])
            table[name]={'n_first':int(train.sum()),'n_second':int(test.sum()),'second_log_scale_r2':float(r2_score(np.log(meanq[test]),predicted)),
                         'coefficients':dict(zip(columns,fit.coef_.tolist())),'intercept':float(fit.intercept_)}
        regressions[mode]=table
    # Simultaneous opposite-side within-mode means test a shared multiplier above jitter noise.
    pairs=[]
    for i in range(1,len(rt)):
        j=np.flatnonzero((rt[:i]>=rt[i]-.1)&(sign[roots[:i]]!=sign[roots[i]])&((meanq[:i]<100)==(meanq[i]<100)))
        if len(j):pairs.append((int(j[-1]),i))
    pair=np.array(pairs);corr={}
    for mode,select in [('low',meanq[pair[:,1]]<100),('high',meanq[pair[:,1]]>=100)]:
        ids=pair[select];corr[mode]={'pairs':len(ids),'log_mean_corr':float(np.corrcoef(np.log(meanq[ids[:,0]]),np.log(meanq[ids[:,1]]))[0,1])}
    return {'selected_batches':len(chains),'scale_family_fits':fits,'mark_covariate_regressions':regressions,
            'opposite_side_pairs_within_100ms':corr,
            'dynamic_log_mean_models':_scale_dynamic_fits(completion,meanq,np.array(list(map(len,chains))))}


def _scale_self_check():
    loss,pred,z=_scale_kalman(np.arange(3.),np.zeros(3),np.full(3,4),[0,np.log(.2),0],False)
    assert np.allclose(pred,0) and np.allclose(z,0) and np.isfinite(loss).all()
    assert np.isclose(stats.gamma.cdf(1e6,25,scale=2),1)


def _ref_features(x,width=.2):
    small=x.Lifespan.eq('G')&x.Volume.le(20)&x.mid.notna()
    s=x.loc[small].copy();s['bin']=(s.us//round(width*1e6)).astype(int)
    s['fold']=np.arange(len(s))%2
    s['signed_depth']=np.where(s.Side.eq('B'),s.bid-s.Price,s.Price-s.ask)
    grouped=s.groupby(['bin','Side','fold']).signed_depth.agg(['mean','count','var'])
    mean=grouped['mean'].unstack(['Side','fold']);count=grouped['count'].unstack(['Side','fold'])
    lean={}
    for fold in [0,1]:
        lean[fold]=(mean['A'][fold]-mean['B'][fold]).where((count['A'][fold]>=2)&(count['B'][fold]>=2))
    s['other_lean']=np.where(s.fold==0,s.bin.map(lean[1]),s.bin.map(lean[0]))
    pooled=s.groupby(['bin','Side']).signed_depth.agg(['mean','count','var'])
    pm,pc=pooled['mean'].unstack(),pooled['count'].unstack()
    all_lean=(pm.A-pm.B).where((pc.A>=3)&(pc.B>=3))
    pv=pooled['var'].unstack()
    width=np.sqrt((pv.A+pv.B)/2).clip(lower=.15)
    s['passive_state']=(s.bin-1).map(np.log(width))
    s['previous_lean']=(s.bin-1).map(all_lean)
    fraction=x.loc[x.Lifespan.eq('F')&~x.meta].copy()
    fraction=fraction.touchdist.ge(2).groupby((fraction.Time//5).astype(int)).mean()
    s['state']=(s.Time//5).astype(int).map(fraction)
    ioc=x[x.Lifespan.eq('F')&~x.meta]
    total=np.histogram(ioc.Time,np.arange(0,6000.01,.2))[0]
    deep=np.histogram(ioc.Time[ioc.touchdist>=2],np.arange(0,6000.01,.2))[0]
    past=pd.Series(deep).rolling(25,min_periods=1).sum()/pd.Series(total).rolling(25,min_periods=1).sum().clip(lower=1)
    s['causal_state']=(s.bin-1).map(past)
    starts,ends,_=quiet_windows(x)
    s=s[np.isfinite(s.other_lean)&np.isfinite(s.previous_lean)&_without_quiet(s.Time.to_numpy()-.2,s.Time.to_numpy(),starts,ends)]
    group=2*s.bin.to_numpy()+s.fold.to_numpy();count=np.bincount(group,minlength=60000)
    s=s[(count[group]>=3)&(count[group^1]>=3)]
    return s,all_lean,starts,ends


def _ref_cdf(z,family):
    if family=='normal':return special.ndtr(z)
    if family=='laplace':return np.where(z<0,.5*np.exp(np.minimum(z,0)),1-.5*np.exp(-np.maximum(z,0)))
    return special.expit(z)


def _ref_mass(s,pars,family='laplace',mechanism='clamp',feature='other_lean',varying=False):
    sg=np.where(s.Side.eq('B'),1,-1)
    d=sg*(s.mid-s.Price).to_numpy();c=1-s.spread.to_numpy()/2
    h,alpha,logscale=pars[:3]
    h=h+(pars[4]*s.state.to_numpy() if len(pars)>4 else 0)
    scale=np.exp(logscale+ (pars[3]*s.state.to_numpy() if varying else 0))
    mu=h-sg*alpha*s[feature].to_numpy()
    lo=(d-.5-mu)/scale;hi=(d+.5-mu)/scale
    lower=_ref_cdf(lo,family);upper=_ref_cdf(hi,family)
    mass=np.where(lo>0,_ref_cdf(-lo,family)-_ref_cdf(-hi,family),upper-lower)
    if mechanism=='clamp':return np.where(d==c,upper,mass)
    norm=_ref_cdf((mu-c+.5)/scale,family)
    return mass/np.maximum(norm,1e-300)


def _ref_placement_models(s):
    out={};first=s.Time<3000
    for feature in ['other_lean','previous_lean']:
        for family in ['normal','laplace','logistic']:
            if feature=='previous_lean' and family!='laplace':continue
            for mechanism in ['clamp','truncate']:
                for spread in [False,True]:
                    name=f'{feature}_{family}_{mechanism}_'+('spread' if spread else 'fixed')
                    initial=[.8,.6,np.log(.5),1]+([1.5] if spread else [])
                    bounds=[(-10,10),(-5,5),(-4,3),(-4,4)]+([(-10,10)] if spread else [])
                    fit=optimize.minimize(lambda p:-np.log(np.maximum(_ref_mass(s[first],p,family,mechanism,feature,True),1e-300)).mean(),initial,method='L-BFGS-B',bounds=bounds)
                    assert fit.success
                    out[name]={'parameters':fit.x.tolist(),'first_nll':float(fit.fun),'second_nll':float(-np.log(np.maximum(_ref_mass(s[~first],fit.x,family,mechanism,feature,True),1e-300)).mean())}
    return out


def _ref_inverse(s,parameters,mechanism='truncate',anchor='book',width=.2,scale_multiplier=1.,prior_sd=4.,family='laplace'):
    bins=(s.us.to_numpy()//round(width*1e6)).astype(int);fold=s.fold.to_numpy()
    group=2*bins+fold;n=2*round(6000/width);count=np.bincount(group,minlength=n)
    base=s.groupby(bins).mid.first().reindex(np.arange(n//2)).fillna(0).to_numpy()
    sg=np.where(s.Side.eq('B'),1.,-1.);price=s.Price.to_numpy();mid=s.mid.to_numpy()
    h,alpha,logscale,vary=parameters[:4]
    h=h+(parameters[4]*s.state.to_numpy() if len(parameters)>4 else 0)
    scale=scale_multiplier*np.exp(logscale+vary*s.state.to_numpy())
    d=sg*(mid-price);c=1-s.spread.to_numpy()/2;onboundary=d==c
    grid=np.arange(-16,16.01,.25);likelihood=np.empty((n,len(grid)))
    def mass(offset):
        reference=(mid if anchor=='book' else base[bins])+offset
        mu=h+sg*(mid-reference);lo=(d-.5-mu)/scale;hi=(d+.5-mu)/scale
        upper=_ref_cdf(hi,family);interval=np.where(lo>0,_ref_cdf(-lo,family)-_ref_cdf(-hi,family),upper-_ref_cdf(lo,family))
        if mechanism=='clamp':return np.where(onboundary,upper,interval)
        return interval/np.maximum(_ref_cdf((mu-c+.5)/scale,family),1e-300)
    for k,offset in enumerate(grid):
        likelihood[:,k]=np.bincount(group,weights=np.log(np.maximum(mass(offset),1e-300)),minlength=n)
    posterior=likelihood-grid[None,:]**2/(2*prior_sd**2)
    posterior=np.exp(posterior-special.logsumexp(posterior,axis=1)[:,None])
    opposite=group^1;predictive=np.zeros(len(s));posterior_mean=posterior@grid
    for k,offset in enumerate(grid):predictive+=posterior[opposite,k]*mass(offset)
    valid=(count[opposite]>=3)&(count[group]>=3);first=s.Time.to_numpy()<3000
    result={'n':int(valid.sum()),'first_nll':float(-np.log(np.maximum(predictive[valid&first],1e-300)).mean()),
            'second_nll':float(-np.log(np.maximum(predictive[valid&~first],1e-300)).mean()),
            'posterior_edge_mass':float((posterior[count>=3,0]+posterior[count>=3,-1]).mean())}
    both=(count[::2]>=3)&(count[1::2]>=3)
    result['split_displacement_correlation']=float(np.corrcoef(posterior_mean[::2][both],posterior_mean[1::2][both])[0,1])
    joint=likelihood[::2]+likelihood[1::2]-grid[None,:]**2/(2*prior_sd**2)
    joint=np.exp(joint-special.logsumexp(joint,axis=1)[:,None]);state=joint@grid
    state[(count[::2]+count[1::2])<6]=np.nan
    return result,state


def _ref_baselines(s):
    first=s.Time.to_numpy()<3000;out={}
    for varying in [False,True]:
        fit=optimize.minimize(lambda p:-np.log(np.maximum(_ref_mass(s[first],p,'logistic','truncate','other_lean',varying),1e-300)).mean(),[1,0,-.5]+([1] if varying else []),bounds=[(-10,10),(0,0),(-4,3)]+([(-4,4)] if varying else []))
        out['regime_only' if varying else 'no_state']={'parameters':fit.x.tolist(),'first_nll':float(fit.fun),'second_nll':float(-np.log(np.maximum(_ref_mass(s[~first],fit.x,'logistic','truncate','other_lean',varying),1e-300)).mean())}
    k=np.where(s.Side.eq('B'),s.ask-1-s.Price,s.Price-s.bid-1);pos=k>0;sg=np.where(s.Side.eq('B'),1,-1)
    for feature in ['none','other_lean','previous_lean']:
        X=np.column_stack([np.ones(len(s)),s.state]+([] if feature=='none' else [sg*s[feature]]))
        def losses(p):
            a=X@p[:X.shape[1]];b=X@p[X.shape[1]:]
            return np.logaddexp(0,a)-(~pos)*a+pos*(np.logaddexp(0,-b)+(k-1)*np.logaddexp(0,b))
        fit=optimize.minimize(lambda p:losses(p)[first].mean(),np.zeros(2*X.shape[1]),method='BFGS');assert fit.success
        out['touch_hurdle_'+feature]={'parameters':fit.x.tolist(),'first_nll':float(losses(fit.x)[first].mean()),'second_nll':float(losses(fit.x)[~first].mean())}
    return out


def _ref_transfer(x,replay,s,lean,state,starts,ends):
    f=x[x.Lifespan.eq('F')&~x.meta].copy();binindex=(f.us.to_numpy()//200000-1).astype(int)
    good=(binindex>=0)&(binindex<len(state));i=np.clip(binindex,0,len(state)-1)
    L=lean.reindex(i).to_numpy();F=state[i]
    regime=s.groupby('bin').passive_state.first().reindex(i).to_numpy()
    sg=np.where(f.Side.eq('B'),1.,-1.);spread=f.spread.to_numpy();time=f.Time.to_numpy()
    good&=np.isfinite(np.column_stack([L,F,regime,spread])).all(1)&_without_quiet(time-2,time,starts,ends)
    result={}
    for target in ['buy','penetration_two']:
        y=(sg==1).astype(float) if target=='buy' else f.touchdist.ge(2).to_numpy().astype(float)
        featureL=L if target=='buy' else sg*L;featureF=F if target=='buy' else sg*F
        base=np.column_stack([np.ones(len(f)),featureL,regime,featureL*regime]+([] if target=='buy' else [abs(L),spread]))
        joint=np.column_stack([base,featureF,featureF*regime]+([] if target=='buy' else [abs(F)]))
        losses={};rows={}
        for label,X in [('lean',base),('lean_and_inverse',joint)]:
            train=good&(time<3000);test=good&(time>=3000)
            def objective(p):
                z=X[train]@p;pr=special.expit(z)
                return np.mean(np.logaddexp(0,z)-y[train]*z),X[train].T@(pr-y[train])/train.sum()
            fit=optimize.minimize(objective,np.zeros(X.shape[1]),jac=True,method='BFGS');assert fit.success
            z=X[test]@fit.x;loss=np.logaddexp(0,z)-y[test]*z;losses[label]=loss
            rows[label]={'coefficients':fit.x.tolist(),'second_log_loss':float(loss.mean()),'n_second':int(test.sum())}
        block=(time[test]//100).astype(int)-30;gain=losses['lean']-losses['lean_and_inverse']
        count=np.bincount(block,minlength=30);sums=np.bincount(block,weights=gain,minlength=30)
        weights=np.random.default_rng(9103).multinomial(30,np.full(30,1/30),size=256)
        rows['gain_interval']=np.quantile(weights@sums/(weights@count),[.025,.975]).tolist();result[target]=rows
    samples=np.asarray(replay['samples']);tm=samples[:,0];mid=samples[:,1:3].mean(1)
    t=(np.arange(len(state))+1)*.2
    def at(when):return mid[np.clip(np.searchsorted(tm,when+1e-8,side='right')-1,0,len(mid)-1)]
    L=lean.reindex(np.arange(len(state))).to_numpy();regime=s.groupby('bin').passive_state.first().reindex(np.arange(len(state))).to_numpy()
    momentum=at(t)-at(t-1);base=np.column_stack([np.ones(len(t)),L,regime,L*regime,momentum]);joint=np.column_stack([base,state,state*regime])
    for horizon in [.5,1,5]:
        y=at(t+horizon)-at(t);valid=np.isfinite(joint).all(1)&np.isfinite(y)&(t+horizon<tm[-1])&_without_quiet(t-1,t+horizon,starts,ends)
        train=valid&(t+horizon<3000);test=valid&(t>=3000);rows={}
        for label,X in [('lean',base),('lean_and_inverse',joint)]:
            beta=np.linalg.lstsq(X[train],y[train],rcond=None)[0]
            rows[label]={'coefficients':beta.tolist(),'second_mse':float(np.mean((y[test]-X[test]@beta)**2)),'n_second':int(test.sum())}
        result[f'future_mid_{horizon}']=rows
    return result


def _ref_validation(s,models):
    test=s.Time.to_numpy()>=3000;time=s.Time.to_numpy()[test];out={}
    for label,family,variant,better,worse in [('fixed_cushion','logistic','fixed','truncate','clamp'),('variable_cushion','laplace','spread','clamp','truncate')]:
        p=models[f'other_lean_{family}_{better}_{variant}']['parameters'];q=models[f'other_lean_{family}_{worse}_{variant}']['parameters']
        gain=np.log(_ref_mass(s[test],p,family,better,'other_lean',True))-np.log(_ref_mass(s[test],q,family,worse,'other_lean',True))
        block=(time//100).astype(int)-30;count=np.bincount(block,minlength=30);sums=np.bincount(block,weights=gain,minlength=30)
        weights=np.random.default_rng(9105).multinomial(30,np.full(30,1/30),size=256)
        out[label]={'favored_mechanism':better,'gain':float(gain.mean()),'block_interval':np.quantile(weights@sums/(weights@count),[.025,.975]).tolist()}
    p=models['other_lean_laplace_clamp_spread']['parameters'];boundary=s.copy();boundary['Price']=np.where(s.Side.eq('B'),s.ask-1,s.bid+1)
    probability=_ref_mass(boundary,p,'laplace','clamp','other_lean',True);rows=[];aligned=np.where(s.Side.eq('B'),1,-1)*s.other_lean.to_numpy()
    for name,mask in [('low',s.state<.2),('high',s.state>.6)]:
        for direction,selection in [('against',aligned<-1),('neutral',abs(aligned)<=1),('aligned',aligned>1)]:
            selected=test&mask&selection
            rows.append({'regime':name,'direction':direction,'n':int(selected.sum()),'boundary_probability':float(probability[selected].mean()),'observed_boundary':float(s.Price[selected].eq(boundary.Price[selected]).mean())})
    out['boundary_calibration']=rows
    binary=s.copy();binary['state']=s.state.gt(.4).astype(float)
    fixed=[1,.5,np.log(.5),np.log(2),1]
    out['simple_binary_candidate']={'parameters':fixed,'first_nll':float(-np.log(np.maximum(_ref_mass(binary[~test],fixed,'laplace','clamp','other_lean',True),1e-300)).mean()),'second_nll':float(-np.log(np.maximum(_ref_mass(binary[test],fixed,'laplace','clamp','other_lean',True),1e-300)).mean())}
    return out


def reference_statistics(x,replay):
    s,lean,starts,ends=_ref_features(x);models=_ref_placement_models(s);inverse={}
    for anchor,mechanism,family in [('book','clamp','laplace'),('book','truncate','laplace'),('absolute','clamp','laplace')]:
        inverse[f'{anchor}_{family}_{mechanism}'],_=_ref_inverse(s,models[f'other_lean_{family}_{mechanism}_spread']['parameters'],mechanism,anchor,family=family)
    causal=s.copy();causal['state']=causal.passive_state;first=causal.Time<3000
    initial=models['other_lean_laplace_clamp_spread']['parameters']
    fit=optimize.minimize(lambda p:-np.log(np.maximum(_ref_mass(causal[first],p,'laplace','clamp','other_lean',True),1e-300)).mean(),initial,method='L-BFGS-B',bounds=[(-10,10),(-5,5),(-4,3),(-4,4),(-10,10)]);assert fit.success
    causal_inverse,state=_ref_inverse(causal,fit.x,mechanism='clamp',family='laplace')
    small=x[x.Lifespan.eq('G')&x.Volume.le(20)&x.mid.notna()];cross=np.where(small.Side.eq('B'),small.Price>=small.ask,small.Price<=small.bid)
    assert not cross.any()
    return {'placement_n':len(s),'first_n':int(first.sum()),'second_n':int((~first).sum()),
            'support':{'complete_small_G':len(small),'crossing':int(cross.sum()),'improve_own_touch':int(np.where(small.Side.eq('B'),small.Price>small.bid,small.Price<small.ask).sum())},
            'models':models,'inverse_models':inverse,'baselines':_ref_baselines(s),'validation':_ref_validation(s,models),
            'causal_inverse':{'parameters':fit.x.tolist(),**causal_inverse},'causal_transfer':_ref_transfer(x,replay,s,lean,state,starts,ends)}


def _ref_self_check():
    for spread in [1,3,5]:
        for side in ['A','B']:
            sign=1 if side=='B' else -1;mid=100.5;bid=mid-spread/2;ask=mid+spread/2
            boundary=ask-1 if side=='B' else bid+1
            s=pd.DataFrame({'Side':[side]*201,'mid':[mid]*201,'spread':[spread]*201,'Price':boundary-sign*np.arange(201),
                            'other_lean':[2.]*201,'state':[.5]*201})
            for family in ['normal','laplace','logistic']:
                for mechanism in ['clamp','truncate']:
                    mass=_ref_mass(s,[1,.7,-.5,1],family,mechanism,'other_lean',True)
                    assert np.all(mass>=0) and np.isclose(mass.sum(),1,atol=1e-9)
    s['Side']='B';s['mid']=100.5;s['spread']=1.;s['Price']=100-np.arange(201);s['other_lean']=0.
    a=_ref_mass(s,[-2,0,np.log(.5)],'laplace','truncate')
    b=_ref_mass(s,[-6,0,np.log(.5)],'laplace','truncate')
    assert np.allclose(a,b,atol=1e-12)


def write_mechanism_figure(x, result):
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots

    fig=make_subplots(rows=2,cols=2,subplot_titles=[
        'Remaining passive sizes: background plus ladder mark components',
        'Cancellation likelihood on later birth cohorts',
        'Passive lean covariance across disjoint order subsets',
        'Immediate 15-lot orders: cancellation-time CDF'])
    mask=x.Lifespan.eq('G').to_numpy(copy=True)
    for chain in liquidity_chains(x):
        mask[chain]=False
    values=np.sort(x.Volume.to_numpy()[mask])
    q=np.unique(np.rint(np.geomspace(1,2000,180)))
    fit=result['liquidity']['hierarchical_scales']['fits']['2']
    counts=np.asarray(result['liquidity']['remaining_mixture']['all']['fitted_counts_bg_low_high_q15'])
    nodes,weights=leggauss(64)
    u=.75+(nodes+1)*.25
    cdfs=[stats.lognorm(1.79906,scale=14.2759).cdf(q+.5)]
    for median,sigma in zip(fit['scale_medians'],fit['scale_log_sd']):
        cdfs.append(stats.lognorm(sigma,scale=median).cdf((q[:,None]+.5)/u)@(weights/2))
    cdfs.append((q>=15).astype(float))
    for name,cdf in [('Observed',np.searchsorted(values,q,side='right')/len(values)),
                     ('Background only',cdfs[0]),('Fitted mixture',counts@np.asarray(cdfs)/counts.sum())]:
        fig.add_trace(go.Scatter(x=q,y=cdf,name=name,mode='lines'),row=1,col=1)
    fig.update_xaxes(type='log',title_text='Quantity',row=1,col=1)
    hazards=result['cancellation']['hazard_laws']
    fig.add_trace(go.Bar(x=['Age only','Birth state','Evolving state'],
                        y=[hazards[k]['first_to_second']['nll_per_order'] for k in ['age','birth','state']],
                        name='Negative log likelihood/order'),row=1,col=2)
    fig.update_yaxes(title_text='Nats/order; lower is better',row=1,col=2)
    rows=result['latent']['cross_proxy_covariance']['all']['covariances']
    for key,label in [('first','First half covariance'),('second','Second half covariance')]:
        fig.add_trace(go.Scatter(x=[r['lag'] for r in rows],y=[r[key] for r in rows],
                                mode='lines+markers',name=label),row=2,col=1)
    fig.update_xaxes(title_text='Lag (seconds)',row=2,col=1)
    cdf=result['immediate_quantity15']['lifetime_cdf']
    fig.add_trace(go.Scatter(x=cdf['seconds'],y=cdf['empirical'],name='Observed 15-lot lifetime'),row=2,col=2)
    fig.add_trace(go.Scatter(x=cdf['seconds'],y=stats.expon(scale=.6).cdf(cdf['seconds']),
                            name='Exponential mean 0.6 s'),row=2,col=2)
    fig.update_xaxes(title_text='Time to printed cancel (seconds)',row=2,col=2)
    fig.update_layout(template='plotly_white',height=900,width=1250,
                      title='Round 4 mechanism checks — exploratory fits on one tape',
                      legend=dict(orientation='h',y=-.18),margin=dict(b=180))
    path=Path(__file__).parent/'logs/round4-mechanisms.html'
    path.parent.mkdir(exist_ok=True)
    fig.write_html(path,include_plotlyjs=True)


def write_state_figure(result):
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots

    fig=make_subplots(rows=2,cols=2,subplot_titles=[
        'Arrivals encountering three prior identified provider orders',
        'Ordinary cancellation-count residual dispersion',
        'Alternative latent batch-scale families',
        'Price placement: varying the outward offset changes the ranking'])
    capacity=result['scheduler']['provider_capacity']
    controls=capacity['permutations']
    names=['Observed','Shuffle: price/side/10 s','Shuffle: price/side/depth/100 s']
    ranges=[controls[k]['range_atleast3_atleast4_mean'] for k in ['10s_depth_False','100s_depth_True']]
    values=[100*capacity['fraction_at_least_three']]+[50*(r[0][0]+r[1][0]) for r in ranges]
    fig.add_trace(go.Bar(x=names,y=values,name='Percent encountering ≥3 orders'),row=1,col=1)
    fig.update_yaxes(type='log',title_text='Percent; log scale',row=1,col=1)
    waves=result['cancellation_waves']['count_models']['ordinary']
    for key,label in [('timer','Timer baseline'),('state','Shared state'),('state_history','State + history')]:
        values=waves[key]['pearson_dispersion']
        fig.add_trace(go.Scatter(x=[.01,.1,1],y=[values[k] for k in ['0.01','0.1','1.0']],
                                name=label,mode='lines+markers'),row=1,col=2)
    fig.update_xaxes(type='log',title_text='Aggregation window (seconds)',row=1,col=2)
    fig.update_yaxes(title_text='Pearson dispersion; one is Poisson scale',row=1,col=2)
    fits=result['scale_dynamics']['scale_family_fits']
    for key,label in [('train_nll','First-half fit'),('second_nll','Second-half score')]:
        fig.add_trace(go.Bar(x=list(fits),y=[v[key] for v in fits.values()],name=label),row=2,col=1)
    fig.update_yaxes(title_text='Negative log mass / chain',row=2,col=1)
    fits=result['reference']['models']
    labels=['Fixed / clamp','Fixed / truncate','Variable / clamp','Variable / truncate']
    keys=['other_lean_laplace_'+m+'_'+s for s in ['fixed','spread'] for m in ['clamp','truncate']]
    fig.add_trace(go.Bar(x=labels,y=[fits[k]['second_nll'] for k in keys],
                        name='Second-half conditional price score'),row=2,col=2)
    fig.update_yaxes(title_text='Negative log mass / order',row=2,col=2)
    fig.update_layout(template='plotly_white',height=1000,width=1400,
                      title='Round 4 coupled-state checks — selected populations on one tape',
                      legend=dict(orientation='h',y=-.2),margin=dict(b=190))
    path=Path(__file__).parent/'logs/round4-state-statistics.html'
    path.parent.mkdir(exist_ok=True)
    fig.write_html(path,include_plotlyjs=True)


def self_check():
    joint_self_check()
    _liquidity_self_check()
    _latent_self_check()
    _rng_self_check()
    _sched_self_check()
    _wave_selfcheck()
    _scale_self_check()
    _ref_self_check()


def main():
    self_check()
    x,tape,replay,capture=load_native_observations(SchedulerCapture)
    assert np.all(replay['filled']<=x.Volume.to_numpy())
    g=x.Lifespan.eq('G').to_numpy()
    assert int(replay['filled'][g].sum())==int(replay['filled'][~g].sum())==7_707_294
    result={'native_replay':{'events':len(tape),'inserts':len(x),'executed_quantity':7_707_294},
            'liquidity':liquidity_mechanisms(x,replay,capture.features),
            'cancellation':cancellation_mechanisms(x,replay),
            'latent':latent_mechanisms(x,replay),
            'immediate_quantity15':immediate_mechanism(x,tape,replay),
            'scheduler':scheduler_statistics(x,replay,capture),
            'cancellation_waves':wave_statistics(x,replay),
            'scale_dynamics':scale_statistics(x,replay),
            'reference':reference_statistics(x,replay),
            'bounded_seed_search':seed_candidates(x.loc[~g&~x.meta,'Volume'].to_numpy())}
    print(json.dumps(result,indent=2,allow_nan=False))
    write_mechanism_figure(x,result)
    write_state_figure(result)


if __name__=='__main__':
    main()
