"""Local technical timing only; fixed-R1 candidate, locked R2 train, no logs."""
import hashlib,json,os,pathlib,resource,sys,time
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator,SimulationConfig
root=pathlib.Path(__file__).resolve().parent
expected=sys.argv[1]
assert ExchangeSimulator.__module__==expected,(ExchangeSimulator.__module__,expected)
assert len(os.sched_getaffinity(0))==1
source=root/'candidate_vol21_r1fixed.py'
strategy=load_strategy_from_file(source)
config=SimulationConfig(public_depth=20,order_accept_delay_ms=5,max_position=100,max_potential_position=1000,position_breach_penalty_per_second=10000,show_progress=False)
sim=ExchangeSimulator(strategy=strategy,config=config)
start=time.perf_counter()
result=sim.run(pathlib.Path('/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/data/round2.csv'),start_us=67,end_us=3600000000)
elapsed=time.perf_counter()-start
assert sim.measured_events>1000000 and sim.last_event_us<3600000000
record=dict(backend=ExchangeSimulator.__module__,python=sys.version,affinity=sorted(os.sched_getaffinity(0)),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),start_us=67,end_us=3600000000,last_market_event_us=sim.last_event_us,measured_events=sim.measured_events,replay_wall_seconds=elapsed,max_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,config=config.model_dump(mode='json'),result=result.model_dump(mode='json'))
print(json.dumps(record,indent=2))
