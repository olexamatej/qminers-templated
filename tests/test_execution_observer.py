import tempfile
from pathlib import Path
import unittest

from experiment_tools.execution_observer import ExecutionObserver
from simulator.models import OrderRequest, OrderStatus, OrderType, Side
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy


class Probe(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.phase = 0
        self.trace = []

    def on_order_book_change(self, snapshot, trades):
        if not snapshot.asks or not snapshot.bids:
            return
        if self.phase == 0:
            self.bid = self.send_order(OrderRequest(side=Side.BUY, price=100, quantity=10, order_type=OrderType.LIMIT))
            self.ask = self.send_order(OrderRequest(side=Side.SELL, price=102, quantity=10, order_type=OrderType.LIMIT))
            self.trace.append(('send', self.bid, self.ask))
            self.phase = 1
        elif self.phase == 1 and snapshot.timestamp_us >= 10000:
            self.modify_order(self.bid, 4)
            self.modify_order(self.bid, 8)
            self.cancel_order(self.ask)
            self.trace.append(('modify/cancel', self.bid, self.ask))
            self.phase = 2
        elif self.phase == 2 and snapshot.timestamp_us >= 20000:
            identifier = self.send_order(OrderRequest(side=Side.BUY, price=101, quantity=2,
                                                       order_type=OrderType.IOC))
            self.trace.append(('take', identifier))
            self.phase = 3

    def on_private_order_update(self, event):
        self.trace.append(event.model_dump(mode='json'))


class ObserverTests(unittest.TestCase):
    def test_partial_fill_during_modify_and_reject_preserve_native_trace(self):
        tape = ('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n'
                '0,Insert,b,B,10,99,G\n0.001,Insert,a,A,10,101,G\n'
                '0.010,Insert,b2,B,10,98,G\n0.012,Insert,t,A,3,100,F\n'
                '0.020,Insert,b3,B,10,97,G\n0.030,Insert,a2,A,10,103,G\n')
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'tape.csv'; path.write_text(tape)
            results, traces, curves = [], [], []
            for enabled in (False, True):
                strategy = Probe()
                engine = ExchangeSimulator(strategy, SimulationConfig(public_depth=20,
                    order_accept_delay_ms=5, max_position=100, max_potential_position=1000,
                    position_breach_penalty_per_second=10000))
                observer = ExecutionObserver(strategy) if enabled else None
                result = engine.run(path)
                results.append(result.model_dump())
                traces.append(strategy.trace)
                curves.append(engine.pnl_curve(result.pnl))
            self.assertEqual(results[0], results[1])
            self.assertEqual(traces[0], traces[1])
            self.assertEqual(curves[0], curves[1])
            data = observer.result()
            self.assertEqual(data['actions'], {'submit': 3, 'modify': 2, 'cancel': 1})
            self.assertEqual(data['requested_lots'], 22)
            self.assertEqual(data['filled_lots'], 5)
            self.assertEqual(data['fill_matches'], 2)
            self.assertEqual(data['private_statuses'][OrderStatus.REJECTED.value], 1)
