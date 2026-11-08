"""Full-hindsight selection of measured IOC experts, scored by real execution."""
import argparse,json,pickle,runpy,sys
from bisect import bisect_right
from math import isclose
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from max_gain import CONFIG,sha256
from experiment_tools.attribution import resolve_attribution
from simulator.main import load_strategy_from_file
from simulator.models import OrderRequest,OrderStatus,OrderType,Side
from simulator.simulator import ExchangeSimulator,SimulationConfig
from simulator.strategy import BaseStrategy
PARENT=runpy.run_path(str(Path(__file__).resolve().parents[2]/'archive/round2/experiments/r2-20261107-210700z-oracle-ioc/optimize.py'))


def capture(path,data):
 s=load_strategy_from_file(path);send=s.send_order;orders={}
 def record(r):
  oid=send(r);orders[oid]=[s.event,1 if r.side==Side.BUY else -1,r.price,0];return oid
 def private(e):
  orders[e.order_id][3]+=e.filled_quantity
 s.send_order=record;s.on_private_order_update=private
 engine=ExchangeSimulator(s,SimulationConfig(**CONFIG));result=engine.run(data)
 inventory=0;targets=[]
 for index,sign,price,filled in orders.values():
  if filled:
   inventory+=sign*filled;targets.append((index,inventory,sign,price))
 assert inventory==result.inventory
 return targets,engine.pnl_curve(result.pnl),result.model_dump(mode='json')


class Targets(BaseStrategy):
 def __init__(self,commands,retries,slip):
  super().__init__();self.commands=commands;self.retries=retries;self.slip=slip
  self.event=-1;self.next=0;self.inv=0;self.orders={};self.schedule=[]
  self.target=0;self.sign=0;self.price=0;self.left=0;self.last_send=-10**18
 def on_order_book_change(self,snapshot,trades):
  self.event+=1;changed=False
  while self.next<len(self.commands) and self.commands[self.next][0]==self.event:
   _,self.target,self.sign,self.price=self.commands[self.next];self.next+=1
   self.left=self.retries+1;changed=True
  expected=self.inv+sum(o[0]*o[1] for o in self.orders.values());delta=self.target-expected
  if delta and self.left and (changed or self.now_us()-self.last_send>=5000):
   sign=1 if delta>0 else -1
   price=self.price if sign==self.sign and self.price else 0
   if not price or not changed:
    levels=snapshot.asks if sign>0 else snapshot.bids
    if not levels:return
    price=max(1,levels[0].price+sign*self.slip)
   request=OrderRequest(side=Side.BUY if sign>0 else Side.SELL,price=price,
                        quantity=abs(delta),order_type=OrderType.IOC)
   oid=self.send_order(request);self.orders[oid]=[sign,abs(delta)]
   self.schedule.append((self.event,sign,price,abs(delta)))
   self.last_send=self.now_us();self.left-=1
 def on_private_order_update(self,e):
  o=self.orders[e.order_id]
  if e.filled_quantity:self.inv+=o[0]*e.filled_quantity
  o[1]=e.remaining_quantity
  if e.status in (OrderStatus.FILLED,OrderStatus.CANCELED,OrderStatus.REJECTED):self.orders.pop(e.order_id)


def make_commands(experts,times,seconds):
 end=int(times[-1]);width=seconds*1000000;commands=[];chosen=[]
 for lo in range(int(times[0]),end+1,width):
  hi=min(end+1,lo+width)
  scores=[]
  for targets,curve,_ in experts:
   ts=[x[0] for x in curve]
   pnl=lambda t:curve[max(0,bisect_right(ts,t)-1)][1]
   scores.append(pnl(hi)-pnl(lo))
  which=int(np.argmax(scores));chosen.append(which)
  targets=experts[which][0];indices=[x[0] for x in targets]
  event=int(np.searchsorted(times,lo));last=bisect_right(indices,event-1)-1
  inventory=targets[last][1] if last>=0 else 0
  commands.append((event,inventory,0,0))
  commands.extend(t for t in targets if lo<=times[t[0]]<hi)
 assert all(commands[i][0]<=commands[i+1][0] for i in range(len(commands)-1))
 return commands,chosen


def check_time_alignment():
 times=np.array([67,1000067,2000067,3000067])
 first=([],[(67,0),(1000067,10),(2000067,10),(3000067,10)],{})
 second=([],[(67,0),(1000067,0),(2000067,20),(3000067,20)],{})
 _,chosen=make_commands([first,second],times,1)
 assert chosen[:2]==[0,1],chosen


def main():
 check_time_alignment()
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--references',type=Path,nargs='+',required=True)
 p.add_argument('--data',type=Path,required=True);p.add_argument('--label',required=True)
 p.add_argument('--seconds',type=int,nargs='+',default=[30,60,120,300]);a=p.parse_args()
 assert ExchangeSimulator.__module__=='simulator._engine_native'
 assert sha256(a.data)=='1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15'
 root=Path(__file__).parent/a.label;root.mkdir(exist_ok=False)
 (root/'request.json').write_text(json.dumps(dict(command=sys.argv,config=CONFIG,data_sha256=sha256(a.data),
   script_sha256=sha256(Path(__file__)),references={str(p):sha256(p) for p in a.references},
   attribution=resolve_attribution(Path(__file__).resolve().parents[2]).model_dump()),indent=2)+'\n')
 with Path('/tmp/r3-full-hindsight-tape-1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15.pkl').open('rb') as f:times=pickle.load(f)['T']
 experts=[]
 validated={}
 for f in sorted(root.parent.glob('splicing-*/expert-*.json')):
  d=json.loads(f.read_text());validated[d['sha256']]=d
 for i,reference in enumerate(a.references):
  prior=validated.get(sha256(reference))
  if prior is not None and 'targets' in prior:
   expert=(prior['targets'],prior['curve'],prior['result'])
  else:
   expert=capture(reference,a.data)
  experts.append(expert)
  # Single-expert control checks exact target conversion before mixing anything.
  known=validated.get(sha256(reference))
  if known is None:
   control=Targets(expert[0],0,20)
   result=ExchangeSimulator(control,SimulationConfig(**CONFIG)).run(a.data).model_dump()
  else:
   result=known['result']
  assert all(isclose(v,expert[2][k],rel_tol=0,abs_tol=1e-6) for k,v in result.items()),(reference,result,expert[2])
  (root/f'expert-{i}.json').write_text(json.dumps(dict(source=str(reference),sha256=sha256(reference),
        result=expert[2],curve=expert[1],targets=expert[0],control_reused=known is not None),indent=2)+'\n')
  print('Expert',i,reference,expert[2]['pnl'],flush=True)
 for seconds in a.seconds:
  commands,chosen=make_commands(experts,times,seconds)
  for retries in [0,2]:
   target=root/f'window-{seconds}-retry-{retries}';target.mkdir()
   policy=Targets(commands,retries,20)
   result=ExchangeSimulator(policy,SimulationConfig(**CONFIG)).run(a.data)
   assert policy.inv==result.inventory
   source=target/'strategy.py';PARENT['export'](policy.schedule,source)
   source.write_text(source.read_text().replace('Round 2','Round 3').replace('Round2HindsightIOC','Round3HindsightIOC'))
   assert source.stat().st_size <= 1024*1024
   check=ExchangeSimulator(load_strategy_from_file(source),SimulationConfig(**CONFIG)).run(a.data)
   assert check.model_dump()==result.model_dump()
   row=dict(seconds=seconds,retries=retries,chosen_experts=chosen,result=result.model_dump(mode='json'),
        strategy_sha256=sha256(source),standalone_exact_parity=True)
   (target/'result.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
