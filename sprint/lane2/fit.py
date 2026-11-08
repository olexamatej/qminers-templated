from pathlib import Path
import importlib.util
import json
import numpy as np
from simulator.simulator import ExchangeSimulator, SimulationConfig

def load(path, name):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.HybridTakeReplace

Base=load('sprint/lane2/r2regime_fv.py','lane2_fv')
class Recorder(Base):
    def __init__(self):
        super().__init__()
        self.other=Base()
        self.other.FV_FILTER=True
        self.times=[]
        self.mids=[]
        self.rows=[]
        self.sample_last=-1000000
    def on_order_book_change(self,snapshot,trades):
        self._fv_update(snapshot)
        self.other._fv_update(snapshot)
        bids=[o for o in snapshot.bids if o.owner=='market']
        asks=[o for o in snapshot.asks if o.owner=='market']
        if not bids or not asks:
            return
        b,a=bids[0].price,asks[0].price
        if a<=b:
            return
        bq=sum(o.quantity for o in bids if o.price==b)
        aq=sum(o.quantity for o in asks if o.price==a)
        bq2=sum(o.quantity for o in bids if o.price==b-1)
        aq2=sum(o.quantity for o in asks if o.price==a+1)
        nb=sum(o.price==b for o in bids)
        na=sum(o.price==a for o in asks)
        now=snapshot.timestamp_us
        pred,_=self._features(now,b,a,bq,aq,bq2,aq2,nb,na,trades)
        mid=(b+a)/2
        self._vol(now,mid)
        self.times.append(now)
        self.mids.append(mid)
        if now-self.sample_last>=50000:
            self.rows.append((now,pred,self.vol,*self.fv_x,*self.other.fv_x))
            self.sample_last=now

assert ExchangeSimulator.__module__=='simulator._engine_native'
r=Recorder()
config=SimulationConfig(public_depth=20,order_accept_delay_ms=5,max_position=100,max_potential_position=1000,position_breach_penalty_per_second=10000)
ExchangeSimulator(r,config).run(Path('data/round3_train.csv'),end_us=1350000000)
t=np.array(r.times); mid=np.array(r.mids); rows=np.array(r.rows)
keep=(rows[:,0]+1000000<t[-1]) & (rows[:,0]>=10000000)
rows=rows[keep]
def at(q):
    return mid[np.searchsorted(t,q,side='right')-1]
y=at(rows[:,0]+1000000)-at(rows[:,0]+5000)
residual=y-rows[:,1]
fits={}
for filt in (0,1):
    x=rows[:,3+filt*4:7+filt*4]
    # Fixed ridge, through origin: only insertion feature contribution changes.
    coef=np.linalg.solve(x.T@x+10*np.eye(4),x.T@residual)
    fits[str(filt)]={'coef':coef.tolist(),'n':len(x),'corr':float(np.corrcoef(x@coef,y)[0,1]),'residual_corr':float(np.corrcoef(x@coef,residual)[0,1])}
print(json.dumps(fits,indent=2),flush=True)
p=Path('sprint/lane2')
(p/'fit.json').write_text(json.dumps({'fit_window_s':[0,1350],'sampling_us':50000,'horizon_us':1000000,'activation_us':5000,'last_feature_us':int(rows[-1,0]),'last_label_us':int(rows[-1,0]+1000000),'fits':fits},indent=2))
base=(p/'r2regime_fv.py').read_text()
grid=json.loads((p/'grid.json').read_text())['grid']
for item in grid:
    text=base.replace('    FV_MODE = 0  #',f"    FV_MODE = {1 if item['mode']=='take' else 3}  #",1)
    text=text.replace('    FV_WEIGHT = 1.0',f"    FV_WEIGHT = {item['weight']}",1)
    text=text.replace('    FV_FILTER = False',f"    FV_FILTER = {item['filter']}",1)
    text=text.replace('    FV_COEF = (0.0, 0.0, 0.0, 0.0)',f"    FV_COEF = {tuple(fits[str(int(item['filter']))]['coef'])}",1)
    (p/f"{item['cfg']}.py").write_text(text)
