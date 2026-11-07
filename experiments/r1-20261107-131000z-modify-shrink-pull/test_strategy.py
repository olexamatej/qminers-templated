"""Shrink-pull contract: modify instead of cancel, reservation until MODIFIED, rejected modify keeps the order."""

import importlib.util
import unittest
from pathlib import Path
from types import SimpleNamespace as O

from simulator.models import OrderStatus, PrivateOrderEvent, Side

HERE = Path(__file__).resolve().parent


def load():
    spec = importlib.util.spec_from_file_location('shrink_strategy', HERE / 'strategy.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Context:
    def __init__(self):
        self.sent, self.canceled, self.modified, self.next_id = [], [], [], 0

    def submit_order(self, request):
        self.next_id += 1
        self.sent.append(request)
        return f'u{self.next_id}'

    def cancel_order(self, order_id):
        self.canceled.append(order_id)

    def modify_order(self, order_id, quantity):
        self.modified.append((order_id, quantity))

    def now_us(self):
        return 0


def snapshot(ts):
    return O(timestamp_us=ts, bids=[O(price=100, quantity=10, owner='market')],
             asks=[O(price=101, quantity=10, owner='market')])


def event(order_id, status, remaining, filled=0):
    return PrivateOrderEvent(timestamp_us=0, order_id=order_id, status=status,
                             remaining_quantity=remaining, filled_quantity=filled)


class ShrinkTests(unittest.TestCase):
    def make(self, module, **params):
        strategy = module.AlphaMarketMaker(**params)
        strategy._attach_context(context := Context())
        return strategy, context

    def test_signal_shrinks_threatened_side_instead_of_canceling(self):
        module = load()
        strategy, ctx = self.make(module, pull_theta=0.5, pull_action='shrink', shrink_frac=0.5)
        strategy.on_order_book_change(snapshot(0), [])
        sell = next(i for i, o in strategy.orders.items() if o[0] == Side.SELL)
        strategy.on_private_order_update(event(sell, OrderStatus.ACCEPTED, 100))
        module.INTERCEPT = 5.0  # force pred > theta: the ask is threatened
        strategy.on_order_book_change(snapshot(1), [])
        self.assertEqual(ctx.modified, [(sell, 50)])
        self.assertNotIn(sell, ctx.canceled)
        self.assertEqual(strategy.orders[sell][2], 100, 'reservation stays until confirmed')
        sent_before = len(ctx.sent)
        strategy.on_order_book_change(snapshot(2), [])
        self.assertEqual(len(ctx.modified), 1, 'no duplicate modify while pending')
        self.assertFalse(any(r.side == Side.SELL for r in ctx.sent[sent_before:]))
        strategy.on_private_order_update(event(sell, OrderStatus.MODIFIED, 50))
        self.assertEqual(strategy.orders[sell][2], 50)

    def test_cancel_action_keeps_parent_behaviour(self):
        module = load()
        strategy, ctx = self.make(module, pull_theta=0.5)
        strategy.on_order_book_change(snapshot(0), [])
        module.INTERCEPT = 5.0
        strategy.on_order_book_change(snapshot(1), [])
        sell = next(i for i, o in strategy.orders.items() if o[0] == Side.SELL)
        self.assertEqual(ctx.canceled, [sell])
        self.assertEqual(ctx.modified, [])

    def test_rejected_modify_keeps_live_order_but_rejected_send_drops_it(self):
        module = load()
        strategy, _ = self.make(module, pull_action='shrink')
        strategy.orders = {'a': [Side.BUY, 100, 40, False, False, True, True],
                           'b': [Side.BUY, 100, 40, False, False, False, False]}
        strategy.on_private_order_update(event('a', OrderStatus.REJECTED, 30))
        self.assertEqual(strategy.orders['a'][2], 30)
        self.assertFalse(strategy.orders['a'][6])
        strategy.on_private_order_update(event('b', OrderStatus.REJECTED, 0))
        self.assertNotIn('b', strategy.orders)

    def test_fill_during_pending_modify_updates_inventory_once(self):
        module = load()
        strategy, _ = self.make(module, pull_action='shrink')
        strategy.orders = {'a': [Side.SELL, 101, 100, False, False, True, True]}
        strategy.on_private_order_update(event('a', OrderStatus.PARTIALLY_FILLED, 70, filled=30))
        strategy.on_private_order_update(event('a', OrderStatus.MODIFIED, 50))
        self.assertEqual(strategy.inventory, -30)
        self.assertEqual(strategy.orders['a'][2], 50)


if __name__ == '__main__':
    unittest.main()
