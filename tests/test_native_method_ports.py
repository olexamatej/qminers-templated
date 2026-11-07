import unittest
import tempfile
from pathlib import Path

from simulator.main import load_strategy_from_file
from simulator.models import (
    BookOrderView, OrderBookSnapshot, OrderStatus, PrivateOrderEvent, Side,
)
from simulator.strategy import StrategyContext
from simulator.simulator import ExchangeSimulator, SimulationConfig
from strategies.archive.round1.glft_ofi import GLFTOFIStrategy, _ArrivalFit
from strategies.archive.round1.offline_basket import OfflineBasketStrategy


class Recorder:
    def __init__(self):
        self.sent = []
        self.cancelled = []
        self.timestamp_us = 0

    def submit_order(self, request):
        self.sent.append(request)
        return "test-" + str(len(self.sent))

    def cancel_order(self, order_id):
        self.cancelled.append(order_id)

    def now_us(self):
        return self.timestamp_us


def attach(strategy):
    context = Recorder()
    strategy._attach_context(StrategyContext(
        context.submit_order, context.cancel_order, lambda *_: None, context.now_us,
    ))
    return context


def book(t=0, bid=100, ask=102):
    return OrderBookSnapshot(t, [
        BookOrderView("b", Side.BUY, bid, 20, "market"),
        BookOrderView("b2", Side.BUY, bid - 1, 17, "market"),
        BookOrderView("own", Side.BUY, ask, 20, "user"),
    ], [
        BookOrderView("a", Side.SELL, ask, 20, "market"),
        BookOrderView("a2", Side.SELL, ask + 1, 18, "market"),
        BookOrderView("own", Side.SELL, bid, 20, "user"),
    ])


def fill(oid, side_price=0, t=1, filled=1, remaining=0):
    return PrivateOrderEvent(timestamp_us=t, order_id=oid, status=OrderStatus.FILLED if not remaining else OrderStatus.PARTIALLY_FILLED, fill_price=side_price, filled_quantity=filled, remaining_quantity=remaining)


class BasketAdapterTest(unittest.TestCase):
    def test_load_and_passive_one_book(self):
        s = load_strategy_from_file("strategies/archive/round1/offline_basket.py")
        c = attach(s)
        s.on_order_book_change(book(), [])
        self.assertEqual([r.quantity for r in c.sent], [1, 1])
        self.assertEqual([r.price for r in c.sent], [100, 102])
        self.assertFalse(s.diagnostics()["multi_venue_portable"])

    def test_private_partial_fill_and_terminal_cash(self):
        s = OfflineBasketStrategy()
        c = attach(s)
        s.on_order_book_change(book(), [])
        s.on_private_order_update(fill("test-1", 100, filled=1, remaining=0))
        self.assertEqual(s._position, 1)
        self.assertEqual(s._cash, -100)
        self.assertNotIn("test-1", s._orders)

    def test_cancel_and_rejection_are_not_fills(self):
        s = OfflineBasketStrategy()
        c = attach(s)
        s.on_order_book_change(book(t=0, bid=99), [])
        s.on_order_book_change(book(t=100_000, bid=98, ask=100), [])
        self.assertEqual(len(c.cancelled), 2)
        self.assertEqual(s._position, 0)
        s.on_private_order_update(PrivateOrderEvent(timestamp_us=105_000, order_id="test-1", status=OrderStatus.REJECTED, fill_price=0, filled_quantity=0, remaining_quantity=0))
        self.assertNotIn("test-1", s._orders)
        self.assertEqual(s._cash, 0)

    def test_cap_includes_reserved_quantity(self):
        s = OfflineBasketStrategy()
        s.inventory_cap = 1
        c = attach(s)
        s.on_order_book_change(book(), [])
        s.on_private_order_update(fill("test-1", 100))
        s.on_order_book_change(book(t=100_000), [])
        self.assertEqual(sum(q.remaining for q in s._orders.values() if q.side is Side.BUY), 0)
        self.assertEqual(s._position, 1)


class GLFTPortTest(unittest.TestCase):
    def test_arrival_fit_has_bounded_shared_exposure_fill_bins(self):
        fit = _ArrivalFit()
        for i in range(10000):
            distance = i / 97
            fit.credit(distance, 0, 1000000)
            fit.fill(distance)
        self.assertLessEqual(len(fit.exposure), 81)
        self.assertEqual(set(fit.exposure), set(fit.fills))
        self.assertEqual(sum(fit.fills.values()), 10000)
        self.assertEqual(sum(fit.exposure.values()), 10000)

    def test_native_engine_pending_cancel_risk_probe(self):
        s = GLFTOFIStrategy()
        s.inventory_cap = 2
        callbacks = s.on_order_book_change, s.on_private_order_update
        def check():
            self.assertLessEqual(s._position + s._working(Side.BUY), 2)
            self.assertGreaterEqual(s._position - s._working(Side.SELL), -2)
        def public(snapshot, trades):
            callbacks[0](snapshot, trades)
            check()
        def private(event):
            callbacks[1](event)
            check()
        s.on_order_book_change = public
        s.on_private_order_update = private
        rows = ['Time,Operation,OrderId,Side,Volume,Price,Lifespan']
        for i in range(40):
            t = i * 0.2
            rows.extend([
                f'{t:.6f},Insert,b{i},B,20,100,G',
                f'{t:.6f},Insert,a{i},A,20,102,G',
                f'{t + 0.010:.6f},Insert,x{i},{"A" if i % 2 == 0 else "B"},1000,{90 if i % 2 == 0 else 110},F',
            ])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'risk.csv'
            path.write_text('\n'.join(rows) + '\n')
            result = ExchangeSimulator(s, SimulationConfig(
                order_accept_delay_ms=5, public_depth=20, max_position=100,
                max_potential_position=1000,
                position_breach_penalty_per_second=10_000, show_progress=False,
            )).run(path)
        self.assertGreater(result.fills, 0)
        self.assertEqual(result.breach_penalty, 0)
        self.assertEqual(result.inventory, s._position)

    def test_ofi_uses_aggregated_market_levels(self):
        s = GLFTOFIStrategy()
        snapshot = book()
        snapshot.bids.append(BookOrderView('same-price', Side.BUY, 100, 30, 'market'))
        bids, asks = s._book(snapshot)
        self.assertEqual(bids[0].quantity, 50)
        self.assertEqual(asks[0].quantity, 20)
        self.assertAlmostEqual(s._micro(bids, asks), (100 * 20 + 102 * 50) / 70)

    def make(self):
        s = GLFTOFIStrategy()
        s.inventory_cap = 2
        s.gamma = 0.02
        context = attach(s)
        s.on_order_book_change(book(), [])
        return s, context

    def test_cap_uses_real_private_updates(self):
        s, c = self.make()
        self.assertEqual(len(c.sent), 4)
        s.on_private_order_update(fill("test-1", 100, filled=1, remaining=0))
        self.assertEqual(s._position, 1)
        self.assertEqual(s._cash, -100)
        s.on_order_book_change(book(t=100_000), [])
        self.assertGreaterEqual(s.inventory_cap, s._position + s._working(Side.BUY))

    def test_rejected_orders_free_only_their_slot(self):
        s, c = self.make()
        s.on_private_order_update(PrivateOrderEvent(timestamp_us=10, order_id="test-2", status=OrderStatus.REJECTED, fill_price=0, filled_quantity=0, remaining_quantity=0))
        self.assertNotIn("test-2", s._orders)
        self.assertIn("test-1", s._orders)
        self.assertEqual(s._position, 0)


if __name__ == "__main__":
    unittest.main()
