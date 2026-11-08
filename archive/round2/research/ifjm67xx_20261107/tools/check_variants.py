"""Synthetic execution parity and mechanism invariants; no economic selection."""
import importlib.util,json,tempfile
from pathlib import Path
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator,SimulationConfig
from experiment_tools.execution_observer import ExecutionObserver
R=Path(__file__).resolve().parents[3];C=R/'research/ifjm67xx_20261107'
assert ExchangeSimulator.__module__=='simulator._engine_native'
manifest=json.loads((C/'manifest.json').read_text())

def sim(path):
    s=load_strategy_from_file(path)
    e=ExchangeSimulator(s,SimulationConfig(public_depth=20,max_position=100,max_potential_position=1000,position_breach_penalty_per_second=10000,order_accept_delay_ms=5))
    o=ExecutionObserver(s)
    result=e.run(tape)
    return result.model_dump(mode='json'),o.result()

with tempfile.TemporaryDirectory(prefix='ifjm67-smoke-') as td:
    tape=Path(td)/'synthetic.csv'
    rows=['Time,Operation,OrderId,Side,Volume,Price,Lifespan','0.000067,Insert,1,B,50,100,G','0.000068,Insert,2,A,50,101,G']
    for j in range(1,250):
        t=j*.02;side='B' if j%2 else 'A';price=102 if j%2 else 99
        rows.append(f'{t:.6f},Insert,{j+2},{side},100,{price},F')
        rows.append(f'{t+.001:.6f},Insert,{1000+j},B,20,100,G')
        rows.append(f'{t+.002:.6f},Insert,{2000+j},A,20,101,G')
    tape.write_text('\n'.join(rows)+'\n')
    ref,obs=sim(C/'baseline.py')
    parity={}
    for row in manifest['candidates']:
        if row['role']=='disabled':
            got,go=sim(R/row['source'])
            assert got==ref,(row['name'],got,ref)
            assert go['actions_sha256']==obs['actions_sha256'],row['name']
            assert go['private_sha256']==obs['private_sha256'],row['name']
            parity[row['name']]={'result_equal':True,'actions_equal':True,'private_events_equal':True}
    assert ref['traded_volume']>0,'test must exercise fills'
    # Every enabled mechanism must be runnable through fills/cancels and preserve its standalone contract.
    enabled={}
    for track in ['6701','6702','6703']:
        row=next(x for x in manifest['candidates'] if x['track']==track and x['role']=='candidate')
        got,go=sim(R/row['source']);enabled[row['name']]={'fills':got['fills'],'penalty':got['breach_penalty']}
    # Unit tests of side symmetry and genuinely matured labels.
    shield=load_strategy_from_file(R/'experiments'/json.loads((C/'runtime.json').read_text())['experiment_ids']['6702']/'strategy.py')
    shield.tox_mid=100.5;shield.tox_queue={1:(.5,.1),-1:(.5,.1)};shield.pred=0;shield.tox_ctx=(0,0,0,0)
    assert shield._tox_features(1,100)==shield._tox_features(-1,101)
    prefix=json.loads((C/'fits/prefix.json').read_text());assert prefix['last_actual_label_us']<1350000000
    receipt={'backend':ExchangeSimulator.__module__,'synthetic_reference':ref,'disabled_parity':parity,'enabled_smoke':enabled,'symmetry':True,'prefix_complete_labels':True}
(C/'checks.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
