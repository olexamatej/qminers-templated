"""Run one backend in a fresh process. Assertions are independent expected histories."""
import hashlib
from datetime import datetime, timezone
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LEAD = Path('/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first')

def worker():
    from simulator.simulator import ExchangeSimulator, SimulationConfig
    from probe_strategy import ProbeStrategy
    module = ExchangeSimulator.__module__
    assert module == ('simulator.simulator' if os.environ.get('QMINERS_PYTHON') == '1' else 'simulator._engine_native'), module
    results = {}
    for case in json.loads((ROOT/'expectations.json').read_text()):
        strategy = ProbeStrategy(case)
        sim = ExchangeSimulator(strategy, SimulationConfig(order_accept_delay_ms=5, public_depth=20,
                    max_position=100,max_potential_position=1000,position_breach_penalty_per_second=10000))
        result = sim.run(ROOT/'fixtures'/f'{case}.csv')
        trace = strategy.trace
        private = [x for x in trace if x['kind']=='private']
        fills = [x for x in private if x['filled_quantity']]
        def pub(t): return next(x for x in trace if x['kind']=='public' and x['time']==t)
        def user(t): return {x['order_id']:x['quantity'] for side in ('bids','asks') for x in pub(t)['book'][side] if x['owner']=='user'}
        def events(status): return [x for x in private if x['status']==status]
        def before_private_public(status,t):
            e = next(x for x in private if x['status']==status and x['time']==t)
            assert trace.index(e)<trace.index(pub(t))
        ids = strategy.ids
        if case=='latency':
            assert user(4999)=={}
            assert user(5000)=={ids[0]:3,ids[1]:4}
            assert user(10999)=={ids[0]:3,ids[1]:4}
            assert [(x['time'],x['order_id']) for x in events('accepted')]==[(5000,ids[0]),(5000,ids[1])]
            assert [(x['time'],x['order_id']) for x in events('canceled')]==[(11000,ids[0])]
            assert [(x['time'],x['remaining_quantity']) for x in events('modified')]==[(11000,2)]
            assert len(fills)==1 and fills[0]['order_id']==ids[1] and fills[0]['filled_quantity']==1
            assert user(11000)=={ids[1]:1}
            assert trace.index(events('modified')[0])<trace.index(fills[0])
            before_private_public('canceled',11000)
            before_private_public('accepted',5000)
        elif case=='pending_cancel':
            assert len(fills)==1 and fills[0]['time']==8000 and fills[0]['filled_quantity']==2
            assert len(events('rejected'))==1 and events('rejected')[0]['time']==11000
            assert not events('canceled') and result.inventory==2 and result.traded_volume==2
        elif case=='fifo':
            assert user(11999)=={ids[0]:4}
            assert len(events('modified'))==1 and events('modified')[0]['time']==12000
            trades=pub(12000)['trades']
            assert [(x['maker_order_id'],x['quantity']) for x in trades]==[('ahead',1),(ids[0],2)]
            assert any(x['order_id']=='behind' and x['quantity']==5 for x in pub(12000)['book']['bids'])
            assert len(fills)==1 and fills[0]['filled_quantity']==2
        elif case.startswith('ioc'):
            assert user(10999)=={ids[0]:2,ids[1]:2}
            assert len(fills)==1 and fills[0]['order_id']==ids[2] and fills[0]['filled_quantity']==3 and fills[0]['fill_price']==102
            assert len(events('canceled'))==2 and all(x['time']==11000 for x in events('canceled'))
            assert user(11000)=={} and result.inventory==3 and result.traded_volume==3 and result.cash==-306
            assert len(pub(11000)['trades'])==1
            assert all(not (x['maker_owner']=='user' and x['taker_owner']=='user') for x in pub(11000)['trades'])
        else:
            assert len(fills)==1 and fills[0]['time']==8000
            assert fills[0]['last_public_mid']==100.5 and pub(6000)['mid']==100.5 and pub(8000)['mid']==99.5
            assert trace.index(pub(6000))<trace.index(fills[0])<trace.index(pub(8000))
            assert [(x['maker_order_id'],x['quantity']) for x in pub(8000)['trades']]==[(ids[0],1),('bid',1)]
        results[case]={'pass':True,'trace':trace,'result':result.model_dump(mode='json')}
    print(json.dumps({'module':module,'cases':results}))

if __name__=='__main__':
    if '--worker' in sys.argv:
        worker()
    else:
        output={}
        for backend in ('native','reference'):
            env={**os.environ,'PYTHONPATH':str(LEAD),'PYTHONDONTWRITEBYTECODE':'1'}
            env.pop('QMINERS_PYTHON',None)
            if backend=='reference': env['QMINERS_PYTHON']='1'
            p=subprocess.run([str(LEAD/'.venv/bin/python'),str(Path(__file__).resolve()),'--worker'],env=env,text=True,capture_output=True)
            if p.returncode:
                print(p.stderr,file=sys.stderr)
                raise SystemExit(p.returncode)
            output[backend]=json.loads(p.stdout)
        for case in output['native']['cases']:
            assert output['native']['cases'][case]==output['reference']['cases'][case],case
        sources = list((LEAD/'simulator').glob('*.py'))+list((LEAD/'simulator').glob('*.pxi'))+list((LEAD/'simulator').glob('*.so'))
        output['provenance']={'member':'Dominik Huml','model':'gpt-6.1-sol','effort':'low',
            'recorded_at_utc':datetime.now(timezone.utc).isoformat(),
            'command':'PYTHONDONTWRITEBYTECODE=1 python3 research/r2_lifecycle_probe_20261107/run_probe.py',
            'probe_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in ROOT.glob('*.py')},
            'lead_head':subprocess.check_output(['git','-C',str(LEAD),'rev-parse','HEAD'],text=True).strip(),
            'python':subprocess.check_output([str(LEAD/'.venv/bin/python'),'--version'],text=True).strip(),
            'source_sha256':{str(p.relative_to(LEAD)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
            'fixture_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'fixtures').glob('*.csv')},
            'expectations_sha256':hashlib.sha256((ROOT/'expectations.json').read_bytes()).hexdigest()}
        (ROOT/'results.json').write_text(json.dumps(output,indent=2)+'\n')
        print('PASS: 6 histories per backend; full traces and SimulationResult identical.')
