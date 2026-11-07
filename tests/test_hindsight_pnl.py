import csv
from pathlib import Path
import tempfile
import unittest

from hindsight_pnl import CONFIG, HindsightIOC, QuoteTape, replay
from simulator.models import OrderBookSnapshot, OrderRequest, OrderType, PrivateOrderEvent, OrderStatus, Side
from simulator.simulator import ExchangeSimulator, PythonExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy, StrategyContext


class HindsightTests(unittest.TestCase):
    def tape(self, directory):
        path = Path(directory) / 'tape.csv'
        with path.open('w', newline='') as stream:
            csv.writer(stream).writerows([
                ['Time', 'Operation', 'OrderId', 'Side', 'Volume', 'Price', 'Lifespan'],
                [0, 'Insert', 'bid', 'B', 30, 99, 'G'],
                [.001, 'Insert', 'ask', 'A', 2, 100, 'G'],
                [.010, 'Cancel', 'unknown', '', '', '', ''],
                [.020, 'Cancel', 'ask', '', '', '', ''],
                [.030, 'Insert', 'ask2', 'A', 30, 111, 'G'],
                [.100, 'Cancel', 'bid', '', '', '', ''],
                [.110, 'Insert', 'bid2', 'B', 30, 110, 'G'],
                [.200, 'Cancel', 'unknown', '', '', '', ''],
                [.300, 'Cancel', 'unknown', '', '', '', ''],
            ])
        return path

    def test_real_replay_latency_partial_fills_and_accounting(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.tape(directory)
            result = replay(path, horizon_us=100000, position=5)
            self.assertIsNone(result['exact_maximum_pnl'])
            self.assertEqual(result['hindsight_result']['inventory'], 0)
            self.assertEqual(result['hindsight_result']['traded_volume'], 4)
            self.assertEqual(result['hindsight_result']['pnl'], 20)
            self.assertEqual(result['hindsight_result']['breach_penalty'], 0)
            self.assertEqual(result['policy']['max_abs_inventory'], 2)
            self.assertEqual(result['policy']['first_fill_us'], 15000)
            self.assertEqual(result['baseline_result']['pnl'], 0)
            self.assertEqual(result['config']['max_potential_position'], 1000)
            self.assertEqual(result['config']['position_breach_penalty_per_second'], 10000)
            reference = replay(path, 100000, 5, PythonExchangeSimulator)
            self.assertEqual(result['hindsight_result'], reference['hindsight_result'])

    def test_penalties_and_hard_limits_remain_active(self):
        class BuyOnce(BaseStrategy):
            def __init__(self, quantity):
                super().__init__()
                self.quantity = quantity
                self.sent = False
            def on_order_book_change(self, snapshot, trades):
                if snapshot.asks and not self.sent:
                    self.send_order(OrderRequest(side=Side.BUY, price=100, quantity=self.quantity, order_type=OrderType.IOC))
                    self.sent = True
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'risk.csv'
            path.write_text('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n'
                            '0,Insert,b,B,2000,99,G\n0.001,Insert,a,A,2000,100,G\n'
                            '1,Cancel,unknown,,,,\n')
            result = ExchangeSimulator(BuyOnce(101), SimulationConfig(**CONFIG)).run(path)
            self.assertEqual(result.inventory, 101)
            self.assertAlmostEqual(result.breach_penalty, 9940)
            self.assertEqual(result.pnl, -101 - 9940)
            rejected = ExchangeSimulator(BuyOnce(1001), SimulationConfig(**CONFIG)).run(path)
            self.assertEqual((rejected.traded_volume, rejected.inventory, rejected.pnl), (0, 0, 0))

    def test_activation_precedes_equal_timestamp_market_row(self):
        quotes = QuoteTape()
        quotes.times.extend([0, 5000, 100000])
        quotes.bids.extend([99, 110, 110])
        quotes.asks.extend([100, 111, 111])
        quotes.end_us = 200000
        requests = []
        def submit(request):
            requests.append(request)
            return 'u1'
        policy = HindsightIOC(quotes, horizon_us=95000, position=1)
        policy._attach_context(StrategyContext(submit, lambda _: None, lambda *_: None, lambda: 0))
        policy.on_order_book_change(OrderBookSnapshot(timestamp_us=0, bids=[], asks=[]), [])
        self.assertEqual((requests[0].price, requests[0].quantity), (100, 1))

    def test_nonflat_terminal_inventory_uses_engine_markout(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.tape(directory)
            path.write_text(path.read_text().replace('bid2,B,30,110', 'bid2,B,1,110'))
            result = replay(path, horizon_us=100000, position=5)['hindsight_result']
            self.assertEqual((result['inventory'], result['cash'], result['mark_price'], result['pnl']),
                             (1, -90, 110, 20))

    def test_partial_and_terminal_private_events(self):
        policy = HindsightIOC(QuoteTape(), position=100)
        policy.inflight, policy.sign = 'u1', 1
        policy.on_private_order_update(PrivateOrderEvent(timestamp_us=5000, order_id='u1',
            status=OrderStatus.PARTIALLY_FILLED, filled_quantity=2, remaining_quantity=3, fill_price=100))
        self.assertEqual((policy.inventory, policy.inflight), (2, 'u1'))
        policy.on_private_order_update(PrivateOrderEvent(timestamp_us=5000, order_id='u1', status=OrderStatus.CANCELED))
        self.assertIsNone(policy.inflight)
        policy.inflight = 'u2'
        policy.on_private_order_update(PrivateOrderEvent(timestamp_us=6000, order_id='u2', status=OrderStatus.REJECTED))
        self.assertEqual((policy.inventory, policy.rejected, policy.inflight), (2, 1, None))


if __name__ == '__main__':
    unittest.main()
