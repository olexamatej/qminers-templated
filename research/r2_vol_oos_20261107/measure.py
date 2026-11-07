"""Fixed-policy, sequential F4/F5 diagnostic. No writes to lead checkout."""
import sys, json, csv, hashlib, time
from collections import defaultdict, deque
from pathlib import Path
import numpy as np
L = Path('/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first')
sys.path.insert(0, str(L))
sys.path.insert(0, str(L / 'research/r2_information_first_20261107'))
from instrument import config, instrumented, FOLDS
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator
assert ExchangeSimulator.__module__ == 'simulator._engine_native'
assert str(L) in __import__('simulator').__file__
OUT = Path(__file__).resolve().parent
DATA = L / 'data/round2.csv'
STRATEGY = L / 'strategies/hybrid_mm_hb5.py'

class SendInstrument(instrumented(STRATEGY)):
    def __init__(self):
        super().__init__()
        self.sends = {}
        self.fill_ids = []
    def send_order(self, request):
        state = (self.now_us(), self.pred, self.inv, self.b1, self.a1)
        oid = super().send_order(request)
        self.sends[oid] = state
        return oid
    def on_private_order_update(self, event):
        if self.orders.get(event.order_id) is not None and event.filled_quantity and event.fill_price is not None:
            self.fill_ids.append(event.order_id)
        super().on_private_order_update(event)

def table(fold, labels, f, mid, t, hi):
    rows = []
    for key, mask in labels:
        row = dict(fold=fold, group=key, fills=int(mask.sum()), lots=int(f[mask,3].sum()))
        for h in (1,5):
            eligible = mask & (f[:,0] + h*1000000 <= min(hi-1,t[-1]))
            ix = np.searchsorted(t, f[eligible,0]+h*1000000, side='right')-1
            q = f[eligible,3]
            row[f'lots_{h}s'] = int(q.sum())
            row[f'mo_{h}s'] = float(np.sum(q*f[eligible,1]*(mid[ix]-f[eligible,2]))/q.sum()) if q.sum() else None
        rows.append(row)
    return rows

def main():
    data_hash = hashlib.file_digest(DATA.open('rb'),'sha256').hexdigest()
    assert data_hash == '88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'
    outputs=[]
    for fold in (4,5):
        lo,hi = FOLDS[fold-1]; assert hi<=3600000000
        raw=OUT/f'F{fold}'; raw.mkdir(exist_ok=False)
        fit_path=L/f'experiments/runs/20261107T183344112005Z-a7af836057c5/folds/{fold}/fit.json'
        fit=json.loads(fit_path.read_text())
        start=time.time(); s=SendInstrument()
        s.COEF=tuple(fit['coef']); s.INTERCEPT=fit['intercept']
        sim=ExchangeSimulator(s,config().model_copy(update={'trade_log_path':raw/'trades.csv'}))
        r=sim.run(DATA,start_us=lo,end_us=hi)
        plain_strategy=load_strategy_from_file(STRATEGY)
        plain_strategy.COEF=tuple(fit['coef']); plain_strategy.INTERCEPT=fit['intercept']
        plain=ExchangeSimulator(plain_strategy,config()).run(DATA,start_us=lo,end_us=hi)
        assert r.pnl == {4:13766.0,5:19036.0}[fold]
        assert r.model_dump()==plain.model_dump()
        f=np.frombuffer(s.r_fill,dtype=np.float64).reshape(-1,9)
        book=np.frombuffer(s.r_book,dtype=np.float64).reshape(-1,8)
        book=book[(book[:,1]>0)&(book[:,2]>book[:,1])]
        t=book[:,0]; mid=(book[:,1]+book[:,2])/2
        cum=np.r_[0,np.cumsum(np.abs(np.diff(mid)))]
        # Causal last callback at/before fill, as in F1-F3 diagnostic.
        ix=np.searchsorted(t,f[:,0],side='right')-1
        left=np.searchsorted(t,t-10000000,side='right')-1
        vol=cum-cum[np.maximum(left,0)]
        fv=vol[np.maximum(ix,0)]
        valid=(ix>=0) & (f[:,0]>=t[0]+10000000)
        passive=f[:,4]<8
        labels=[('low <=13',passive&valid&(fv<=13)),('middle (13,28]',passive&valid&(fv>13)&(fv<=28)),('high >28',passive&valid&(fv>28))]
        vt=table(fold,labels,f,mid,t,hi)
        assert len(s.fill_ids)==len(f)
        send=np.array([s.sends[oid] for oid in s.fill_ids])
        assert np.all(send[:,0]<=f[:,0])
        signed=f[:,1]*send[:,1]
        # Actual risk role immediately before each fill, including partial fills.
        before=f[:,5]; after=before+f[:,1]*f[:,3]
        flip=(before*after<0)
        reduce=(f[:,1]*before<0)&~flip
        increase=~(flip|reduce)
        bins=[('<=-.5',signed<=-.5),('(-.5,0]',(signed>-.5)&(signed<=0)),('(0,.5]',(signed>0)&(signed<=.5)),('>.5',signed>.5)]
        roles=defaultdict(deque)
        with (raw/'trades.csv').open() as stream:
            for tr in csv.DictReader(stream):
                for role in ('maker','taker'):
                    if tr[role+'_owner']=='user':
                        roles[(tr[role+'_order_id'],int(tr['timestamp_us']),int(tr['price']),int(tr['quantity']))].append(role)
        actual_maker=np.array([roles[(oid,int(row[0]),int(row[2]),int(row[3]))].popleft()=='maker' for oid,row in zip(s.fill_ids,f)])
        assert not any(roles.values())
        cal=table(fold,[(bn+' / '+kind+' / '+role,bm&km&rm) for bn,bm in bins for kind,km in [('maker',actual_maker),('taker',~actual_maker)] for role,rm in [('increase',increase),('reduce',reduce),('flip',flip)]],f,mid,t,hi)
        assert int(f[:,3].sum()) == r.traded_volume
        def write(name,header,rows):
            with (raw/name).open('w') as out:
                w=csv.writer(out);w.writerow(header);w.writerows(rows)
        write('sends.csv',['order_id','send_us','pred','inv','b1','a1'],[(oid,*state) for oid,state in s.sends.items()])
        write('fills.csv',['order_id','t_us','sign','price','qty','kind','inv_before','pred_at_fill','b1','a1'],[(oid,*row) for oid,row in zip(s.fill_ids,f)])
        (raw/'result.json').write_text(json.dumps(r.model_dump(),indent=2))
        (raw/'plain_result.json').write_text(json.dumps(plain.model_dump(),indent=2))
        row=dict(fit_path=str(fit_path),fit_sha256=hashlib.sha256(fit_path.read_bytes()).hexdigest(),fit=fit,fold=fold,window=[lo,hi],pnl=r.pnl,neutral=True,vol=vt,calibration=cal,pass_prediction=vt[2]['mo_1s']<vt[0]['mo_1s'] and vt[2]['mo_5s']<vt[0]['mo_5s'],warmup_excluded_passive_lots=int(f[passive&~valid,3].sum()),runtime_s=time.time()-start,engine_final_us=sim.current_ts_us,last_event_us=sim.last_event_us)
        outputs.append(row)
        (OUT/'results.json').write_text(json.dumps(dict(data_sha256=data_hash,strategy_sha256=hashlib.sha256(STRATEGY.read_bytes()).hexdigest(),backend=ExchangeSimulator.__module__,config=config().model_dump(mode='json'),folds=outputs),indent=2))
        print(json.dumps(row),flush=True)
if __name__=='__main__': main()
