"""Bounded replay of existing MLOFI and ridge-mid feature implementations; frozen TRAIN fit."""
from array import array
from concurrent.futures import ProcessPoolExecutor
import importlib.util
import json
from pathlib import Path
import sys
import time
import hashlib
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
BASE=ROOT/'research/train_eval_20261107'
SNAP=BASE/'imports/snapshots'
MLOFI=SNAP/'b4bddcb49484a7be420e79ad054beb7d9eeb32d6/finalization_tools/features.py'
RIDGE=SNAP/'9ce05c3a6a1259fb88c65a533f4150af4cfd631d/experiments/r1-20261107-125300z-ridge-mid-signal/features.py'
DATASET='362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940'
OUT=ROOT/'logs/train-eval-20261107/ml'

def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module

def sha(path):
    with Path(path).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()

def replay(split):
    from simulator.strategy import BaseStrategy
    from simulator.simulator import ExchangeSimulator,SimulationConfig
    assert ExchangeSimulator.__module__=='simulator._engine_native'
    start,end=(8661,7200000000) if split=='train' else (7200000000,9600000000)
    features=load(MLOFI,'ml_features');ridge=load(RIDGE,'ridge_features')
    class Observer(BaseStrategy):
        def __init__(self):
            super().__init__();self.ml=features.Features(3);self.state=ridge.FeatureState()
            self.mt=array('q');self.mm=array('d');self.mx=array('d')
            self.rt=array('q');self.rm=array('d');self.rx=array('d')
            self.next_grid=((start+99999)//100000)*100000
        def grid(self,until):
            while self.next_grid<until and self.next_grid<end:
                if self.state.ready():
                    self.rt.append(self.next_grid);self.rm.append(self.state.mid);self.rx.extend(self.state.vector(self.next_grid))
                self.next_grid+=100000
        def on_warmup(self,snapshot,trades):pass
        def on_order_book_change(self,snapshot,trades):
            ts=snapshot.timestamp_us;self.grid(ts)
            self.state.update(ts,snapshot,trades)
            value=self.ml.update(snapshot,trades)
            self.mt.append(ts)
            if value is None:self.mm.append(float('nan'));self.mx.extend([float('nan')]*15)
            else:
                b=max(o.price for o in snapshot.bids if o.owner=='market');a=min(o.price for o in snapshot.asks if o.owner=='market')
                self.mm.append((a+b)/2);self.mx.extend(value)
    obs=Observer();started=time.monotonic()
    engine=ExchangeSimulator(obs,SimulationConfig(public_depth=20,order_accept_delay_ms=5,max_position=100,max_potential_position=1000,position_breach_penalty_per_second=10000))
    engine.run(ROOT/'data/snapshots'/(DATASET+'.csv'),start_us=start,end_us=end)
    obs.grid(end)
    path=OUT/(split+'.npz')
    np.savez(path,mt=np.asarray(obs.mt),mm=np.asarray(obs.mm),mx=np.asarray(obs.mx).reshape(-1,15),rt=np.asarray(obs.rt),rm=np.asarray(obs.rm),rx=np.asarray(obs.rx).reshape(-1,8))
    print(split,'replayed',len(obs.mt),len(obs.rt),flush=True)
    return {'split':split,'interval_us':[start,end],'measured_events':engine.measured_events,'last_event_us':engine.last_event_us,'path':str(path),'sha256':sha(path),'seconds':time.monotonic()-started}

def samples(data,kind,horizon,split):
    t=data['mt' if kind=='mlofi' else 'rt'];mid=data['mm' if kind=='mlofi' else 'rm'];x=data['mx' if kind=='mlofi' else 'rx']
    edges=np.array([8661,2400000000,4800000000,7200000000] if split=='train' else [7200000000,9600000000])
    ends=edges[np.searchsorted(edges,t,side='right')]
    target=t+horizon
    j=np.searchsorted(t,target,side='right')-1
    safe=np.maximum(j,0)
    valid=(j>=0)&(target<ends)&np.isfinite(mid[safe])&np.isfinite(x).all(axis=1)
    if kind=='mlofi':
        origin=t+5000;i=np.searchsorted(t,origin,side='right')-1;ii=np.maximum(i,0)
        valid&=(i>=0)&(target-t[safe]<=10000)&(origin-t[ii]<=10000)&np.isfinite(mid[ii])
        y=mid[safe]-mid[ii]
    else:
        valid&=(t[safe]==target)&np.isfinite(mid)
        y=mid[safe]-mid
    return x[valid],y[valid]

def score(y,p):
    residual=float(np.sum((y-p)**2));variance=float(np.sum((y-y.mean())**2))
    return {'n':len(y),'mse':float(np.mean((y-p)**2)),'r2':1-residual/variance if variance else None,'correlation':float(np.corrcoef(y,p)[0,1]) if np.std(y)>0 and np.std(p)>0 else None}

def main():
    OUT.mkdir(parents=True,exist_ok=False)
    with ProcessPoolExecutor(max_workers=2) as pool:inputs=list(pool.map(replay,['train','eval']))
    train=np.load(OUT/'train.npz');evaluation=np.load(OUT/'eval.npz')
    results=[]
    for kind,horizons in [('mlofi',[55000]),('ridge-mid',[200000,1000000,5000000])]:
        for h in horizons:
            x,y=samples(train,kind,h,'train');xe,ye=samples(evaluation,kind,h,'eval')
            mean=x.mean(0);scale=x.std(0);scale[scale==0]=1;z=(x-mean)/scale;ze=(xe-mean)/scale
            intercept=float(y.mean());beta=np.linalg.solve(z.T@z+np.eye(x.shape[1]),z.T@(y-intercept))
            if kind=='mlofi':
                qi=float(z[:,0]@(y-intercept)/(z[:,0]@z[:,0]+1));qtrain=intercept+qi*z[:,0];qeval=intercept+qi*ze[:,0];qmodel={'standardized_coefficient':qi,'intercept':intercept}
            else:
                qcoef=np.polyfit(x[:,0],y,1);qtrain=np.polyval(qcoef,x[:,0]);qeval=np.polyval(qcoef,xe[:,0]);qmodel={'raw_coefficients':qcoef.tolist()}
            model={'mean':mean.tolist(),'scale':scale.tolist(),'coefficients':beta.tolist(),'intercept':intercept,'qi_model':qmodel,'alpha':1.0}
            result={'kind':kind,'horizon_us':h,'model':model,'train':{'ridge':score(y,z@beta+intercept),'qi':score(y,qtrain),'zero':score(y,np.zeros_like(y))},'eval':{'ridge':score(ye,ze@beta+intercept),'qi':score(ye,qeval),'zero':score(ye,np.zeros_like(ye))}}
            results.append(result);print(kind,h,'scored',flush=True)
    receipt={'schema':'train-eval-models-v1','status':'completed','dataset':DATASET,'backend':'simulator._engine_native','account_mode':'flat-cold-start-market-history-eof-drain-v1','intervals_us':{'train':[8661,7200000000],'eval':[7200000000,9600000000]},'execution_config':{'public_depth':20,'order_accept_delay_ms':5,'max_position':100,'max_potential_position':1000,'position_breach_penalty_per_second':10000},'source_sha256':{str(p.relative_to(ROOT)):sha(p) for p in [MLOFI,RIDGE,Path(__file__)]},'inputs':inputs,'results':results,'protocol':{'fit':'TRAIN-only mean/scale,intercept,ridge alpha1; exact frozen parameters for EVAL; TRAIN scores in-sample','mlofi':'Original Features(levels3) all callback rows in source order; original last-observation label mid(t+55ms)-mid(t+5ms),stale<=10ms;no grid downsampling','ridge_mid':'Original FeatureState,100ms grid after all equal-time events; exact target mid(g+h)-mid(g),h0.2/1/5s; original QI OLS baseline','adaptations':['Both feature states start cold per measured split; market book prefix reconstructed by native engine','TRAIN labels purged at common40min block boundaries; EVAL labels purged at9600s','Original ridge80min internal fit cut replaced by all TRAIN fit and frozen external EVAL','Grid terminal held state emitted to split end without future event','Prediction metrics only; no trading PnL or promotion claim'],'aliases':['r0-20261107-121533z-mlofi-increment','r0-20261107-123500z-mlofi-increment']}}
    (BASE/'ml-results.json').write_text(json.dumps(receipt,indent=2,allow_nan=False)+'\n')

if __name__=='__main__':main()
