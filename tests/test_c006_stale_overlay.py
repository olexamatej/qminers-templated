import ast
from pathlib import Path
from types import SimpleNamespace as NS
import tempfile
import unittest

from experiment_tools.execution_observer import ExecutionObserver
from simulator.main import load_strategy_from_file
from simulator.models import PrivateOrderEvent, OrderStatus
from simulator.simulator import ExchangeSimulator, SimulationConfig

ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = ROOT / 'experiments/r3-20261108-021500z-c006-stale-overlay'


def model(**params):
    return load_strategy_from_file(DIRECTORY / 'strategy.py', parameters={'SP_ENABLED': 1, **params})


def attach(p):
    sent, canceled = [], []
    p.send_order = lambda request: (sent.append(request) or 'new' + str(len(sent)))
    p.cancel_order = canceled.append
    return sent, canceled


def fill(p, oid, quantity, remaining=0, timestamp=5000, price=100):
    p.on_private_order_update(PrivateOrderEvent(timestamp_us=timestamp, order_id=oid,
        status=OrderStatus.PARTIALLY_FILLED if remaining else OrderStatus.FILLED,
        filled_quantity=quantity, remaining_quantity=remaining, fill_price=price))


class C006StaleOverlayTests(unittest.TestCase):
    def test_flags_validate_and_disabled_defaults(self):
        p = load_strategy_from_file(DIRECTORY / 'strategy.py')
        self.assertEqual(p.SP_ENABLED, 0)
        for name in ('SP_ENABLED', 'SP_REVERSE', 'SP_EXIT'):
            with self.assertRaises(ValueError):
                model(**{name: 2})

    def test_frozen_detector_is_identical(self):
        def method(path):
            tree = ast.parse(path.read_text())
            return next(ast.dump(n) for n in ast.walk(tree)
                        if isinstance(n, ast.FunctionDef) and n.name == '_sp_observe')
        self.assertEqual(method(DIRECTORY / 'strategy.py'), method(ROOT /
            'experiments/r3-20261108-013500z-stale-passive-exit/frozen/stale_round_trip.py'))

    def test_entry_counts_every_pending_state_and_preserves_parent_quotes(self):
        for sign in (-1, 1):
            for state in (0, 1, 2):
                p = model()
                sent, canceled = attach(p)
                p.inv = sign * 20
                p.orders['quote'] = [sign, 99, 65, state, 0]
                p.sp_side, p.sp_price, p.sp_old_lots = sign, 100, 100
                p._sp_take(0)
                self.assertEqual((sent[0].quantity, canceled), (15, []))
                p._sp_take(100000)
                self.assertEqual(len(sent), 1)
        p = model()
        sent, _ = attach(p)
        p.orders['quote'] = [1, 99, 100, 2, 0]
        p.sp_side, p.sp_price, p.sp_old_lots = 1, 100, 100
        p._sp_take(0)
        self.assertEqual((sent, p.sp_capacity_waits), ([], 1))

    def test_parent_actions_run_first_and_keep_their_capacity(self):
        p = model()
        sent, _ = attach(p)
        p._sp_observe = lambda snapshot, trades: None
        p.sp_side, p.sp_price, p.sp_old_lots = 1, 100, 100
        p._sp_parent_public = lambda snapshot, trades: p.orders.update(quote=[1, 99, 100, 0, 0])
        snapshot = NS(timestamp_us=0, bids=[NS(owner='market', price=99)],
                      asks=[NS(owner='market', price=100)])
        p.on_order_book_change(snapshot, [])
        self.assertEqual((sent, p.sp_capacity_waits), ([], 1))

    def test_actual_opening_fill_starts_clock_in_both_directions(self):
        for sign in (-1, 1):
            p = model()
            sent, _ = attach(p)
            p.sp_side, p.sp_price, p.sp_old_lots = sign, 100, 100
            p._sp_take(0)
            self.assertIsNone(p.sp_entered_us)
            fill(p, 'new1', 10, 15, timestamp=7000)
            fill(p, 'new1', 15, timestamp=7000)
            self.assertEqual((p.inv, p.sp_packet_qty, p.sp_entered_us), (25 * sign, 25, 7000))
            p._sp_exit(1006999, 99, 100)
            self.assertEqual(len(sent), 1)
            p._sp_exit(1007000, 99, 100)
            self.assertEqual((len(sent), sent[-1].quantity), (2, 25))
            self.assertEqual(sent[-1].side.value, 'B' if sign < 0 else 'A')

    def test_reducing_part_does_not_create_a_phantom_opening_packet(self):
        for initial, expected in ((-50, 0), (-15, 10)):
            p = model()
            attach(p)
            p.inv = initial
            p.sp_side, p.sp_price, p.sp_old_lots = 1, 100, 100
            p._sp_take(0)
            fill(p, 'new1', 25)
            self.assertEqual((p.inv, p.sp_packet_qty), (initial + 25, expected))
            self.assertEqual(p.sp_reducing_lots, 25 - expected)
            self.assertEqual(p.sp_packet_sign, 1 if expected else 0)

    def test_parent_fills_close_packet_first_without_second_inventory_update(self):
        p = model()
        sent, _ = attach(p)
        p.sp_side, p.sp_price, p.sp_old_lots = 1, 100, 100
        p._sp_take(0)
        fill(p, 'new1', 25)
        p.orders['parent'] = [-1, 101, 40, 1, 0]
        fill(p, 'parent', 10, 30)
        self.assertEqual((p.inv, p.sp_packet_qty, p.sp_parent_closed), (15, 15, 10))
        p._sp_exit(2000000, 101, 102)
        self.assertEqual(len(sent), 1)
        fill(p, 'parent', 30)
        self.assertEqual((p.inv, p.sp_packet_qty, p.sp_retired), (-15, 0, 1))
        p._sp_exit(3000000, 101, 102)
        self.assertEqual(len(sent), 1)

    def test_exit_reserves_pending_parent_closes_including_cancel_latency(self):
        for state in (0, 1, 2):
            p = model()
            sent, _ = attach(p)
            p.inv = 40
            p.sp_packet_sign, p.sp_packet_qty, p.sp_entered_us = 1, 25, 0
            p.orders['parent'] = [-1, 101, 30, state, 0]
            p._sp_exit(1000000, 101, 102)
            self.assertEqual(sent[0].quantity, 10)
            p._sp_exit(2000000, 101, 102)
            self.assertEqual(len(sent), 1)

    def test_partial_exit_waits_for_private_cancel_then_retries_residual(self):
        p = model()
        sent, _ = attach(p)
        p.inv = 25
        p.sp_packet_sign, p.sp_packet_qty, p.sp_entered_us = 1, 25, 0
        p._sp_exit(1000000, 101, 102)
        fill(p, 'new1', 10, 15, price=101)
        p._sp_exit(1100000, 101, 102)
        self.assertEqual((len(sent), p.inv, p.sp_packet_qty), (1, 15, 15))
        p.on_private_order_update(PrivateOrderEvent(timestamp_us=1100000, order_id='new1', status=OrderStatus.CANCELED))
        p._sp_exit(1200000, 101, 102)
        self.assertEqual(sent[-1].quantity, 15)
        fill(p, 'new2', 15, price=101)
        self.assertEqual((p.inv, p.sp_packet_qty, p.sp_retired, p.sp_exit_volume), (0, 0, 1, 25))

    def test_parent_exit_ablation_sends_no_timeout_and_unknown_fill_is_ignored(self):
        p = model(SP_EXIT=0)
        sent, _ = attach(p)
        p.inv = 25
        p.sp_packet_sign, p.sp_packet_qty, p.sp_entered_us = 1, 25, 0
        p._sp_exit(2000000, 101, 102)
        fill(p, 'unknown', 100)
        self.assertEqual((sent, p.inv, p.sp_packet_qty), ([], 25, 25))

    def test_native_disabled_matches_exact_parent_actions_and_private_events(self):
        self.assertEqual(ExchangeSimulator.__module__, 'simulator._engine_native')
        rows = ['Time,Operation,OrderId,Side,Volume,Price,Lifespan',
                '0,Insert,1,B,100,99,G', '.001,Insert,2,A,100,101,G']
        for k in range(3, 80):
            side, price = ('B', 101) if k % 2 else ('A', 99)
            rows.append(str(k / 10) + ',Insert,' + str(k) + ',' + side + ',5,' + str(price) + ',F')
        outcomes = []
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'tape.csv'
            path.write_text('\n'.join(rows) + '\n')
            for p in (load_strategy_from_file(DIRECTORY / 'baseline.py'), model(SP_ENABLED=0)):
                engine = ExchangeSimulator(p, SimulationConfig(public_depth=20))
                observer = ExecutionObserver(p)
                result = engine.run(path)
                trace = observer.result()
                outcomes.append((result.model_dump(), engine.pnl_curve(result.pnl),
                                 trace['actions_sha256'], trace['private_sha256']))
        self.assertEqual(outcomes[0], outcomes[1])

    def test_native_real_delayed_packet_exits_through_shared_inventory_callback(self):
        self.assertEqual(ExchangeSimulator.__module__, 'simulator._engine_native')
        p = model()
        p._sp_parent_public = lambda snapshot, trades: None
        fills = []
        private = p.on_private_order_update
        def observed(event):
            if event.filled_quantity:
                fills.append((event.timestamp_us, event.fill_price, event.filled_quantity))
            private(event)
        p.on_private_order_update = observed
        rows = ['Time,Operation,OrderId,Side,Volume,Price,Lifespan',
                '0,Insert,1,B,100,99,G', '.001,Insert,2,A,100,100,G',
                '.12,Insert,3,B,10,99,G', '.13,Insert,4,A,10,104,G',
                '.14,Insert,5,B,10,99,G', '.15,Insert,6,A,10,104,G',
                '.2,Cancel,missing,,,,', '.206,Cancel,missing,,,,',
                '1.204,Cancel,missing,,,,', '1.205,Cancel,missing,,,,', '1.211,Cancel,missing,,,,']
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'tape.csv'
            path.write_text('\n'.join(rows) + '\n')
            result = ExchangeSimulator(p, SimulationConfig(public_depth=20)).run(path)
        self.assertEqual(fills, [(205000, 100, 25), (1210000, 99, 25)])
        self.assertEqual((result.pnl, p.inv, p.sp_retired), (-25, 0, 1))


if __name__ == '__main__':
    unittest.main()
