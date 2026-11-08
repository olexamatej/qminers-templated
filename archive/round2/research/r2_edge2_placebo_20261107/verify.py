"""Additional diagnostic neutrality and zero-pull source checks, no tuning."""
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from run import L,OUT,FOLDS,EXPECTED
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator,SimulationConfig

def check(k):
 fit=json.loads((L/'experiments/runs/20261107T183344112005Z-a7af836057c5/folds'/str(k)/'fit.json').read_text())
 cfg=SimulationConfig(public_depth=20,order_accept_delay_ms=5,max_position=100,max_potential_position=1000,position_breach_penalty_per_second=10000.)
 out={'fold':k}
 for label,p,seed in [('zero_pull',0.,0),('seed1',.7,1)]:
  s=load_strategy_from_file(str(OUT/'placebo.py'));s.COEF=tuple(fit['coef']);s.INTERCEPT=fit['intercept'];s.S2_PULL_P=p;s.S2_PULL_SEED=seed
  lo,hi=FOLDS[k-1];r=ExchangeSimulator(s,cfg).run(L/'data/round2.csv',start_us=lo,end_us=hi)
  if label=='zero_pull':assert round(r.pnl,2)==EXPECTED[k-1]
  else:assert r.model_dump()==json.loads((OUT/'results'/f'seed1-f{k}.json').read_text())['result']
  out[label]=dict(pnl=r.pnl,passed=True)
 return out
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=4) as pool: rows=list(pool.map(check,range(1,6)))
 (OUT/'verification.json').write_text(json.dumps(rows,indent=2)+'\n')
 print(json.dumps(rows))
