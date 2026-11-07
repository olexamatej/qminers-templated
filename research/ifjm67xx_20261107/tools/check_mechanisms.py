"""Behavioral checks for reserved capacity and maturity of online labels."""
from pathlib import Path
from types import SimpleNamespace
import json
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator,SimulationConfig
R=Path(__file__).resolve().parents[3];C=R/'research/ifjm67xx_20261107';ids=json.loads((C/'runtime.json').read_text())['experiment_ids']
s=load_strategy_from_file(R/'experiments'/ids['6701']/'strategy.py');s.IOC_RESERVE=40
engine=ExchangeSimulator(s,SimulationConfig(max_position=100,max_potential_position=1000,position_breach_penalty_per_second=10000,order_accept_delay_ms=5))
s._side(1,100)
assert sum(o[2] for o in s.orders.values())==60
assert s.inv==0 and s.n_take==0
s._take(1,101,100)
assert sum(o[2] for o in s.orders.values() if o[4]==1)==100
assert s.inv==0
shield=load_strategy_from_file(R/'experiments'/ids['6702']/'strategy.py');shield.TOX_MODE=2
x=(1.0,.5,0,0,0,0,0,1,0,0);shield.tox_pending=[(1000000,1,100,x)]
snapshot=SimpleNamespace(bids=[],asks=[])
shield._tox_observe(999999,snapshot,[],101,100,102,100,100,0)
assert shield.tox_n==0 and shield.tox_w==[0,1,.6,0,0,0,0,0,0,0]
shield._tox_observe(1000000,snapshot,[],101,100,102,100,100,0)
assert shield.tox_n==1 and shield.tox_w!=[0,1,.6,0,0,0,0,0,0,0]
shield._tox_observe(1000001,snapshot,[],101,100,102,100,100,0)
assert shield.tox_n==1
out={'reserve40_passive_lots':60,'IOC_original_capacity':100,'no_automatic_target_trade':True,'online_no_future_label':True,'online_exactly_once':True}
(C/'mechanism-checks.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
