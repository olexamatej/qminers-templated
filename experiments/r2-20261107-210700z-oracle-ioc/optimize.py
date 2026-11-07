"""Full-tape IOC-only hindsight construction; all economic results use the real engine."""
import argparse
import json
import pickle
import sys
import time
from pathlib import Path

import numpy as np

# Offline tool only: generated strategies have no file or system access.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from max_gain import (CONFIG, TAKER, Oracle, _wmax_back, _wmax_fwd, best_take,
                      forward_plan, replay_tape, sha256, terminal_values)
from simulator.main import load_strategy_from_file
from simulator.models import OrderType
from simulator.simulator import ExchangeSimulator, SimulationConfig


def backward_ioc(ops, final, times, band, free=100, penalty_multiplier=1.):
    """DP includes time spent outside the free band; one IOC direction per slot."""
    inv = np.arange(-band, band + 1)
    outside = np.abs(inv) > free
    value = terminal_values(final, band).astype(float)
    store = np.empty((len(ops) + 1, len(inv)))
    store[-1] = value
    for j in range(len(ops) - 1, -1, -1):
        now = times[ops[j][0] // 2]
        end = times[ops[j+1][0] // 2] if j + 1 < len(ops) else times[-1]
        value = value - outside * ((end - now) * .01 * penalty_multiplier)
        store[j + 1] = value
        buy = value.copy()
        for price, qty in ops[j][2][2]:
            buy = np.maximum(buy, _wmax_fwd(buy-price*inv, qty)+price*inv)
        sell = value.copy()
        for price, qty in ops[j][2][1]:
            sell = np.maximum(sell, _wmax_back(sell-price*inv, qty)+price*inv)
        value = np.maximum(buy, sell)
    store[0] = value
    return store


def self_check():
    band=3
    ops=[(0,TAKER,(0,[(99,2)],[(101,2)])),(2,TAKER,(1,[(110,3)],[(112,3)]))]
    final=dict(bids=[(110,100)],asks=[(112,100)],last_trade=111)
    times=np.array([0,1000,2000])
    store=backward_ioc(ops,final,times,band,free=1)
    val=terminal_values(final,band).astype(float)
    for j in (1,0):
        val=val-(np.abs(np.arange(-band,band+1))>1)*10
        out=val.copy()
        for i in range(-band,band+1):
            for sign,levels in ((1,ops[j][2][2]),(-1,ops[j][2][1])):
                price,qty=levels[0]
                for q in range(1,qty+1):
                    target=i+sign*q
                    if -band<=target<=band:
                        out[i+band]=max(out[i+band],val[target+band]-sign*q*price)
        val=out
    assert np.array_equal(store[0],val)


class RecordedOracle(Oracle):
    def __init__(self, *args):
        super().__init__(*args)
        self.schedule=[]
    def send_order(self, request):
        assert request.order_type==OrderType.IOC
        self.schedule.append((self.idx,1 if request.side.value=='B' else -1,request.price,request.quantity))
        return super().send_order(request)


def export(schedule, path):
    path.write_text('''"""Full Round 2 hindsight IOC schedule. Fits this exact tape; see experiment report."""
from simulator.models import OrderRequest, OrderType, Side
from simulator.strategy import BaseStrategy
SCHEDULE = '''+repr(tuple(schedule))+'''

class Round2HindsightIOC(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.event = -1
        self.next_trade = 0
    def on_order_book_change(self, snapshot, trades):
        self.event += 1
        while self.next_trade < len(SCHEDULE) and SCHEDULE[self.next_trade][0] == self.event:
            _, sign, price, quantity = SCHEDULE[self.next_trade]
            self.send_order(OrderRequest(side=Side.BUY if sign == 1 else Side.SELL,
                price=price, quantity=quantity, order_type=OrderType.IOC))
            self.next_trade += 1
''')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data',type=Path,required=True)
    parser.add_argument('--bands',type=int,nargs='+',default=[100,500,1000])
    parser.add_argument('--dense-windows',type=Path)
    parser.add_argument('--label',default='')
    parser.add_argument('--penalty-multiplier',type=float,default=1.)
    args=parser.parse_args()
    self_check()
    assert ExchangeSimulator.__module__=='simulator._engine_native'
    assert sha256(args.data)=='88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'
    root=Path(__file__).parent
    cache=Path('/tmp/r2-oracle-'+('dense-v1' if args.dense_windows else 'tape-v1')+'.pkl')
    if cache.exists():
        with cache.open('rb') as f:tape=pickle.load(f)
    else:
        print('Reconstructing full market-only tape',flush=True)
        tape=replay_tape(args.data, dense_windows=json.loads(args.dense_windows.read_text()) if args.dense_windows else ())
        with cache.open('wb') as f:pickle.dump(tape,f)
    ops=[(2*i,TAKER,(c,bids,asks)) for i,c,bids,asks in tape['taker_slots']]
    print(f'{len(ops)} IOC opportunities; no maker operations',flush=True)
    for band in args.bands:
        assert 1<=band<=1000
        out=root/f'band-{band}{args.label}'
        out.mkdir(exist_ok=False)
        start=time.monotonic()
        store=backward_ioc(ops,tape['final'],tape['T'],band,penalty_multiplier=args.penalty_multiplier)
        plan,alts=forward_plan(ops,store,band)
        policy=RecordedOracle(ops,store,tape['T'],band,plan,alts)
        engine=ExchangeSimulator(policy,SimulationConfig(**CONFIG))
        result=engine.run(args.data)
        assert result.inventory==policy.inv
        export(policy.schedule,out/'strategy.py')
        # Replaying the generated artifact is required before claiming its score.
        check=ExchangeSimulator(load_strategy_from_file(out/'strategy.py'),SimulationConfig(**CONFIG)).run(args.data)
        assert check.model_dump()==result.model_dump(),(check,result)
        row=dict(band=band,penalty_multiplier=args.penalty_multiplier,dense=bool(args.dense_windows),planning_value=float(store[0][band]),result=result.model_dump(mode='json'),
                 schedule_orders=len(policy.schedule),strategy_sha256=sha256(out/'strategy.py'),
                 standalone_exact_parity=True,config=CONFIG,data_sha256=sha256(args.data),
                 elapsed_seconds=time.monotonic()-start,member='LufyCZ',model='gpt-6.1-sol',effort='high')
        (out/'result.json').write_text(json.dumps(row,indent=2)+'\n')
        print(json.dumps(row),flush=True)
        del store,policy,engine

if __name__=='__main__':main()
