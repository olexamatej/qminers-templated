"""Check generic checkpoint-copy feasibility, without market tape/backtest."""
import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy, StrategyContext
from simulator.models import OrderRequest, OrderType, Side

engine = ExchangeSimulator(BaseStrategy(), SimulationConfig())
engine.strategy.send_order(OrderRequest(side=Side.BUY, price=100, quantity=1, order_type=OrderType.IOC))
try:
    other = copy.deepcopy(engine)
    other.strategy.send_order(OrderRequest(side=Side.SELL, price=101, quantity=1, order_type=OrderType.IOC))
    independent = len(engine._pending) == 1 and len(other._pending) == 2
    other.current_ts_us = 123
    copied_clock = other.strategy.now_us()
    other.strategy._attach_context(StrategyContext(submit_order=other.submit_order,
        cancel_order=other.cancel_order,modify_order=other.modify_order,now_us=lambda:other.current_ts_us))
    rebound_clock = other.strategy.now_us()
    assert independent and copied_clock == 0 and rebound_clock == 123
    result = {'backend':ExchangeSimulator.__module__,'deepcopy_succeeded':True,
              'pending_queues_independent':independent,
              'cloned_time_us':other.current_ts_us,'clock_before_rebinding_us':copied_clock,
              'clock_after_rebinding_us':rebound_clock,
              'context_rebinding_required':True,
              'limitation':'Only a one-pending-order copy and clock alias check; no complete checkpoint correspondence proven.'}
except Exception as error:
    result = {'backend':ExchangeSimulator.__module__,'deepcopy_succeeded':False,
              'error_type':type(error).__name__,'error':str(error),
              'limitation':'Generic copy failure does not rule out an explicit state export or exact replay.'}
Path('/tmp/ifj-fork-feasibility.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
