"""Record fixed parent and residual take scores from public-only native callbacks."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
import numpy as np
from experiment_tools.attribution import resolve_attribution
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--end',type=int,default=3600)
    parser.add_argument('--output',type=Path,default=HERE/'observations.npz')
    args=parser.parse_args()
    assert 0 < args.end <= 3600 and not args.output.exists()
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    dataset='1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15'
    data=ROOT/'data/snapshots'/f'{dataset}.csv'
    assert hashlib.sha256(data.read_bytes()).hexdigest() == dataset
    strategy=load_strategy_from_file(HERE/'observer_source.py', parameters={'RT_MODE':1})
    for name in ('_side','_take','_unwind','_flat'):
        setattr(strategy,name,lambda *args:None)
    original=strategy.on_order_book_change
    rows=[]
    last_bucket=-1

    def callback(snapshot,trades):
        nonlocal last_bucket
        original(snapshot,trades)
        bucket=snapshot.timestamp_us//100_000
        if bucket == last_bucket:
            return
        last_bucket=bucket
        valid=snapshot.bids and snapshot.asks and snapshot.bids[0].price < snapshot.asks[0].price
        if valid:
            rows.append((snapshot.timestamp_us,strategy.rt_parent,strategy.rt_delta,
                         strategy.regime,snapshot.asks[0].price-snapshot.bids[0].price))
        else:
            rows.append((snapshot.timestamp_us,np.nan,np.nan,np.nan,np.nan))

    strategy.on_order_book_change=callback
    attr=resolve_attribution(ROOT).model_dump()
    print('attribution:',attr,flush=True)
    start=time.monotonic()
    result=ExchangeSimulator(strategy,SimulationConfig(public_depth=20,order_accept_delay_ms=5,
        max_position=100,max_potential_position=1000,position_breach_penalty_per_second=10000.)).run(
            data,start_us=1095,end_us=args.end*1_000_000)
    assert result.pnl == 0 and result.fills == 0
    a=np.asarray(rows)
    names=['timestamp_us','parent','delta','regime','spread']
    np.savez_compressed(args.output,**{k:a[:,i] for i,k in enumerate(names)})
    meta={'attribution':attr,'dataset':dataset,'window_us':[1095,args.end*1_000_000],
        'samples':len(a),'runtime_seconds':time.monotonic()-start,
        'source_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                         for p in (HERE/'observer_source.py',HERE/'observe.py')},
        'artifact_sha256':hashlib.sha256(args.output.read_bytes()).hexdigest()}
    args.output.with_suffix('.json').write_text(json.dumps(meta,indent=2)+'\n')
    print(json.dumps(meta),flush=True)


if __name__ == '__main__':
    main()
