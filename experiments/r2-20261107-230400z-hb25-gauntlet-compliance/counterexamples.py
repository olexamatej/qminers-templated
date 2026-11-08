"""Small actual-engine witnesses and a bounded state-growth replay; synthetic only."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audit
from simulator.simulator import ExchangeSimulator, SimulationConfig


def observe(tape):
    s = audit.load_strategy_from_file(audit.SOURCE)
    engine = ExchangeSimulator(s, SimulationConfig(order_accept_delay_ms=5, public_depth=20,
        max_position=100, max_potential_position=1000, position_breach_penalty_per_second=10000))
    public, private = s.on_order_book_change, s.on_private_order_update
    observations, max_inventory = [], 0
    def on_public(snapshot, trades):
        public(snapshot, trades)
        if trades or snapshot.timestamp_us in (0, 1000, 2000, 3000, 21004000, 21005000):
            observations.append(dict(time_us=snapshot.timestamp_us, market_trade_lots=sum(t.quantity for t in trades if t.taker_owner=='market'),
                signed_trade_lots=sum(t.quantity*(1 if t.book_side=='ask' else -1) for t in trades if t.taker_owner=='market'),
                cf=s.cf, insert_history=len(s.in_t), p2=s.p2, inv=s.inv))
    def on_private(event):
        nonlocal max_inventory
        private(event)
        max_inventory = max(max_inventory, abs(s.inv))
    s.on_order_book_change, s.on_private_order_update = on_public, on_private
    result = engine.run(tape).model_dump(mode='json')
    return dict(result=result, observations=observations, max_abs_inventory=max_inventory,
                insert_history=len(s.in_t), p2=s.p2, cf=s.cf,
                expired_inserts=sum(t <= engine.current_ts_us-s.INS_W2 for t in s.in_t),
                tape_sha256=audit.digest(tape), events=engine.measured_events)


def worker(output):
    assert ExchangeSimulator.__module__ == ('simulator.simulator' if os.environ.get('QMINERS_PYTHON') else 'simulator._engine_native')
    records = {name: observe(output/f'{name}.csv') for name in ('cancel-race', 'empty-side-flow', 'one-sided-growth', 'recovery')}
    assert records['cancel-race']['max_abs_inventory'] == 199
    assert records['empty-side-flow']['cf'] == 0
    assert any(o['signed_trade_lots']==20 and o['cf']==0 for o in records['empty-side-flow']['observations'])
    assert records['one-sided-growth']['insert_history'] == 21001
    assert records['one-sided-growth']['expired_inserts'] >= 20500
    assert records['recovery']['insert_history'] < 600
    (output/('reference.json' if os.environ.get('QMINERS_PYTHON') else 'native.json')).write_text(json.dumps(records,indent=2)+'\n')


def main():
    p=argparse.ArgumentParser(); p.add_argument('--output', type=Path, required=True); p.add_argument('--worker',action='store_true')
    args=p.parse_args()
    if args.worker:
        worker(args.output); return
    args.output.mkdir(exist_ok=False)
    out=args.output
    header='Time,Operation,OrderId,Side,Volume,Price,Lifespan\n'
    race=(HERE/'cancel-race.csv').read_text().splitlines()
    rows=race[1:]
    attempts=[]
    # Deletion-minimize the actual first-breach prefix, retaining each attempt outcome.
    with tempfile.TemporaryDirectory(prefix='ifj-compliance-minimize-') as temporary:
        path=Path(temporary)/'probe.csv'
        changed=True
        while changed:
            changed=False
            for i in range(len(rows)):
                trial=rows[:i]+rows[i+1:]
                path.write_text(header+'\n'.join(trial)+'\n')
                result=observe(path)
                attempts.append(dict(removed=rows[i],remaining=trial,max_abs_inventory=result['max_abs_inventory']))
                if result['max_abs_inventory']>100:
                    rows=trial;changed=True;break
    (out/'minimization.json').write_text(json.dumps(attempts,indent=2)+'\n')
    (out/'cancel-race.csv').write_text(header+'\n'.join(rows)+'\n')
    (out/'empty-side-flow.csv').write_text(header+'0,Insert,1,B,20,100,G\n.001,Insert,2,A,20,102,G\n.002,Insert,3,B,20,102,F\n.003,Insert,4,A,20,102,G\n')
    rows=['0,Insert,1,B,20,100,G','.001,Insert,2,A,20,102,G','.002,Cancel,2,,,,']
    previous='1'
    for i in range(21001):
        ts=(i+3)/1000
        oid=str(i+3)
        rows += [f'{ts:.6f},Cancel,{previous},,,,',f'{ts:.6f},Insert,{oid},B,20,100,G']
        previous=oid
    (out/'one-sided-growth.csv').write_text(header+'\n'.join(rows)+'\n')
    (out/'recovery.csv').write_text(header+'\n'.join(rows)+'\n21.005,Insert,99999,A,20,102,G\n')
    for ref in (False,True):
        env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
        env.pop('QMINERS_PYTHON',None)
        if ref:env['QMINERS_PYTHON']='1'
        subprocess.run([sys.executable,__file__,'--worker','--output',str(out)],env=env,check=True,cwd=audit.ROOT)
    a=json.loads((out/'native.json').read_text()); b=json.loads((out/'reference.json').read_text())
    assert a==b
    print(json.dumps(dict(native_reference_equal=True,source_sha256=audit.digest(audit.SOURCE),
                         cancellation_witness_rows=len((out/'cancel-race.csv').read_text().splitlines())-1,results=a),indent=2))

if __name__=='__main__':main()
