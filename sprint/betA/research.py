from pathlib import Path
import importlib.util
import json,time
import numpy as np
from simulator.simulator import ExchangeSimulator,SimulationConfig
p=Path('sprint/betA')
spec=importlib.util.spec_from_file_location('betA_base',p/'strategy_base.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class Recorder(m.HybridTakeReplace):
    def __init__(self):
        super().__init__()
        self.times=[];self.mids=[];self.rows=[];self.sample_last=-1000000
    def on_order_book_change(self,snapshot,trades):
        self._r3_update(snapshot,trades)
        self._fv_update(snapshot)
        bids=[o for o in snapshot.bids if o.owner=='market']
        asks=[o for o in snapshot.asks if o.owner=='market']
        if not bids or not asks:return
        b,a=bids[0].price,asks[0].price
        if a<=b:return
        bq=sum(o.quantity for o in bids if o.price==b)
        aq=sum(o.quantity for o in asks if o.price==a)
        bq2=sum(o.quantity for o in bids if o.price==b-1)
        aq2=sum(o.quantity for o in asks if o.price==a+1)
        nb=sum(o.price==b for o in bids);na=sum(o.price==a for o in asks)
        now=snapshot.timestamp_us
        pred,_=self._features(now,b,a,bq,aq,bq2,aq2,nb,na,trades)
        mid=(b+a)/2
        self._vol(now,mid)
        self.times.append(now);self.mids.append(mid)
        if now-self.sample_last>=50000:
            self.rows.append((now,pred+self.fv_signal,pred,self.fv_signal,self.vol,*self.r3_x))
            self.sample_last=now
assert ExchangeSimulator.__module__=='simulator._engine_native'
r=Recorder();start=time.time()
config=SimulationConfig(public_depth=20,order_accept_delay_ms=5,max_position=100,max_potential_position=1000,position_breach_penalty_per_second=10000)
ExchangeSimulator(r,config).run(Path('data/round3_train.csv'))
t=np.array(r.times);mid=np.array(r.mids);rows=np.array(r.rows)
def at(q):return mid[np.searchsorted(t,q,side='right')-1]
y1=at(rows[:,0]+1000000)-at(rows[:,0]+5000)
y5=at(rows[:,0]+5000000)-at(rows[:,0]+5000)
np.savez_compressed(p/'observations.npz',rows=rows,y1=y1,y5=y5,last_time=t[-1])
names=json.loads((p/'features.json').read_text())
train=(rows[:,0]>=10000000)&(rows[:,0]+5000000<1350000000)
test=(rows[:,0]>=1350000000)&(rows[:,0]+5000000<t[-1])
def corr(a,b):return float(np.corrcoef(a,b)[0,1]) if np.std(a)>0 else 0.
result=[]
for j,name in enumerate(names):
    x=rows[:,5+j]
    coef=float(x[train]@(y1[train]-rows[train,1])/(x[train]@x[train]+10))
    result.append(dict(feature=name,coef_1s=coef,oos_corr=corr(x[test],y1[test]),residual_corr=corr(x[test],y1[test]-rows[test,1]),oos_corr_5s=corr(x[test],y5[test]),residual_corr_5s=corr(x[test],y5[test]-rows[test,1])))
record=dict(attribution={'member':'Dominik Huml','model':'gpt-6.1-sol','effort':'high'},elapsed_s=time.time()-start,n_train=int(sum(train)),n_oos=int(sum(test)),fit_window_s=[0,1350],oos_window_s=[1350,3600],sampling_us=50000,last_fit_label_us=int(max(rows[train,0]+5000000)),features=result,c003_oos_corr=corr(rows[test,1],y1[test]))
(p/'research.json').write_text(json.dumps(record,indent=2))
print(json.dumps(record,indent=2),flush=True)
