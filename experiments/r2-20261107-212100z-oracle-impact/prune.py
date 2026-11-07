"""Remove actually losing flat-net-inventory excursions from an IOC hindsight schedule."""
import argparse,json,runpy,sys
from math import isclose
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from max_gain import CONFIG,sha256
from simulator.main import load_strategy_from_file
from simulator.models import OrderStatus,Side
from simulator.simulator import ExchangeSimulator,SimulationConfig
PARENT=runpy.run_path(str(Path(__file__).parent.parent/'r2-20261107-210700z-oracle-ioc/optimize.py'))

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--reference',type=Path,required=True)
 p.add_argument('--data',type=Path,required=True);p.add_argument('--label',required=True);a=p.parse_args()
 assert ExchangeSimulator.__module__=='simulator._engine_native'
 assert sha256(a.data)=='88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'
 policy=load_strategy_from_file(a.reference);original=policy.send_order;private=policy.on_private_order_update
 state=dict(inv=0,cash=0,penalty=0.,last=0,active=None);orders={};cycles=[]
 def send(request):
  oid=original(request);orders[oid]=dict(index=policy.event,sign=1 if request.side==Side.BUY else -1,
       price=request.price,filled=0,start=None);return oid
 def observe(e):
  state['penalty']+=(e.timestamp_us-state['last'])*.01*(abs(state['inv'])>100);state['last']=e.timestamp_us
  o=orders[e.order_id]
  if o['start'] is None:o['start']=(state['inv'],state['cash'],state['penalty'])
  if e.filled_quantity:
   o['filled']+=e.filled_quantity;state['inv']+=o['sign']*e.filled_quantity
   state['cash']-=o['sign']*e.filled_quantity*e.fill_price
  if e.status in (OrderStatus.FILLED,OrderStatus.CANCELED,OrderStatus.REJECTED):
   before,cash,penalty=o['start']
   if state['active'] is None and abs(before)<=100 and abs(state['inv'])>100:
    state['active']=(before,cash,penalty,o['index'])
   if state['active'] is not None:
    anchor,cash,penalty,first=state['active']
    if state['inv']==anchor:
     cycles.append(dict(first=first,last=o['index'],pnl=state['cash']-cash-(state['penalty']-penalty)))
     state['active']=None
  private(e)
 policy.send_order=send;policy.on_private_order_update=observe
 result=ExchangeSimulator(policy,SimulationConfig(**CONFIG)).run(a.data)
 assert state['inv']==result.inventory and state['cash']==result.cash
 # Every tested reference ends flat, so penalty accumulation through its last fill is complete.
 assert state['inv']==0 and abs(state['penalty']-result.breach_penalty)<1e-4
 exact=[(o['index'],o['sign'],o['price'],o['filled']) for o in orders.values() if o['filled']]
 losing=sorted([c for c in cycles if c['pnl']<0],key=lambda x:x['pnl'])
 root=Path(__file__).parent/a.label;root.mkdir(exist_ok=False)
 (root/'request.json').write_text(json.dumps(dict(command=sys.argv,reference_sha256=sha256(a.reference),
      baseline=result.model_dump(mode='json'),cycles=cycles,losing=losing,config=CONFIG,
      member='LufyCZ',model='gpt-6.1-sol',effort='high'),indent=2)+'\n')
 print('Cycles',len(cycles),'losing',len(losing),'loss',sum(c['pnl'] for c in losing),flush=True)
 for count in sorted({min(k,len(losing)) for k in (0,1,2,4,8,len(losing))}):
  removed=losing[:count]
  edited=[r for r in exact if not any(c['first']<=r[0]<=c['last'] for c in removed)]
  target=root/f'omit-{count}';target.mkdir();source=target/'strategy.py';PARENT['export'](edited,source)
  check=ExchangeSimulator(load_strategy_from_file(source),SimulationConfig(**CONFIG)).run(a.data)
  if count==0:
   assert all(isclose(v,result.model_dump()[k],rel_tol=0,abs_tol=1e-6) for k,v in check.model_dump().items())
  row=dict(omitted_cycles=count,result=check.model_dump(mode='json'),strategy_sha256=sha256(source))
  (target/'result.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
