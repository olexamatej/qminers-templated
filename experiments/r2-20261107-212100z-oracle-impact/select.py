"""Cost-aware full-hindsight expert-path selection, validated by actual IOC replay."""
import argparse,json,runpy,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from max_gain import CONFIG,sha256
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator,SimulationConfig
BASE=runpy.run_path(str(Path(__file__).parent/'splice.py'))


def choose(scores,inventory,cost,fixed):
    count,periods=scores.shape
    value=scores[:,0].copy();parents=np.zeros((periods,count),dtype=np.int16)
    for t in range(1,periods):
        penalty=cost*np.abs(inventory[:,t,None]-inventory[None,:,t])+fixed*(~np.eye(count,dtype=bool))
        if cost>=1e6:
            penalty=np.where(inventory[:,t,None]==inventory[None,:,t],penalty,np.inf)
        paths=value[None,:]-penalty
        parents[t]=np.argmax(paths,axis=1)
        value=np.max(paths,axis=1)+scores[:,t]
    selected=np.empty(periods,dtype=int);selected[-1]=np.argmax(value)
    for t in range(periods-1,0,-1):selected[t-1]=parents[t,selected[t]]
    return selected


def self_check():
    BASE['check_time_alignment']()
    scores=np.array([[3.,3.,0.],[0.,0.,10.]])
    inv=np.array([[0,100,100],[0,-100,-100]])
    assert choose(scores,inv,0.,0.).tolist()==[0,0,1]
    assert choose(scores,inv,1.,0.).tolist()==[1,1,1]


def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--data',type=Path,required=True)
 p.add_argument('--experts',type=Path,required=True);p.add_argument('--label',required=True)
 p.add_argument('--seconds',type=int,default=1)
 p.add_argument('--costs',type=float,nargs='+',default=[.5,1,2,5])
 p.add_argument('--fixed',type=float,nargs='+',default=[0,250])
 a=p.parse_args();self_check()
 assert ExchangeSimulator.__module__=='simulator._engine_native'
 assert sha256(a.data)=='88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'
 experts=[json.loads(f.read_text()) for f in sorted(a.experts.glob('expert-*.json'))]
 assert len(experts)==5
 for e in experts:assert sha256(Path(e['source']))==e['sha256']
 import pickle
 with Path('/tmp/r2-oracle-dense-v1.pkl').open('rb') as f:times=pickle.load(f)['T']
 width=a.seconds*1000000;boundaries=np.arange(int(times[0]),int(times[-1])+1,width);events=np.searchsorted(times,boundaries)
 high=np.r_[boundaries[1:],int(times[-1])+1]
 scores=[];inventory=[]
 for e in experts:
  curve=np.array(e['curve']);target=np.array(e['targets'])
  at=lambda ts:curve[np.clip(np.searchsorted(curve[:,0],ts,side='right')-1,0,len(curve)-1),1]
  scores.append(np.round(at(high)-at(boundaries),2))
  ix=np.searchsorted(target[:,0],events,side='left')-1
  inventory.append(np.where(ix>=0,target[np.maximum(ix,0),1],0))
 scores=np.array(scores);inventory=np.array(inventory)
 out=Path(__file__).parent/a.label;out.mkdir(exist_ok=False)
 (out/'request.json').write_text(json.dumps(dict(command=sys.argv,expert_hashes=[e['sha256'] for e in experts],
   config=CONFIG,data_sha256=sha256(a.data),member='LufyCZ',model='gpt-6.1-sol',effort='high'),indent=2)+'\n')
 for cost,fixed in [(c,f) for f in a.fixed for c in a.costs]:
  selected=choose(scores,inventory,cost,fixed);commands=[]
  for t,which in enumerate(selected):
   targets=experts[which]['targets'];indices=[x[0] for x in targets]
   first=int(np.searchsorted(indices,events[t]));last=int(np.searchsorted(indices,np.searchsorted(times,high[t])))
   commands.append((int(events[t]),int(inventory[which,t]),0,0));commands.extend(targets[first:last])
  target=out/f'cost-{cost:g}-fixed-{fixed}';target.mkdir()
  policy=BASE['Targets'](commands,2,20)
  result=ExchangeSimulator(policy,SimulationConfig(**CONFIG)).run(a.data)
  assert policy.inv==result.inventory
  source=target/'strategy.py';BASE['PARENT']['export'](policy.schedule,source)
  check=ExchangeSimulator(load_strategy_from_file(source),SimulationConfig(**CONFIG)).run(a.data)
  assert check.model_dump()==result.model_dump()
  row=dict(cost=cost,fixed=fixed,seconds=a.seconds,switches=int(np.count_nonzero(np.diff(selected))),
   selected=selected.tolist(),result=result.model_dump(mode='json'),strategy_sha256=sha256(source),standalone_exact_parity=True)
  (target/'result.json').write_text(json.dumps(row,indent=2)+'\n')
  print(cost,fixed,row['switches'],result.pnl,result.inventory,flush=True)

if __name__=='__main__':main()
