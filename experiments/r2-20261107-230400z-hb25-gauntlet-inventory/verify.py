"""Bounded consumer checks, not market edge evidence. Run from repository root."""
import importlib.util
import argparse
import ast
import hashlib
import json
import tempfile
from pathlib import Path
from simulator.models import OrderRequest, OrderStatus, OrderType, Side, PrivateOrderEvent, BookOrderView, OrderBookSnapshot
from simulator.strategy import StrategyContext
from simulator.simulator import ExchangeSimulator, SimulationConfig

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent

def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.InsertFairMM

BASE = load(HERE / 'baseline.py')
RESERVE = load(HERE / 'reserve.py')
SPARSE = load(HERE / 'sparse.py')

def attach(cls):
    s = cls(); sent = []; canceled = []
    def send(r):
        sent.append(r)
        return f'u{len(sent)}'
    s._attach_context(StrategyContext(send, canceled.append, lambda *_: None, lambda: 10000))
    return s, sent, canceled

def capacity_properties():
    count = 0
    for inv in range(-100,101,10):
        for sign in (-1,1):
            room = 100-sign*inv
            for pending in sorted({0,room//2,room}):
                for state in (0,1,2):
                    for action in ('quote','take','jump'):
                        s,sent,_=attach(RESERVE); s.inv=inv
                        if pending: s.orders['old']=[sign,98 if sign==1 else 103,pending,state,0]
                        if action=='quote': s._side(sign,100 if sign==1 else 101)
                        elif action=='take': s._take(sign,101 if sign==1 else 100,10000)
                        else: s._jtake(sign,101 if sign==1 else 100,10000)
                        assert sign*inv+pending+sum(r.quantity for r in sent)<=100
                        count+=1
    return count

def delayed_history(cls):
    s,sent,canceled=attach(cls)
    s.orders['old']=[1,99,100,1,0]
    s._side(1,100)
    # A match arrives before the 5ms cancellation acknowledgement.
    s.on_private_order_update(PrivateOrderEvent(timestamp_us=8000,order_id='old',status=OrderStatus.FILLED,filled_quantity=100,remaining_quantity=0,fill_price=99))
    replacement = list(s.orders)
    for oid in replacement:
        q=s.orders[oid][2]
        s.on_private_order_update(PrivateOrderEvent(timestamp_us=12000,order_id=oid,status=OrderStatus.FILLED,filled_quantity=q,remaining_quantity=0,fill_price=100))
    s.on_private_order_update(PrivateOrderEvent(timestamp_us=13000,order_id='old',status=OrderStatus.CANCELED))
    return {'inventory':s.inv,'submitted_lots':sum(r.quantity for r in sent),'cancel_requests':len(canceled)}

def sparse_callbacks():
    rows=[]
    for sign in (-1,1):
        for bid,ask in ((0,0),(100,0),(0,101)):
            s,sent,_=attach(SPARSE);s.inv=sign*150
            snap=OrderBookSnapshot(10000,[BookOrderView('1',Side.BUY,bid,100,'market')] if bid else [],[BookOrderView('2',Side.SELL,ask,100,'market')] if ask else [])
            s.on_order_book_change(snap,[])
            expected=bool(bid if sign==1 else ask)
            assert len(sent)==int(expected)
            if sent:
                assert sent[0].quantity==50
                assert sent[0].side==(Side.SELL if sign==1 else Side.BUY)
                # Repeated snapshot cannot duplicate the pending unwind.
                s.on_order_book_change(snap,[])
                assert len(sent)==1
                oid=s.unwind_id
                s.on_private_order_update(PrivateOrderEvent(timestamp_us=15000,order_id=oid,status=OrderStatus.CANCELED))
                s.on_order_book_change(snap,[])
                assert len(sent)==2
            rows.append({'inventory_sign':sign,'bid':bid,'ask':ask,'unwind_expected':expected})
    return rows

def engine_sparse(cls, sign, directory):
    class Seeded(cls):
        QUOTE=0; TAKE_TH=0; IMPJ_K=0
        def __init__(self):
            super().__init__(); self.seeded=False
        def on_order_book_change(self,snapshot,trades):
            if not self.seeded:
                if snapshot.bids and snapshot.asks:
                    self.seeded=True
                    self.b1,self.a1,self.now_cb=100,101,snapshot.timestamp_us
                    oid=self.send_order(OrderRequest(side=Side.BUY if sign==1 else Side.SELL,price=101 if sign==1 else 100,quantity=150,order_type=OrderType.IOC))
                    self.orders[oid]=[sign,101 if sign==1 else 100,150,0,1]
                return
            super().on_order_book_change(snapshot,trades)
    tape=directory/'sparse.csv'
    tape.write_text('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n0,Insert,1,B,150,100,G\n0,Insert,2,A,150,101,G\n' + f'0.006,Cancel,{1 if sign==1 else 2},,,,\n0.011,Cancel,99,,,,\n0.012,Insert,3,{"B" if sign==1 else "A"},150,{100 if sign==1 else 101},G\n0.020,Cancel,99,,,,\n')
    s=Seeded(); sim=ExchangeSimulator(s,SimulationConfig(max_position=100,max_potential_position=1000,position_breach_penalty_per_second=10000))
    result=sim.run(tape)
    assert result.inventory==s.inv
    return result.model_dump(mode='json')

def engine_capacity(cls, directory):
    class Retarget(cls):
        def __init__(self):
            super().__init__(); self.stage=0; self.peak_inventory=0
        def on_private_order_update(self,event):
            super().on_private_order_update(event)
            self.peak_inventory=max(self.peak_inventory,abs(self.inv))
        def on_order_book_change(self,snapshot,trades):
            if self.stage==0 and snapshot.bids and snapshot.asks:
                self.b1,self.a1=98,101
                self._side(1,99); self.stage=1
            elif self.stage==1 and snapshot.timestamp_us==6000:
                self._side(1,100); self.stage=2
    tape=directory/'capacity.csv'
    tape.write_text('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n0,Insert,1,B,100,98,G\n0,Insert,2,A,100,101,G\n0.006,Cancel,99,,,,\n0.008,Insert,3,A,100,99,F\n0.012,Insert,4,A,100,100,F\n0.020,Cancel,99,,,,\n')
    s=Retarget(); sim=ExchangeSimulator(s,SimulationConfig(max_position=100,max_potential_position=1000,position_breach_penalty_per_second=10000))
    result=sim.run(tape)
    assert result.inventory==s.inv
    record=result.model_dump(mode='json');record['peak_inventory']=s.peak_inventory
    return record

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--reference',action='store_true');args=parser.parse_args()
    assert ExchangeSimulator.__module__==('simulator.simulator' if args.reference else 'simulator._engine_native')
    report={'backend':ExchangeSimulator.__module__,'capacity_cases':capacity_properties(),'delayed_fill':{'baseline':delayed_history(BASE),'reserve':delayed_history(RESERVE)},'sparse_callbacks':sparse_callbacks()}
    assert report['delayed_fill']['baseline']['inventory']==200
    assert report['delayed_fill']['reserve']['inventory']==100
    with tempfile.TemporaryDirectory(prefix='inventory-synthetic-') as d:
        b=engine_capacity(BASE,Path(d)); r=engine_capacity(RESERVE,Path(d))
        assert b['peak_inventory']==200 and r['peak_inventory']==100
        assert b['inventory']==r['inventory']==100
        assert abs(b['breach_penalty']-50)<1e-8 and r['breach_penalty']==0
        report['capacity_engine']={'baseline':b,'reserve':r}
        report['sparse_engine']={}
        for sign in (-1,1):
            baseline=engine_sparse(BASE,sign,Path(d)); candidate=engine_sparse(SPARSE,sign,Path(d))
            assert baseline['inventory']==sign*150 and candidate['inventory']==sign*100
            assert abs(baseline['breach_penalty']-150)<1e-8
            assert abs(candidate['breach_penalty']-120)<1e-8
            report['sparse_engine'][str(sign)]={'baseline':baseline,'sparse':candidate}
    def contract(path):
        cls=next(n for n in ast.parse(path.read_text()).body if isinstance(n,ast.ClassDef))
        names={'_features','_features2','_ins','_hb','_vol'}
        methods={n.name:ast.dump(n) for n in cls.body if isinstance(n,ast.FunctionDef) and n.name in names}
        constants={n.targets[0].id:ast.dump(n.value) for n in cls.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ('COEF','INTERCEPT','COEF_HB','INTERCEPT_HB','COEF_V','INTERCEPT_V','FEATURE_NAMES','FSET')}
        return methods,constants
    baseline_contract=contract(HERE/'baseline.py')
    report['source']={}
    for name in ('baseline','reserve','sparse'):
        path=HERE/(name+'.py')
        assert contract(path)==baseline_contract
        report['source'][name]={'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'feature_methods_and_learned_literals_unchanged':True}
    class ReserveOff(RESERVE): RESERVE_CANCELS=0
    class SparseOff(SPARSE): SPARSE_UNWIND=0
    assert delayed_history(ReserveOff)==delayed_history(BASE)
    with tempfile.TemporaryDirectory(prefix='inventory-parity-') as d:
        assert engine_capacity(ReserveOff,Path(d))==engine_capacity(BASE,Path(d))
        for sign in (-1,1):
            assert engine_sparse(SparseOff,sign,Path(d))==engine_sparse(BASE,sign,Path(d))
    report['flags_disabled_parity']='passed'
    report['status']='passed'
    print(json.dumps(report,indent=2))

if __name__=='__main__': main()
