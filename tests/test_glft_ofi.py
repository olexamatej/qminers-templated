"""Causal unit tests and a minimal end-to-end test of the native strategy."""

import csv
import math
import tempfile
import unittest
from pathlib import Path

from simulator.main import ORDER_ACCEPT_DELAY_MS, load_strategy_from_file
from simulator.models import (
    BookOrderView, OrderBookSnapshot, OrderStatus, PrivateOrderEvent, Side,
)
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import StrategyContext
from strategies.archive.round1.glft_ofi import GLFTOFIStrategy, _ArrivalFit, _Quote


def snapshot(timestamp, bids=((100, 10),), asks=((103, 12),), owner='market'):
    return OrderBookSnapshot(
        timestamp_us=timestamp,
        bids=[BookOrderView(str(i), Side.BUY, p, q, owner) for i, (p, q) in enumerate(bids)],
        asks=[BookOrderView(str(i + 20), Side.SELL, p, q, owner) for i, (p, q) in enumerate(asks)],
    )


class RecordingContext:
    def __init__(self):
        self.orders = []
        self.cancelled = []
        self.timestamp_us = 0

    def submit_order(self, request):
        self.orders.append(request)
        return f'test-{len(self.orders)}'

    def cancel_order(self, order_id):
        self.cancelled.append(order_id)

    def modify_order(self, order_id, quantity):
        raise AssertionError('size modification is not used')

    @property
    def now_us(self):
        return lambda: self.timestamp_us


class ArrivalTests(unittest.TestCase):
    def test_poisson_fit_and_unidentified_state(self):
        fit = _ArrivalFit()
        fit.maybe_fit(10_000_000)
        self.assertFalse(fit.identified)
        for i, d in enumerate((0.5, 1.0, 1.5, 2.0)):
            fit.credit(d, 0, 80_000_000)
            for _ in range(6 - i):
                fit.fill(d)
        fit.maybe_fit(100_000_000)
        self.assertTrue(fit.identified)
        self.assertGreater(fit.a, 0)
        self.assertTrue(math.isfinite(fit.k))
        self.assertLessEqual(fit.k, 30)
        self.assertGreater(fit.k, 0)
        # Independent score/NLL check: signs alone can produce a spurious fit.
        estimates = (math.log(fit.a), fit.k)
        data = [(d, 80.0, 6 - i) for i, d in enumerate((0.5, 1.0, 1.5, 2.0))]
        expected = [e * fit.a * math.exp(-fit.k * d) for d, e, _ in data]
        self.assertAlmostEqual(sum(m - n for m, (_, _, n) in zip(expected, data)), 0, places=6)
        self.assertAlmostEqual(sum(d * (m - n) for m, (d, _, n) in zip(expected, data)), 0, places=6)
        def nll(log_a, decay):
            means = [e * math.exp(log_a - decay * d) for d, e, _ in data]
            return sum(m - n * math.log(m) for m, (_, _, n) in zip(means, data))
        best = nll(*estimates)
        for shifted in ((estimates[0] + .02, estimates[1]),
                        (estimates[0] - .02, estimates[1]),
                        (estimates[0], estimates[1] + .02),
                        (estimates[0], estimates[1] - .02)):
            self.assertLess(best, nll(*shifted))

    def test_constant_distance_is_unidentified(self):
        fit = _ArrivalFit()
        fit.credit(1.0, 0, 80_000_000)
        for _ in range(30):
            fit.fill(1.0)
        fit.maybe_fit(100_000_000)
        self.assertFalse(fit.identified)
        self.assertEqual(fit.exposure[1.0], 80.0)
        self.assertEqual(fit.fills[1.0], 30)


class StrategyTests(unittest.TestCase):
    def setUp(self):
        self.strategy = GLFTOFIStrategy()
        self.ctx = RecordingContext()
        self.strategy._attach_context(StrategyContext(
            self.ctx.submit_order, self.ctx.cancel_order, self.ctx.modify_order, self.ctx.now_us))

    def test_initial_ladder_is_passive_and_small(self):
        self.strategy.on_order_book_change(snapshot(0), [])
        self.assertEqual(len(self.ctx.orders), 6)
        self.assertTrue(all(o.quantity == 1 for o in self.ctx.orders))
        self.assertTrue(all(o.price in (98, 99, 100, 103, 104, 105) for o in self.ctx.orders))

    def test_public_both_sided_ofi_ignores_own_orders(self):
        self.strategy._observe_market(snapshot(0))
        self.strategy._observe_market(snapshot(1_000, bids=((100, 8),), asks=((104, 6),)))
        self.assertGreater(self.strategy.diagnostics()['ofi'], 0)
        before = self.strategy._of
        self.strategy._observe_market(snapshot(2_000, owner='user'))
        self.assertEqual(self.strategy._of, before)

    def test_trade_flow_is_not_book_event_ofi(self):
        self.strategy.on_order_book_change(snapshot(0), [])
        # A pure user-book event must not be misidentified as public order flow.
        self.strategy.on_order_book_change(snapshot(1, owner='user'), [])
        self.assertEqual(self.strategy._trade_flow, 0)

    def test_private_fill_updates_actual_position_and_cash(self):
        self.strategy._orders['q'] = _Quote(Side.BUY, 100, 1.0, 0, 0)
        self.strategy.on_private_order_update(PrivateOrderEvent(
            timestamp_us=5_000, order_id='q', status=OrderStatus.ACCEPTED, remaining_quantity=1,
        ))
        self.strategy.on_private_order_update(PrivateOrderEvent(
            timestamp_us=6_000, order_id='q', status=OrderStatus.FILLED,
            filled_quantity=1, remaining_quantity=0, fill_price=100,
        ))
        events = self.strategy.diagnostics()
        self.assertEqual(events['position'], 1)
        self.assertEqual(events['cash'], -100)
        self.assertEqual(events['filled_arrivals'], 1)
        self.assertEqual(self.strategy._orders, {})
        self.strategy.on_private_order_update(PrivateOrderEvent(
            timestamp_us=7_000, order_id='q', status=OrderStatus.CANCELED, remaining_quantity=0,
        ))
        self.assertEqual(self.strategy._orders, {})

    def test_cancel_credits_exposure_without_fabricated_fill(self):
        self.strategy._orders['q'] = _Quote(Side.SELL, 103, 1.5, 0, 0)
        self.strategy.on_private_order_update(PrivateOrderEvent(
            timestamp_us=0, order_id='q', status=OrderStatus.ACCEPTED,
            remaining_quantity=1,
        ))
        self.strategy.on_private_order_update(PrivateOrderEvent(
            timestamp_us=1_000_000, order_id='q', status=OrderStatus.CANCELED,
            remaining_quantity=1,
        ))
        self.assertEqual(self.strategy.fit.exposure, {1.5: 1.0})
        self.assertEqual(self.strategy.diagnostics()['filled_arrivals'], 0)
        self.assertEqual(self.strategy.diagnostics()['position'], 0)
        self.assertEqual(self.strategy._orders, {})

    def test_identical_repeated_top_has_zero_ofi(self):
        self.strategy._observe_market(snapshot(0))
        self.strategy._observe_market(snapshot(1_000))
        self.assertEqual(self.strategy.diagnostics()['ofi'], 0)

    def test_requote_cancels_known_active_orders(self):
        self.strategy.on_order_book_change(snapshot(0), [])
        first_prices = [(o.side, o.price) for o in self.ctx.orders]
        self.ctx.timestamp_us = 100_000
        self.strategy.on_order_book_change(snapshot(100_000, bids=((99, 5),), asks=((104, 5),)), [])
        self.assertTrue(self.ctx.cancelled)
        self.assertNotEqual(first_prices, [(o.side, o.price) for o in self.ctx.orders])

    def test_no_dependency_on_original_lab(self):
        # Actual official dynamic loader, with no strategy arguments.
        strategy = load_strategy_from_file(Path(__file__).parents[1] / 'strategies/archive/round1/glft_ofi.py')
        self.assertEqual(type(strategy).__name__, 'GLFTOFIStrategy')


class EndToEndTests(unittest.TestCase):
    def test_actual_simulator_delay_and_first_fill(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'tiny.csv'
            with path.open('w', newline='') as output:
                writer = csv.writer(output)
                writer.writerow(('Time', 'Operation', 'OrderId', 'Side', 'Volume', 'Price', 'Lifespan'))
                writer.writerows([
                    (0.0, 'Insert', 'b', 'B', 10, 100, 'G'),
                    (0.0, 'Insert', 'a', 'A', 10, 102, 'G'),
                    # Ten market lots have price-time priority over our ask.
                    (0.006, 'Insert', 'mb', 'B', 13, 102, 'F'),
                    (0.007, 'Cancel', 'mb', '', '', '', ''),
                ])
            config = SimulationConfig(
                order_accept_delay_ms=ORDER_ACCEPT_DELAY_MS, show_progress=False,
                max_position=100, max_potential_position=1000,
            )
            simulator = ExchangeSimulator(GLFTOFIStrategy(), config)
            result = simulator.run(path)
            self.assertEqual(result.fills, 1)
            self.assertEqual(result.inventory, -1)
            self.assertEqual(result.cash, 102)
            self.assertEqual(result.breach_penalty, 0)
            self.assertEqual(simulator.strategy.diagnostics()['position'], -1)


if __name__ == '__main__':
    unittest.main()
