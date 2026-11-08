"""Native diagnostic replay; first subsequent public callback matures 1s fill marks.

This wrapper does not change strategy decisions. Group by last observed public regime,
not by a hindsight activation-time book. EOF-unmatured fills are excluded explicitly.
"""
import argparse,hashlib,json,time
from collections import defaultdict
from pathlib import Path
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator,SimulationConfig
R=Path(__file__).resolve().parents[3]
DATA=Path('/home/metju/qminers-templated/data/snapshots/88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4.csv')

def replay(source,start=None,end=None):
    assert ExchangeSimulator.__module__=='simulator._engine_native'
    strategy=load_strategy_from_file(source)
    engine=ExchangeSimulator(strategy,SimulationConfig(public_depth=20,max_position=100,max_potential_position=1000,position_breach_penalty_per_second=10000,order_accept_delay_ms=5))
    public,private=strategy.on_order_book_change,strategy.on_private_order_update
    pending=[];pi=0;mid=0.0;regime='warm';spread=0
    groups=defaultdict(lambda:{'lots':0,'matches':0,'matured_lots':0,'markout_sum':0.0})
    occupancy=defaultdict(int);last=0;inv=0;take_signals=0;no_room=0
    def accrue(now):
        nonlocal last
        if last:
            occupancy['total_us']+=now-last
            for threshold in [50,80,100]:
                if abs(inv)>=threshold:occupancy[f'abs_ge_{threshold}_us']+=now-last
        last=now
    def on_public(snapshot,trades):
        nonlocal mid,regime,spread,pi,take_signals,no_room
        now=snapshot.timestamp_us;accrue(now)
        bs=next((x.price for x in snapshot.bids if x.owner=='market'),None)
        ask=next((x.price for x in snapshot.asks if x.owner=='market'),None)
        if bs is not None and ask is not None:
            mid=(bs+ask)*.5;spread=ask-bs
            while pi<len(pending) and pending[pi][0]<=now:
                due,sign,price,qty,key=pending[pi];g=groups[key];g['markout_sum']+=sign*(mid-price)*qty;g['matured_lots']+=qty;pi+=1
            if pi>10000:del pending[:pi];pi=0
        public(snapshot,trades)
        regime='gated' if strategy.gated else 'calm'
        if spread<=strategy.TAKE_MAX_SPREAD and abs(strategy.pred)>spread*.5+(strategy.TAKE_TH_G if strategy.gated else strategy.TAKE_TH):
            take_signals+=1;sign=1 if strategy.pred>0 else -1
            if strategy.MAX_POS-sign*strategy.inv<=0:no_room+=1
    def on_private(event):
        nonlocal inv
        accrue(event.timestamp_us)
        o=strategy.orders.get(event.order_id)
        if o is not None and event.filled_quantity:
            sign=o[0];qty=event.filled_quantity;kind={0:'maker',1:'take',2:'unwind',3:'snipe'}.get(o[4],'unknown')
            key=f'{kind}/{regime}/spread{min(spread,3)}';g=groups[key];g['lots']+=qty;g['matches']+=1
            pending.append((event.timestamp_us+1000000,sign,event.fill_price,qty,key));inv+=sign*qty
        private(event)
    strategy.on_order_book_change=on_public;strategy.on_private_order_update=on_private
    started=time.monotonic();result=engine.run(DATA,start_us=start,end_us=end);runtime=time.monotonic()-started;accrue(engine.current_ts_us)
    points=engine.pnl_curve(result.pnl);peak=dd=0
    for ts,pnl in points:peak=max(peak,pnl);dd=max(dd,peak-pnl)
    for g in groups.values():g['markout_1s_per_lot']=g['markout_sum']/g['matured_lots'] if g['matured_lots'] else None
    return {'source_sha256':hashlib.sha256(Path(source).read_bytes()).hexdigest(),'dataset':DATA.stem,'backend':ExchangeSimulator.__module__,
            'interval':[start,end],'result':result.model_dump(mode='json'),'sampled_drawdown':dd,'runtime_s':runtime,'groups':dict(groups),
            'occupancy':dict(occupancy),'take_signal_callbacks':take_signals,'no_inventory_room_callbacks':no_room,
            'eof_unmatured_lots':sum(row[3] for row in pending[pi:]),'stats':strategy.stats(),
            'definitions':'1s marks use first subsequent public callback; last observed public regime/spread; excludes EOF-unmatured fills; callbacks are not unique opportunities'}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('out');p.add_argument('--start',type=int);p.add_argument('--end',type=int);a=p.parse_args()
    out=replay(a.source,a.start,a.end);Path(a.out).parent.mkdir(parents=True,exist_ok=True);Path(a.out).write_text(json.dumps(out,indent=2)+'\n')
    print(Path(a.source).name,out['result']['pnl'],out['result']['breach_penalty'],flush=True)
