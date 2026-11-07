from pathlib import Path
import unittest

from simulator.main import load_strategy_from_file
from simulator.models import OrderStatus, PrivateOrderEvent
from simulator.strategy import StrategyContext

PATH = Path(__file__).with_name('strategy.py')


def setup(safe=True, original=False):
    path = PATH.parents[1].parent/'strategies/hybrid_mm_hb8.py' if original else PATH
    s = load_strategy_from_file(path, parameters={} if original else {'safe_reservation': safe})
    trace = []
    def submit(order):
        trace.append(('submit', order.model_dump(mode='json')))
        return 'new-' + str(len(trace))
    s._attach_context(StrategyContext(submit, lambda oid: trace.append(('cancel', oid)),
                      lambda oid, qty: trace.append(('modify', oid, qty)), lambda: 1000000))
    s.lim = (100, 100)
    s.b1, s.a1 = 100, 101
    return s, trace


def event(status, remaining, filled=0):
    return PrivateOrderEvent(timestamp_us=1000000, order_id='old', status=status,
                             remaining_quantity=remaining, filled_quantity=filled,
                             fill_price=100 if filled else None)


class Reservations(unittest.TestCase):
    def test_cancel_send_does_not_free_quote_or_take_capacity(self):
        for action in ('quote', 'take'):
            s, trace = setup()
            s.orders['old'] = [1, 100, 100, 1, 0]
            if action == 'quote': s._side(1, 99, 100, 99, 99)
            else: s._take(1, 101, 1000000)
            self.assertEqual(trace, [('cancel', 'old')])
            self.assertEqual(s.orders['old'][2:4], [100, 2])
            s.on_private_order_update(event(OrderStatus.CANCELED, 100))
            s._side(1, 99, 100, 99, 99)
            self.assertEqual(trace[-1][0], 'submit')
            self.assertEqual(trace[-1][1]['quantity'], 100)

    def test_fill_before_modify_and_duplicate_do_not_double_inventory(self):
        s, trace = setup()
        s.orders['old'] = [1, 100, 10, 1, 0]
        s.modify_order('old', 4)
        self.assertEqual(s.orders['old'][2:4], [10, 3])
        s.on_private_order_update(event(OrderStatus.PARTIALLY_FILLED, 7, 3))
        s.on_private_order_update(event(OrderStatus.PARTIALLY_FILLED, 7, 3))
        self.assertEqual((s.inv, s.orders['old'][2]), (3, 7))
        s.on_private_order_update(event(OrderStatus.MODIFIED, 4))
        self.assertEqual(s.orders['old'][2:4], [4, 1])
        s.on_private_order_update(event(OrderStatus.PARTIALLY_FILLED, 7, 3))
        self.assertEqual(s.inv, 3)
        s.on_private_order_update(event(OrderStatus.FILLED, 0, 4))
        s.on_private_order_update(event(OrderStatus.FILLED, 0, 4))
        self.assertEqual(s.inv, 7)
        self.assertNotIn('old', s.orders)
        self.assertFalse(s.pending_modifies)

    def test_rejected_modify_retains_reservation_and_cancel_race_fill(self):
        s, trace = setup()
        s.orders['old'] = [1, 100, 10, 1, 0]
        s.modify_order('old', 9)
        s.on_private_order_update(event(OrderStatus.PARTIALLY_FILLED, 7, 3))
        s.on_private_order_update(event(OrderStatus.REJECTED, 7))
        self.assertEqual(s.orders['old'][2:4], [7, 1])
        self.assertFalse(s.pending_modifies)
        s.orders['old'][3] = 2
        s.on_private_order_update(event(OrderStatus.PARTIALLY_FILLED, 5, 2))
        self.assertEqual((s.inv, s.orders['old'][2:4]), (5, [5, 2]))
        s.on_private_order_update(event(OrderStatus.CANCELED, 5))
        self.assertNotIn('old', s.orders)

    def test_pending_new_reject_and_missing_modify_do_not_release_live_order(self):
        s, trace = setup()
        s.orders['old'] = [1, 100, 10, 0, 0]
        s.on_private_order_update(event(OrderStatus.REJECTED, 0))
        self.assertNotIn('old', s.orders)
        s.orders['old'] = [1, 100, 10, 1, 0]
        s.modify_order('old', 0)
        self.assertEqual(s.orders['old'][2], 10)
        s.on_private_order_update(event(OrderStatus.REJECTED, 10))
        self.assertEqual(s.orders['old'][2:4], [10, 1])

    def test_both_sides_pending_states_are_included_in_send_budget(self):
        for sign in (-1, 1):
            for state in (0, 1, 2, 3):
                s, trace = setup()
                s.inv = sign * 40
                s.orders['old'] = [sign, 90 if sign == 1 else 110, 50, state, 0]
                s._side(sign, 100 if sign == 1 else 101, 100 if sign == 1 else 101,
                        100 if sign == 1 else 101, 100 if sign == 1 else 101)
                self.assertLessEqual(sign * s.inv + sum(o[2] for o in s.orders.values() if o[0] == sign), 100)
                submits = [x for x in trace if x[0] == 'submit']
                self.assertEqual(submits[-1][1]['quantity'], 10)

    def test_flag_off_matches_original_actions_and_private_accounting(self):
        for action in ('quote', 'take'):
            pair = [setup(safe=False), setup(original=True)]
            for s, trace in pair:
                s.orders['old'] = [1, 100, 100, 1, 0]
                if action == 'quote': s._side(1, 99, 100, 99, 99)
                else: s._take(1, 101, 1000000)
                s.on_private_order_update(event(OrderStatus.PARTIALLY_FILLED, 97, 3))
            self.assertEqual(pair[0][1], pair[1][1])
            self.assertEqual(pair[0][0].orders, pair[1][0].orders)
            self.assertEqual(pair[0][0].inv, pair[1][0].inv)
