"""IOC-only full-tape hindsight replanning on actual conditional books."""
import argparse
import gc
import hashlib
import json
import pickle
import runpy
import sys
import time
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from max_gain import CONFIG, TAKER, forward_plan, sha256
from simulator.main import load_strategy_from_file
from simulator.models import OrderRequest, OrderStatus, OrderType, Side
from simulator.simulator import ExchangeSimulator, SimulationConfig

PARENT=runpy.run_path(str(Path(__file__).parent.parent/'r2-20261107-210700z-oracle-ioc/optimize.py'))


def depth(orders):
    levels={}
    for order in orders:
        if order.owner=='market':levels[order.price]=levels.get(order.price,0)+order.quantity
    result=[];total=0
    for price,qty in levels.items():
        result.append((price,qty));total+=qty
        if total>=2000 or len(result)>=12:break
    return result


def conditional_books(reference, tape, data):
    slots=tape['taker_slots'];wanted={i-1:j for j,(i,*_) in enumerate(slots)}
    books=[None]*len(slots);policy=load_strategy_from_file(reference)
    public=policy.on_order_book_change;index=-1;last={}
    def observe(snapshot,trades):
        nonlocal index,last
        index+=1
        if index in wanted:
            books[wanted[index]]=(depth(snapshot.bids),depth(snapshot.asks))
        last=snapshot
        public(snapshot,trades)
    policy.on_order_book_change=observe
    result=ExchangeSimulator(policy,SimulationConfig(**CONFIG)).run(data)
    assert all(x is not None for x in books)
    assert index+1==len(tape['T'])
    final=dict(bids=depth(last.bids),asks=depth(last.asks),last_trade=result.mark_price)
    ops=[(2*i,TAKER,(callback,*books[j])) for j,(i,callback,*_) in enumerate(slots)]
    return ops,final,result.model_dump(mode='json')


def densify(tape, spacing):
    import numpy as np
    times=tape['T']
    callbacks=np.searchsorted(times,times-5000,side='right')-1
    legal=(callbacks>=0) & (times[np.maximum(callbacks,0)]>np.r_[times[0],times[:-1]]-5000)
    legal[0]=False
    legal[1:] &= times[1:]!=times[:-1]
    selected={i:(i,c,b,a) for i,c,b,a in tape['taker_slots']}
    previous=-10**18
    for i in np.flatnonzero(legal):
        if times[i]-previous>=spacing:
            selected[int(i)]=(int(i),int(callbacks[i]),[],[]);previous=int(times[i])
    return dict(tape,taker_slots=[selected[i] for i in sorted(selected)])


def self_check():
    from types import SimpleNamespace
    book=[SimpleNamespace(owner='market',price=10,quantity=2),
          SimpleNamespace(owner='user',price=10,quantity=100),
          SimpleNamespace(owner='market',price=10,quantity=3),
          SimpleNamespace(owner='market',price=9,quantity=2000)]
    assert depth(book)==[(10,5),(9,2000)]
    PARENT['self_check']()
    import numpy as np
    small=dict(T=np.array([0,1000,7000,12000,20000]),taker_slots=[])
    dense=densify(small,5000)
    assert dense['taker_slots']
    for i,c,*_ in dense['taker_slots']:
        assert small['T'][i-1]<small['T'][c]+5000<=small['T'][i]



def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reference',type=Path,required=True)
    parser.add_argument('--data',type=Path,required=True)
    parser.add_argument('--round',required=True)
    parser.add_argument('--rescue-slip',type=int,default=0)
    parser.add_argument('--serial',action='store_true')
    parser.add_argument('--grid-us',type=int,default=0)
    parser.add_argument('--weights',type=float,nargs='+',default=[1.,1.5,2.,3.])
    args=parser.parse_args();self_check()
    assert ExchangeSimulator.__module__=='simulator._engine_native'
    assert sha256(args.data)=='88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'
    assert all(0<w<100 for w in args.weights)
    root=Path(__file__).parent;out=root/args.round;out.mkdir(exist_ok=False)
    with Path('/tmp/r2-oracle-dense-v1.pkl').open('rb') as f:tape=pickle.load(f)
    if args.grid_us:
        assert args.grid_us>=5000
        tape=densify(tape,args.grid_us)
    print('Collecting conditional books',str(args.reference),flush=True)
    ops,final,baseline=conditional_books(args.reference,tape,args.data)
    metadata=dict(reference=str(args.reference),reference_sha256=sha256(args.reference),baseline=baseline,
                  slots=len(ops),grid_us=args.grid_us,serial=args.serial,rescue_slip=args.rescue_slip,command=sys.argv,config=CONFIG,data_sha256=sha256(args.data),
                  script_sha256=sha256(Path(__file__)),member='LufyCZ',model='gpt-6.1-sol',effort='high')
    (out/'reference.json').write_text(json.dumps(metadata,indent=2)+'\n')
    print('Reference',baseline['pnl'],len(ops),'slots',flush=True)
    for weight in args.weights:
        gc.collect()
        start=time.monotonic();target=out/f'p{weight:g}';target.mkdir()
        store=PARENT['backward_ioc'](ops,final,tape['T'],1000,penalty_multiplier=weight)
        plan,alts=forward_plan(ops,store,1000)
        policy_class=PARENT['RecordedOracle']
        if args.serial:
            class SerialOracle(policy_class):
                def _predict(self,key,j,exclude=None):
                    return self.inv
                def on_order_book_change(self,snapshot,trades):
                    if self.orders:
                        self.idx+=1
                        return
                    super().on_order_book_change(snapshot,trades)
            policy_class=SerialOracle
        if args.rescue_slip:
            slip=args.rescue_slip
            class RescueOracle(policy_class):
                def __init__(self,*values):
                    super().__init__(*values)
                    self.close_ids=set()
                    self.rescuing=False
                    self.need_rescue=False
                def send_order(self,request):
                    sign=1 if request.side==Side.BUY else -1
                    expected=self.inv+sum(o['sign']*o['rem'] for o in self.orders.values())
                    closing=abs(expected)>100 and abs(expected+sign*request.quantity)<=100
                    oid=super().send_order(request)
                    if closing and not self.rescuing:self.close_ids.add(oid)
                    return oid
                def on_private_order_update(self,event):
                    closing=event.order_id in self.close_ids
                    super().on_private_order_update(event)
                    if event.status in (OrderStatus.FILLED,OrderStatus.CANCELED,OrderStatus.REJECTED):
                        self.close_ids.discard(event.order_id)
                        if closing and event.status==OrderStatus.CANCELED and abs(self.inv)>100:
                            self.need_rescue=True
                def on_order_book_change(self,snapshot,trades):
                    super().on_order_book_change(snapshot,trades)
                    if abs(self.inv)<=100:self.need_rescue=False
                    if self.need_rescue and not self.orders:
                        self.need_rescue=False
                        sign=-1 if self.inv>0 else 1
                        quantity=abs(self.inv)-100
                        price=max(1,self.last_bid-slip) if sign<0 else self.last_ask+slip
                        self.rescuing=True
                        try:
                            oid=self.send_order(OrderRequest(side=Side.BUY if sign>0 else Side.SELL,
                                price=price,quantity=quantity,order_type=OrderType.IOC))
                        finally:
                            self.rescuing=False
                        self._track(oid,kind='take',key=-1,sign=sign,rem=quantity)
            policy_class=RescueOracle
        policy=policy_class(ops,store,tape['T'],1000,plan,alts)
        result=ExchangeSimulator(policy,SimulationConfig(**CONFIG)).run(args.data)
        assert result.inventory==policy.inv
        source=target/'strategy.py';PARENT['export'](policy.schedule,source)
        check=ExchangeSimulator(load_strategy_from_file(source),SimulationConfig(**CONFIG)).run(args.data)
        assert check.model_dump()==result.model_dump()
        row=dict(weight=weight,result=result.model_dump(mode='json'),planning_value=float(store[0][1000]),
                 schedule_orders=len(policy.schedule),strategy_sha256=sha256(source),standalone_exact_parity=True,
                 elapsed_seconds=time.monotonic()-start,reference_sha256=metadata['reference_sha256'])
        (target/'result.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
        policy._ctx=None
        del store,policy
        gc.collect()

if __name__=='__main__':main()
