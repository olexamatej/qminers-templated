"""Build M01 matched FIFO action labels from locked Round 3 TRAIN only."""
from array import array
import hashlib,json,sys,time
from pathlib import Path
from math import log1p,tanh
import numpy as np
ROOT=Path(__file__).resolve().parents[2];HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(HERE))
from shadow import Probe
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator,SimulationConfig
DATA='1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15'

class Labels:
    def __init__(self,parent,events):
        self.parent=parent;self.events=iter(events);self.pending=[];self.previous=None
        self.clock=0;self.last={1:-100000,-1:-100000};self.rows=[];self.missing=0
        self.counts={'opportunities':0,'censored':0,'unmatured':0,'filled_touch':0,'filled_improve':0}
        original=parent.on_order_book_change
        parent.now_us=lambda:self.clock
        parent._take=lambda *args:None
        parent._unwind=lambda *args:None
        parent._side=self.offer
        self.original=original
        parent.on_order_book_change=self.callback
    def offer(self,sign,target,touch,lo,hi):
        s=self.snapshot;now=self.clock
        if not target or sign*(target-touch)<0 or now-self.last[sign]<100000:return
        bids=[o for o in s.bids if o.owner=='market'];asks=[o for o in s.asks if o.owner=='market']
        if not bids or not asks or asks[0].price-bids[0].price<2:return
        same=bids if sign>0 else asks
        qty=sum(o.quantity for o in same if o.price==touch)
        x=[sign*self.parent.pred,sign*self.parent.fv_signal,asks[0].price-bids[0].price,
           log1p(qty),log1p(qty),tanh(sign*self.parent.flow_sums[2]/1000)]
        self.pending.append(dict(t=now,x=x,sign=sign,probes=[Probe(sign,touch,now),Probe(sign,touch+sign,now)]))
        self.last[sign]=now;self.counts['opportunities']+=1
    def callback(self,s,trades):
        self.snapshot=s;now=s.timestamp_us;self.clock=now;e=next(self.events)
        assert e.timestamp_us==now,(e.timestamp_us,now)
        for row in self.pending:
            for p in row['probes']:
                if not p.active and p.activation<=now:
                    p.activate(self.previous)
                if p.active:
                    # Detect unsupported depth before updating this event's shadow.
                    same=self.previous.bids if p.sign>0 else self.previous.asks
                    if same and p.quantity and now<p.expiry and p.sign*(same[0].price-p.price)>=20:p.censored=True
                    p.event(now,e.operation.value,e.order_id,1 if e.side and e.side.value=='B' else -1,
                            e.price or 0,e.volume or 0,s)
        # Endpoint is the last snapshot at/before t+1s. Mature strictly after it.
        remaining=[]
        for row in self.pending:
            if now>row['t']+1000000:
                prev=self.previous;bs=[o.price for o in prev.bids if o.owner=='market'];as_=[o.price for o in prev.asks if o.owner=='market']
                if not bs or not as_ or as_[0]<=bs[0] or any(p.censored for p in row['probes']):self.counts['censored']+=1
                else:
                    mid=(bs[0]+as_[0])/2;p0,p1=row['probes']
                    self.rows.append([row['t'],row['sign'],*row['x'],p0.value(mid),p1.value(mid),100-p0.quantity,100-p1.quantity,prev.timestamp_us])
                    self.counts['filled_touch']+=bool(p0.fills);self.counts['filled_improve']+=bool(p1.fills)
            else:remaining.append(row)
        self.pending=remaining
        self.original(s,trades);self.previous=s

def main():
    assert ExchangeSimulator.__module__=='simulator._engine_native'
    from experiment_tools.attribution import resolve_attribution
    attr=resolve_attribution(ROOT).model_dump();print('attribution:',attr,flush=True)
    data=ROOT/'data/snapshots'/f'{DATA}.csv'
    assert hashlib.sha256(data.read_bytes()).hexdigest()==DATA
    parent=load_strategy_from_file(HERE/'baseline.py')
    events=ExchangeSimulator.iter_backtest(data,end_us=3600000000)
    labels=Labels(parent,events)
    config=SimulationConfig(public_depth=20,max_position=100,max_potential_position=1000,position_breach_penalty_per_second=10000.,order_accept_delay_ms=5)
    started=time.monotonic();sim=ExchangeSimulator(parent,config);sim.run(data,start_us=0,end_us=3600000000)
    labels.counts['unmatured']=len(labels.pending)
    a=np.array(labels.rows,dtype=float).reshape(-1,13)
    np.savez_compressed(HERE/'dataset.npz',rows=a)
    meta=dict(dataset=DATA,scope='train-only',end_exclusive_us=3600000000,attribution=attr,counts=labels.counts,rows=len(a),runtime_seconds=time.monotonic()-started,
      columns=['decision_us','sign','forecast','fv','spread','queue_log','touch_log','flow','touch_value','improve_value','touch_filled','improve_filled','reference_us'],
      source_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [HERE/'baseline.py',HERE/'dataset.py',HERE/'shadow.py',HERE/'PROTOCOL.md']},artifact_sha256=hashlib.sha256((HERE/'dataset.npz').read_bytes()).hexdigest())
    (HERE/'dataset.json').write_text(json.dumps(meta,indent=2)+'\n');print(json.dumps(meta),flush=True)
if __name__=='__main__':main()
