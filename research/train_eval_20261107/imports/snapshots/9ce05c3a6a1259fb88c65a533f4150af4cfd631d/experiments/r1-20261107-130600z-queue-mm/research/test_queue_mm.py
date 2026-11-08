"""Focused checks for the experiment's strategy.py (the submission candidate).

    QMINERS_PYTHON=1 .venv/bin/python -m unittest discover -s experiments/r1-20261107-130600z-queue-mm/research -p 'test_*.py'
"""
import ast
import importlib.util
from pathlib import Path
import tempfile
import unittest

from simulator.main import (
    MAX_POSITION, MAX_POTENTIAL_POSITION, ORDER_ACCEPT_DELAY_MS,
    POSITION_BREACH_PENALTY_PER_SECOND,
)
from simulator.models import (
    BookOrderView, OrderBookSnapshot, OrderStatus, OrderType, PrivateOrderEvent, Side,
)
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import StrategyContext

SOURCE = Path(__file__).resolve().parents[1] / 'strategy.py'
_spec = importlib.util.spec_from_file_location('qmm_candidate_under_test', SOURCE)
_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_module)
QueueMarketMaker = _module.QueueMarketMaker
HEADER = 'Time,Operation,OrderId,Side,Volume,Price,Lifespan\n'
FORBIDDEN_MODULES = {'os', 'sys', 'io', 'pathlib', 'socket', 'subprocess', 'threading', 'importlib',
                     'inspect', 'gc', 'multiprocessing', 'ctypes', 'builtins', 'pickle', 'shutil'}
FORBIDDEN_NAMES = {'open', 'eval', 'exec', 'getattr', 'setattr', 'type', 'compile', '__import__',
                   'globals', 'locals', 'vars', 'input', 'breakpoint'}


def book(bids, asks, t=0):
    """bids/asks: lists of (price, qty, owner[, id])."""
    def views(levels, side):
        out = []
        for i, lv in enumerate(levels):
            price, qty, owner = lv[:3]
            oid = lv[3] if len(lv) > 3 else f'{side.value}{i}'
            out.append(BookOrderView(oid, side, price, qty, owner))
        return out
    return OrderBookSnapshot(t, views(bids, Side.BUY), views(asks, Side.SELL))


class Harness:
    def __init__(self, **params):
        self.s = QueueMarketMaker()
        for k, v in params.items():
            setattr(self.s, k, v)
        self.sent = []      # (id, request)
        self.cancels = []

        def submit(req):
            oid = f'u{len(self.sent) + 1}'
            self.sent.append((oid, req))
            return oid

        self.s._attach_context(StrategyContext(submit, self.cancels.append, lambda *_: None, lambda: 0))

    def ev(self, oid, status, filled=0, remaining=0, price=None):
        self.s.on_private_order_update(PrivateOrderEvent(
            timestamp_us=0, order_id=oid, status=status, filled_quantity=filled,
            remaining_quantity=remaining, fill_price=price))

    def exposure(self, sign):
        return sum(o[2] for o in self.s.orders.values() if o[0] == sign)


class StaticRules(unittest.TestCase):
    def test_submission_uses_only_permitted_constructs(self):
        tree = ast.parse(SOURCE.read_text())
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                mods = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module]
                for m in mods:
                    root = m.split('.')[0]
                    self.assertNotIn(root, FORBIDDEN_MODULES, m)
                    if root == 'simulator':
                        self.assertIn(m, ('simulator.models', 'simulator.strategy'))
            if isinstance(node, ast.Name):
                self.assertNotIn(node.id, FORBIDDEN_NAMES)
            if isinstance(node, ast.Attribute):
                self.assertFalse(node.attr.startswith('__') and node.attr != '__init__', node.attr)
                self.assertNotEqual(node.attr, 'format')
            if isinstance(node, ast.FunctionDef):
                self.assertFalse(node.name.startswith('__') and node.name != '__init__', node.name)
        classes = [n for n in tree.body if isinstance(n, ast.ClassDef)]
        self.assertEqual(len(classes), 1)
        self.assertLess(SOURCE.stat().st_size, 1 << 20)


class Lifecycle(unittest.TestCase):
    def test_flat_quotes_full_capacity_at_touch(self):
        h = Harness()
        h.s.on_order_book_change(book([(99, 500, 'market')], [(101, 500, 'market')]), [])
        sides = {(r.side, r.price, r.quantity, r.order_type) for _, r in h.sent}
        self.assertEqual(sides, {(Side.BUY, 99, 100, OrderType.LIMIT), (Side.SELL, 101, 100, OrderType.LIMIT)})

    def test_partial_fill_counts_once_and_tops_up_other_side(self):
        h = Harness()
        snap = book([(99, 500, 'market')], [(101, 500, 'market')])
        h.s.on_order_book_change(snap, [])
        bid = next(oid for oid, r in h.sent if r.side == Side.BUY)
        h.ev(bid, OrderStatus.ACCEPTED, remaining=100)
        h.ev(bid, OrderStatus.PARTIALLY_FILLED, filled=40, remaining=60, price=99)
        self.assertEqual(h.s.inv, 40)
        h.s.on_order_book_change(snap, [])
        # Sell capacity 140: the existing 100 plus one 40-lot top-up; no new buy (60 resting = cap).
        new = h.sent[2:]
        self.assertEqual([(r.side, r.quantity) for _, r in new], [(Side.SELL, 40)])
        self.assertLessEqual(h.s.inv + h.exposure(1), MAX_POSITION)
        self.assertGreaterEqual(h.s.inv - h.exposure(-1), -MAX_POSITION)

    def test_capacity_invariant_without_oversub(self):
        h = Harness(OVERSUB=False)
        h.s.on_order_book_change(book([(99, 500, 'market')], [(101, 500, 'market')]), [])
        for oid, _ in h.sent:
            h.ev(oid, OrderStatus.ACCEPTED, remaining=100)
        # touch moves up: old bid is cancelled; with OVERSUB off no replacement until confirmed
        h.s.on_order_book_change(book([(100, 500, "market")], [(101, 500, "market")]), [])
        self.assertLessEqual(h.s.inv + h.exposure(1), MAX_POSITION)
        self.assertEqual(sum(1 for _, r in h.sent if r.side == Side.BUY), 1)

    def test_oversub_replaces_immediately_and_unwinds_excess(self):
        h = Harness()
        h.s.on_order_book_change(book([(99, 500, 'market')], [(101, 500, 'market')]), [])
        old_bid = next(oid for oid, r in h.sent if r.side == Side.BUY)
        h.ev(old_bid, OrderStatus.ACCEPTED, remaining=100)
        h.s.on_order_book_change(book([(100, 500, "market")], [(101, 500, "market")]), [])
        self.assertIn(old_bid, h.cancels)
        new_bid = [oid for oid, r in h.sent if r.side == Side.BUY and r.price == 100]
        self.assertEqual(len(new_bid), 1)
        # Race: the old bid fills before its cancel lands, then the new one fills too.
        h.ev(old_bid, OrderStatus.FILLED, filled=100, remaining=0, price=99)
        h.ev(new_bid[0], OrderStatus.ACCEPTED, remaining=100)
        h.ev(new_bid[0], OrderStatus.PARTIALLY_FILLED, filled=30, remaining=70, price=100)
        self.assertEqual(h.s.inv, 130)
        unwind = [r for _, r in h.sent if r.order_type == OrderType.IOC]
        self.assertEqual(len(unwind), 1)
        self.assertEqual((unwind[0].side, unwind[0].quantity, unwind[0].price), (Side.SELL, 30, 99))
        # Over the band: the remaining bid is cancelled on the next callback.
        h.s.on_order_book_change(book([(100, 500, "market")], [(101, 500, "market")]), [])
        self.assertIn(new_bid[0], h.cancels)

    def test_fill_guard_cancels_orders_that_no_longer_fit(self):
        h = Harness()
        h.s.on_order_book_change(book([(99, 500, 'market')], [(101, 500, 'market')]), [])
        old_bid = next(oid for oid, r in h.sent if r.side == Side.BUY)
        h.ev(old_bid, OrderStatus.ACCEPTED, remaining=100)
        h.s.on_order_book_change(book([(100, 500, "market")], [(101, 500, "market")]), [])
        new_bid = next(oid for oid, r in h.sent if r.side == Side.BUY and r.price == 100)
        # The cancelled old bid fills in the race: the new 100-lot bid would breach if it filled.
        h.ev(old_bid, OrderStatus.FILLED, filled=100, remaining=0, price=99)
        self.assertIn(new_bid, h.cancels)
        self.assertEqual(h.s.inv, 100)

    def test_one_sided_book_cancels_everything(self):
        h = Harness()
        h.s.on_order_book_change(book([(99, 500, 'market')], [(101, 500, 'market')]), [])
        for oid, _ in h.sent:
            h.ev(oid, OrderStatus.ACCEPTED, remaining=100)
        h.s.on_order_book_change(book([(99, 500, 'market')], []), [])
        self.assertEqual(sorted(h.cancels), sorted(oid for oid, _ in h.sent))

    def test_rejected_new_order_and_failed_cancel_release_exposure(self):
        h = Harness()
        h.s.on_order_book_change(book([(99, 500, 'market')], [(101, 500, 'market')]), [])
        bid, ask = (oid for oid, _ in h.sent)
        h.ev(bid, OrderStatus.REJECTED)
        self.assertEqual(h.exposure(1), 0)
        h.ev(ask, OrderStatus.ACCEPTED, remaining=100)
        h.s.on_order_book_change(book([(99, 500, 'market')], [(100, 500, 'market')]), [])
        self.assertIn(ask, h.cancels)
        h.ev(ask, OrderStatus.REJECTED)  # cancel lost the race against a fill we already processed
        self.assertNotIn(ask, h.s.orders)

    def test_ignores_own_quotes_when_reading_touch(self):
        h = Harness()
        snap = book([(100, 100, 'user', 'mine'), (99, 500, 'market')], [(101, 500, 'market')])
        h.s.on_order_book_change(snap, [])
        self.assertEqual(h.s.b1, 99)

    def test_wide_spread_improves_at_most_one_tick(self):
        h = Harness()
        h.s.on_order_book_change(book([(90, 500, 'market')], [(110, 500, 'market')]), [])
        prices = {r.side: r.price for _, r in h.sent}
        self.assertEqual(prices, {Side.BUY: 91, Side.SELL: 109})


class EngineSmoke(unittest.TestCase):
    def test_official_engine_reconciles_inventory_and_avoids_penalty(self):
        rows = [HEADER]
        oid = 1
        t = 0.0
        for k in range(400):
            t += 0.01
            rows.append(f'{t:.6f},Insert,{oid},B,40,99,G\n'); oid += 1
            rows.append(f'{t:.6f},Insert,{oid},A,40,101,G\n'); oid += 1
            side = 'A' if k % 2 else 'B'
            price = 99 if side == 'A' else 101
            rows.append(f'{t + 0.006:.6f},Insert,{oid},{side},150,{price},F\n'); oid += 1
        with tempfile.TemporaryDirectory() as d:
            tape = Path(d) / 'tape.csv'
            tape.write_text(''.join(rows))
            strategy = QueueMarketMaker()
            cfg = SimulationConfig(order_accept_delay_ms=ORDER_ACCEPT_DELAY_MS, max_position=MAX_POSITION,
                                   max_potential_position=MAX_POTENTIAL_POSITION,
                                   position_breach_penalty_per_second=POSITION_BREACH_PENALTY_PER_SECOND)
            result = ExchangeSimulator(strategy, cfg).run(tape)
        self.assertEqual(result.inventory, strategy.inv)
        self.assertGreater(result.traded_volume, 0)
        self.assertEqual(result.breach_penalty, 0.0)
        self.assertLessEqual(result.abs_inventory_q997, MAX_POSITION)


if __name__ == '__main__':
    unittest.main()
