"""Bounded synthetic native checkpoint correspondence; never a trading upload."""
import copy
import dataclasses
import hashlib
import json
from pathlib import Path
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy, StrategyContext
from simulator.models import MarketEvent, MarketOperation, OrderRequest, OrderType, Side

ROOT = Path(__file__).resolve().parent
B, A = Side.BUY, Side.SELL
L, F = OrderType.LIMIT, OrderType.IOC

def norm(x):
    if dataclasses.is_dataclass(x):
        return norm(dataclasses.asdict(x))
    if hasattr(x, 'model_dump'):
        return norm(x.model_dump(mode='json'))
    if isinstance(x, dict):
        return {str(k): norm(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [norm(v) for v in x]
    if isinstance(x, set):
        return sorted(norm(v) for v in x)
    return x

def send(s, side, price, qty, kind=L):
    return s.send_order(OrderRequest(side=side, price=price, quantity=qty, order_type=kind))

class Recorder(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.trace = []
        self.ids = []
        self.timer = 13000
    def on_order_book_change(self, snapshot, trades):
        self.trace.append(['public', self.now_us(), norm(snapshot), norm(trades)])
        if snapshot.timestamp_us == 1000:
            self.ids = [send(self, B, 99, 60), send(self, B, 99, 20), send(self, B, 98, 10)]
        if snapshot.timestamp_us == 7000:
            self.modify_order(self.ids[0], 40)
            self.cancel_order(self.ids[2])
            send(self, B, 101, 120, F)
        if snapshot.timestamp_us >= self.timer:
            self.timer = 10**15
            send(self, A, 98, 5, F)
    def on_private_order_update(self, event):
        self.trace.append(['private', self.now_us(), norm(event)])

def event(t, oid, side=B, px=90, qty=1, kind=L):
    return MarketEvent(t, MarketOperation.INSERT, str(oid), side, qty, px, kind)

def step(e, row):
    e.measured_events += 1
    e._last_event_us = row.timestamp_us
    if e._pending:
        e._activate_pending_orders_up_to(row.timestamp_us)
    e._advance_time(row.timestamp_us)
    e._process_market_event(row)
    e._emit_public_snapshot()

def fork(e, rebind=True):
    c = copy.deepcopy(e)
    if rebind:
        c.strategy._attach_context(StrategyContext(c.submit_order, c.cancel_order, c.modify_order, lambda: c.current_ts_us))
    return c

def state(e):
    fields = ['current_ts_us', '_last_event_us', 'measured_events', '_inventory', '_cash', '_breach_penalty', '_pending', '_trades', '_user_order_seq', '_filled_order_ids', '_user_traded_volume', '_last_trade_price', '_next_pnl_sample_us', '_pnl_sample_times_us', '_pnl_samples', '_abs_inventory_time_us']
    fields += [k for k in ['_native_inventory_level', '_native_inventory_since'] if hasattr(e,k)]
    d = {k: norm(getattr(e, k)) for k in fields}
    d['book'] = [norm(o) for side in [B, A] for o in e.book.iter_levels(side)]
    d['strategy'] = norm({k:v for k,v in e.strategy.__dict__.items() if k != '_ctx'})
    return d

def engine(strategy):
    return ExchangeSimulator(strategy, SimulationConfig(max_position=100, max_potential_position=1000, position_breach_penalty_per_second=10000, public_depth=20, order_accept_delay_ms=5))

def main():
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    original = engine(Recorder())
    prefix = [event(0,1,B,99,10), event(0,2,A,101,200), event(1000,3), event(6000,4,B,98,100), event(7000,5)]
    suffix = [event(12000,6,A,99,25,F), event(13000,7), event(20000,8,A,99,60,F), event(1100000,9)]
    for row in prefix:
        step(original,row)
    checkpoint = state(original)
    good, bad = fork(original), fork(original,False)
    for row in suffix:
        step(good,row)
    assert state(original) == checkpoint, 'copy changed original'
    for row in suffix:
        step(bad,row)
    for row in suffix:
        step(original,row)
    assert state(good) == state(original), 'identity continuation differs'
    csv_path = ROOT/'evidence'/'fixture.csv'
    csv_path.write_text('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n' + ''.join(f'{r.timestamp_us/1e6:.6f},Insert,{r.order_id},{r.side.value},{r.volume},{r.price},{"F" if r.order_type==F else "G"}\n' for r in prefix+suffix))
    canonical = engine(Recorder())
    canonical.run(csv_path)
    original._abs_inventory_quantile(0.5)  # run() materializes native lazy exposure at finalization.
    assert state(canonical) == state(original), {k:[state(canonical)[k],state(original)[k]] for k in state(original) if state(canonical)[k]!=state(original)[k]} 
    assert good.strategy.trace != bad.strategy.trace, 'negative clock control insensitive'
    private = [r for r in good.strategy.trace if r[0] == 'private']
    fills = [(r[1],r[2]['order_id'],r[2]['filled_quantity']) for r in private if r[2]['filled_quantity']]
    # FIFO: market10 ahead, then first user15; later remaining25 precedes second20.
    assert (12000,good.strategy.ids[0],15) in fills
    assert [(t,oid,q) for t,oid,q in fills if t == 20000] == [(20000,good.strategy.ids[0],25),(20000,good.strategy.ids[1],20)]
    assert any(r[2]['status']=='modified' and r[1]==12000 for r in private)
    assert any(r[2]['status']=='canceled' and r[1]==12000 for r in private)
    assert any(t==18000 for t,_,_ in fills), 'timer IOC delay lost'
    assert good._breach_penalty == 10880, good._breach_penalty
    result = {'backend':ExchangeSimulator.__module__, 'identity_continuation':True,'canonical_run_correspondence':True,'branch_independence':True,'unrebound_clock_negative_control_detected':True,'fifo_modify_cancel_timer_checks':True,'fills':fills,'synthetic_penalty':good._breach_penalty,'synthetic_inventory':good._inventory,'public_callbacks':sum(r[0]=='public' for r in good.strategy.trace),'private_callbacks':len(private),'first_divergence_without_rebind':next({'expected':a,'actual':b} for a,b in zip(good.strategy.trace,bad.strategy.trace) if a!=b),'config':norm(good.config)}
    (ROOT/'evidence'/'synthetic.json').write_text(json.dumps(result,indent=2)+'\n')
    (ROOT/'evidence'/'trace.json').write_text(json.dumps(good.strategy.trace,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__ == '__main__':
    main()
