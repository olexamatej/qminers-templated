"""Focused lifecycle check for the short-only execution policy."""

import unittest

from simulator.models import (
    BookOrderView,
    OrderBookSnapshot,
    OrderStatus,
    PrivateOrderEvent,
    Side,
)
from simulator.strategy import StrategyContext
from strategy import ShortFlowTakerStrategy


def snapshot(timestamp_us: int) -> OrderBookSnapshot:
    return OrderBookSnapshot(
        timestamp_us=timestamp_us,
        bids=[BookOrderView('b', Side.BUY, 100, 100, 'market')],
        asks=[BookOrderView('a', Side.SELL, 101, 100, 'market')],
    )


class ShortFlowTakerTest(unittest.TestCase):
    def test_short_cover_and_cooldown(self) -> None:
        strategy = ShortFlowTakerStrategy(entry_threshold=1.0)
        sent = []
        strategy._attach_context(StrategyContext(
            submit_order=lambda order: sent.append(order) or f'order-{len(sent)}',
            cancel_order=lambda order_id: self.fail('unexpected cancel'),
            modify_order=lambda order_id, quantity: self.fail('unexpected modify'),
            now_us=lambda: 0,
        ))
        # Isolate the execution contract from forecast calibration in this unit test.
        strategy._prediction = lambda *args: -2.0

        strategy.on_order_book_change(snapshot(0), [])
        self.assertEqual(sent, [])
        strategy.on_order_book_change(snapshot(60_000_000), [])
        self.assertEqual((sent[0].side, sent[0].price, sent[0].quantity), (Side.SELL, 100, 1))

        strategy.on_private_order_update(PrivateOrderEvent(
            timestamp_us=60_005_000, order_id='order-1', status=OrderStatus.ACCEPTED,
        ))
        strategy.on_private_order_update(PrivateOrderEvent(
            timestamp_us=60_005_000, order_id='order-1', status=OrderStatus.FILLED,
            filled_quantity=1, remaining_quantity=0, fill_price=100,
        ))
        self.assertEqual(strategy.core.inventory, -1)
        strategy.on_order_book_change(snapshot(60_500_000), [])
        self.assertEqual(len(sent), 1, 'cover must wait one second after the fill')

        strategy.on_order_book_change(snapshot(61_005_000), [])
        self.assertEqual((sent[1].side, sent[1].price, sent[1].quantity), (Side.BUY, 101, 1))
        strategy.on_private_order_update(PrivateOrderEvent(
            timestamp_us=61_010_000, order_id='order-2', status=OrderStatus.ACCEPTED,
        ))
        strategy.on_private_order_update(PrivateOrderEvent(
            timestamp_us=61_010_000, order_id='order-2', status=OrderStatus.FILLED,
            filled_quantity=1, remaining_quantity=0, fill_price=101,
        ))
        self.assertEqual(strategy.core.inventory, 0)
        strategy.on_order_book_change(snapshot(61_100_000), [])
        self.assertEqual(len(sent), 2, 'cooldown must block an immediate re-entry')
        self.assertLessEqual(strategy.core.inventory, 0)


if __name__ == '__main__':
    unittest.main()
