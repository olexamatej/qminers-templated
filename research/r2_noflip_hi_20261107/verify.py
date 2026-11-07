"""Bounded F2 diagnostic and real-engine lifecycle verification; no WF search."""
import hashlib, importlib.util, json, os, time
from collections import deque
from pathlib import Path
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.main import load_strategy_from_file
from simulator.models import OrderRequest, OrderType, Side
L=Path('/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first')
HERE=Path(__file__).resolve().parent
BASE=L/'experiments/r2-20261107-193000z-information-first/variants/tsl0_volflag_off.py'
VAR=HERE/'tsl0_noflip_hi.py'
CFG=SimulationConfig(public_depth=20,order_accept_delay_ms=5,max_position=100,max_potential_position=1000,position_breach_penalty_per_second=10000.)
FIT=json.loads((L/'experiments/runs/20261107T200419379116Z-856547763c07/folds/2/fit.json').read_text())
def replay(path, overrides):
    s=load_strategy_from_file(path)
    s.COEF=tuple(FIT['coef']);s.INTERCEPT=FIT['intercept']
    for k,v in overrides.items():setattr(s,k,v)
    fills=[];orig=s.on_private_order_update
    vol=deque(); state=[0.,0.]; public=s.on_order_book_change
    def book(snapshot,trades):
        bids=[o.price for o in snapshot.bids if o.owner=='market']
        asks=[o.price for o in snapshot.asks if o.owner=='market']
        if bids and asks and asks[0]>bids[0]:
            mid=(bids[0]+asks[0])/2
            if state[0] and mid!=state[0]:
                d=abs(mid-state[0]);vol.append((snapshot.timestamp_us,d));state[1]+=d
            state[0]=mid
            while vol and vol[0][0]<=snapshot.timestamp_us-10000000:state[1]-=vol.popleft()[1]
        public(snapshot,trades)
    s.on_order_book_change=book
    def private(e):
        o=s.orders.get(e.order_id)
        if o and e.filled_quantity and o[4]<8:
            fills.append([e.timestamp_us,o[0],s.inv,e.filled_quantity,state[1]>21+1e-9])
        orig(e)
        assert all(o[2]>=0 for o in s.orders.values())
    s.on_private_order_update=private
    t=time.monotonic();r=ExchangeSimulator(s,CFG).run(L/'data/round2.csv',start_us=1800000032,end_us=2250000024)
    # Same timestamp/sign grouping used by Opus B flip.py.
    groups=[]
    for t0,sign,inv,q,flag in fills:
        if groups and groups[-1][:2]==[t0,sign]:groups[-1][3]+=q
        else:groups.append([t0,sign,inv,q,flag])
    exc=sum(max(0,q-abs(inv)) for _,sign,inv,q,flag in groups if flag and sign*inv<0)
    return dict(result=r.model_dump(mode='json'),passive_fill_events=len(fills),flip_excess_hi=exc,
                flip_events_hi=[dict(timestamp_us=t,sign=sign,inv_before=inv,quantity=q,excess=q-abs(inv)) for t,sign,inv,q,flag in groups if flag and sign*inv<0 and q>abs(inv)],runtime_s=time.monotonic()-t)
def synthetic():
    cls=type(load_strategy_from_file(VAR))
    results={}
    for sign in (-1,1):
      for fill,race in ((0,False),(3,False),(12,False),(3,True)):
        class Probe(cls):
          MAX_ORDERS=1
          def __init__(self):
            super().__init__();self.inv=-sign*10;self.vsum=22.;self.trace=[];self.mods=[]
          def on_order_book_change(self,snapshot,trades):
            t=snapshot.timestamp_us
            if t==0 and not self.orders:
              oid=self.send_order(OrderRequest(side=Side.BUY if sign==1 else Side.SELL,price=100,quantity=20,order_type=OrderType.LIMIT))
              self.orders[oid]=[sign,100,20,0,0];self.oid=oid
            if 6000<=t<=(11000 if race else 16000):self._side(sign,100,100,100,100)
            assert len(self.orders)<=1, (sign,fill,t,self.orders,self.inv)
            actual={o.order_id:o.quantity for book in (snapshot.bids,snapshot.asks) for o in book if o.owner=='user'}
            tracked={oid:o[2] for oid,o in self.orders.items() if o[3]!=0}
            assert actual==tracked,(actual,tracked)
            assert self.inv==-sign*10+sum(sign*x[2] for x in self.trace)
          def modify_order(self,oid,qty):
            assert self.orders[oid][3]!=2 and qty>0
            self.mods.append([self.now_us(),qty]);return super().modify_order(oid,qty)
          def on_private_order_update(self,e):
            before=self.inv;super().on_private_order_update(e)
            self.trace.append([e.timestamp_us,e.status.value,e.filled_quantity,e.remaining_quantity,before,self.inv])
            assert all(o[2]>=0 for o in self.orders.values())
        rows=['Time,Operation,OrderId,Side,Volume,Price,Lifespan','0,Insert,b,B,100,90,G','0,Insert,a,A,100,110,G','0.006,Insert,tick,B,1,89,G']
        if fill:rows.append(f'0.008,Insert,hit,{"A" if sign==1 else "B"},{fill},100,F')
        rows+=['0.011,Insert,tick2,B,1,88,G','0.016,Insert,tick3,B,1,87,G','0.022,Insert,tick4,B,1,86,G']
        if fill<10:rows.insert(-1,f'{"0.012" if race else "0.018"},Insert,hit2,{"A" if sign==1 else "B"},{10 if race else 10-fill},100,F')
        fixture=HERE/f'fixture_{sign}_{fill}_{int(race)}.csv';rows=rows[:1]+sorted(rows[1:],key=lambda r:float(r.split(',')[0]));fixture.write_text('\n'.join(rows)+'\n')
        s=Probe();ExchangeSimulator(s,CFG).run(fixture)
        if race:
            assert s.inv==sign*3 and not s.orders and not s.pending_modify
            assert any(x[0]==12000 and x[2]==10 and sign*x[4]<0 and sign*x[5]>0 for x in s.trace)
        elif fill<10:
            assert not s.orders and s.inv==0
            assert all(not (x[0]>=11000 and x[2] and sign*x[4]<0 and sign*x[5]>0) for x in s.trace)
        else:assert not s.pending_modify
        assert len(s.mods)==(2 if fill==3 else 1)
        results[f'{sign}/{fill}/race={race}']=dict(trace=s.trace,modifies=s.mods,pre_first_modify_cross_zero_fills=int(fill>10),before_corrective_modify_cross_zero_fills=int(race))
    # pending cancel excluded; newest first; takes excluded; no optimistic quantity change
    s=cls();s.inv=10;s.vsum=22;s.orders={'old':[-1,100,6,1,0],'new':[-1,100,8,1,0],'cancel':[-1,100,99,2,0],'take':[-1,100,3,1,8]}
    calls=[];s.modify_order=lambda oid,q:calls.append((oid,q));s._trim_noflip(-1)
    assert calls==[('new',4)] and s.orders['new'][2]==8
    caps=[]
    for inv,flag,enabled,expected in ((10,22,1,10),(0,22,1,100),(10,21,1,110),(10,22,0,110)):
        s=cls();s.inv=inv;s.vsum=flag;s.NOFLIP_HI=enabled
        sent=[];s.send_order=lambda request:sent.append(request.quantity) or 'new'
        s._side(-1,100,100,100,100)
        assert sent==[expected],(inv,flag,enabled,sent)
        caps.append(sent[0])
    s=cls();s.inv=10;s.vsum=22;s.orders={'cancel':[-1,100,10,2,0]}
    s.send_order=lambda request:(_ for _ in ()).throw(AssertionError('duplicate exposure'))
    s.modify_order=lambda *args:(_ for _ in ()).throw(AssertionError('modify pending cancel'))
    s._side(-1,100,100,100,100)
    results['unit_checks']={'caps':caps,'pending_cancel_reserved':True,'newest_first':True,'take_excluded':True}
    return results
if __name__=='__main__':
    assert ExchangeSimulator.__module__=='simulator._engine_native',ExchangeSimulator.__module__
    out={'attribution':{'member':'Dominik Huml','model':'gpt-6.1-sol','effort':'low'},'synthetic':synthetic(),'backend':ExchangeSimulator.__module__}
    for label,path,over in [('reference',BASE,{}),('disabled',VAR,{'NOFLIP_HI':0,'VOL_HI':0}),('candidate',VAR,{})]:
        out[label]=replay(path,over)
        (HERE/'verification.json').write_text(json.dumps(out,indent=2)+'\n')
        print(label,out[label],flush=True)
    assert out['reference']['result']==out['disabled']['result']
    out['exact_disabled_parity']=True
    assert out['reference']['flip_excess_hi']==18977
    out['mechanism_threshold_pass']=out['candidate']['flip_excess_hi']<=.15*18977
    out['candidate_fraction_of_18977']=out['candidate']['flip_excess_hi']/18977
    out['source_sha256']=hashlib.sha256(VAR.read_bytes()).hexdigest()
    out['data_sha256']=hashlib.sha256((L/'data/round2.csv').read_bytes()).hexdigest()
    assert out['data_sha256']=='88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'
    (HERE/'verification.json').write_text(json.dumps(out,indent=2)+'\n')
