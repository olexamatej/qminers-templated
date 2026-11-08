from pathlib import Path
import importlib.util
import json, time, csv, hashlib
from collections import deque
import numpy as np
from scipy.special import ndtr
from simulator.simulator import ExchangeSimulator, SimulationConfig

P=Path('sprint/laneG')
start=time.time()
# Fit scheduled cancellation survival only from prefix; no future lifespan is exposed to callback.
insert={}; duration=[]; censored=[]
with Path('data/round3_train.csv').open() as f:
    for row in csv.DictReader(f):
        t=float(row['Time'])
        if t>=1350: break
        k=row['OrderId']
        if row['Operation']=='Insert' and row['Lifespan']=='G': insert[k]=t
        elif row['Operation']=='Cancel' and k in insert:
            duration.append(t-insert.pop(k))
censored=[1350-t for t in insert.values()]
# Kaplan-Meier survival, includes scheduled cancels after fills (not book disappearance).
d=np.array(duration); c=np.array(censored)
events=np.r_[np.ones(len(d)),np.zeros(len(c))]
order=np.argsort(np.r_[d,c]); ts=np.r_[d,c][order]; events=events[order]
risk=len(ts)-np.arange(len(ts)); surv=np.cumprod(1-events/risk)
def S(t):
    idx=np.searchsorted(ts,t,side='right')-1
    return np.where(idx<0,1.,surv[np.maximum(idx,0)])
ages=np.arange(2001)*.01
base=np.maximum(S(ages),1e-8)
lookup=np.array([np.clip(S(ages+h)/base,0,1) for h in (.3,.5)])
lookup[:,base<1e-6]=0
hazard={'fit_window_s':[0,1350],'scheduled_cancels':len(d),'right_censored':len(c),'median_s':float(np.median(d)),'age_bin_us':10000,'max_age_us':20000000,'horizons_s':[.3,.5],'survival_ratio':lookup.tolist()}
(P/'hazard.json').write_text(json.dumps(hazard))
spec=importlib.util.spec_from_file_location('laneG_c003','sprint/lane2/both-w0.5-f1.py')
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
names=['old200_ask_minus_bid','old300_ask_minus_bid','surv300_imb','surv500_imb','surv300_minus_qi','surv500_minus_qi','fresh100_qty_imb','fresh100_count_imb','touch_youth_imb']
class Recorder(m.HybridTakeReplace):
    def __init__(self):
        super().__init__(); self.ages={};self.mx=0;self.new=deque();self.t=[];self.mid=[];self.rows=[];self.last=-1000000;self.maxstate=0
    def on_order_book_change(self,snapshot,trades):
        self._fv_update(snapshot)
        now=snapshot.timestamp_us
        bids=[o for o in snapshot.bids if o.owner=='market']; asks=[o for o in snapshot.asks if o.owner=='market']
        current={};new=[];touch=[]
        for j,book in enumerate((bids,asks)):
            best=book[0].price if book else 0
            for o in book:
                k=int(o.order_id); first=self.ages.get(k,now);current[k]=first
                if k>self.mx:
                    new.append(k)
                    if o.price==best:self.new.append((now,j,o.quantity))
            touch.append([o for o in book if o.price==best])
        self.ages=current;self.maxstate=max(self.maxstate,len(current))
        if new:self.mx=max(self.mx,max(new))
        while self.new and self.new[0][0]<=now-100000:self.new.popleft()
        if not bids or not asks:return
        b,a=bids[0].price,asks[0].price
        if a<=b:return
        bq=sum(o.quantity for o in touch[0]);aq=sum(o.quantity for o in touch[1])
        bq2=sum(o.quantity for o in bids if o.price==b-1);aq2=sum(o.quantity for o in asks if o.price==a+1)
        pred,qi=self._features(now,b,a,bq,aq,bq2,aq2,len(touch[0]),len(touch[1]),trades)
        self.t.append(now);self.mid.append((a+b)*.5)
        if now-self.last<50000:return
        self.last=now
        old=np.zeros((2,2));ss=np.zeros((2,2));youth=[0.,0.]
        for j,book in enumerate(touch):
            for o in book:
                age=now-current[int(o.order_id)];q=o.quantity
                old[0,j]+=q*(age>=200000);old[1,j]+=q*(age>=300000)
                ss[:,j]+=q*lookup[:,min(2000,age//10000)]
                youth[j]+=q/(1+age/300000)
        frac=old[:,1]/aq-old[:,0]/bq
        si=(ss[:,0]-ss[:,1])/(ss[:,0]+ss[:,1]+1)
        fq=[0,0];fn=[0,0]
        for _,j,q in self.new:fq[j]+=q;fn[j]+=1
        x=[*frac,*si,*(si-qi),(fq[0]-fq[1])/(fq[0]+fq[1]+1),(fn[0]-fn[1])/(fn[0]+fn[1]+1),(youth[0]-youth[1])/(sum(youth)+1)]
        self.rows.append((now,pred+self.fv_signal,pred,self.fv_signal,qi,*x))
assert ExchangeSimulator.__module__=='simulator._engine_native'
r=Recorder(); config=SimulationConfig(public_depth=20,order_accept_delay_ms=5,max_position=100,max_potential_position=1000,position_breach_penalty_per_second=10000)
ExchangeSimulator(r,config).run(Path('data/round3_train.csv'))
t=np.array(r.t);mid=np.array(r.mid);rows=np.array(r.rows)
def at(q):return mid[np.searchsorted(t,q,side='right')-1]
y05=at(rows[:,0]+500000)-at(rows[:,0]+5000);y1=at(rows[:,0]+1000000)-at(rows[:,0]+5000)
train=(rows[:,0]>=10000000)&(rows[:,0]+1000000<1350000000)
test=(rows[:,0]>=1350000000)&(rows[:,0]+1000000<t[-1])
def corr(x,y):return float(np.corrcoef(x,y)[0,1]) if np.std(x)>0 else 0.
# Report both raw forecast error corr and partial correlation controlling C003 and current qi.
controls=np.c_[np.ones(len(rows)),rows[:,1],rows[:,4]]
result=[]
for j,name in enumerate(names):
    x=rows[:,5+j];beta=np.linalg.lstsq(controls[train],x[train],rcond=None)[0];xr=x-controls@beta
    coef=float(xr[train]@(y1[train]-rows[train,1])/(xr[train]@xr[train]+10))
    result.append(dict(feature=name,corr_05=corr(x[test],y05[test]),corr_1=corr(x[test],y1[test]),residual_corr_05=corr(x[test],y05[test]-rows[test,1]),residual_corr_1=corr(x[test],y1[test]-rows[test,1]),partial_corr_1=corr(xr[test],y1[test]-rows[test,1]),residualization=beta.tolist(),coef_1=coef))
record=dict(attribution='Dominik Huml · gpt-6.1-sol · high',elapsed_s=time.time()-start,n_train=int(train.sum()),n_oos=int(test.sum()),fit_window_s=[0,1350],oos_window_s=[1350,3600],sampling_us=50000,last_fit_label_us=int(max(rows[train,0]+1000000)),features=result,c003_corr_05=corr(rows[test,1],y05[test]),c003_corr_1=corr(rows[test,1],y1[test]),max_age_state=r.maxstate,baseline_source_sha256=hashlib.sha256(Path('sprint/lane2/both-w0.5-f1.py').read_bytes()).hexdigest())
np.savez_compressed(P/'observations.npz',rows=rows,y05=y05,y1=y1,train=train,test=test)
(P/'research.json').write_text(json.dumps(record,indent=2));print(json.dumps(record,indent=2),flush=True)
