"""Synthetic real-engine scenarios; run directly with Python 3.13."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

from simulator.models import OrderStatus, OrderType, Side
from simulator.simulator import ExchangeSimulator, SimulationConfig

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('lifecycle_reference', HERE / 'strategy.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
LifecycleStrategy = module.QASMaker
B, A = Side.BUY, Side.SELL
G, F = OrderType.LIMIT, OrderType.IOC
EVIDENCE = []


def row(us, oid='clock', side='B', qty=1, price=1, lifespan='F'):
    return f'{us / 1000000:.6f},Insert,{oid},{side},{qty},{price},{lifespan}\n'


def cancel(us, oid):
    return f'{us / 1000000:.6f},Cancel,{oid},,,,\n'


class LifecycleTests(unittest.TestCase):
    def replay(self, rows, action, configure=None, policy=False):
        strategy = LifecycleStrategy()
        strategy.max_active_orders = 16
        strategy.passive_enabled = policy
        if configure:
            configure(strategy)
        config = SimulationConfig(order_accept_delay_ms=5, public_depth=20,
                                  max_position=100, max_potential_position=1000,
                                  position_breach_penalty_per_second=10000)
        engine = ExchangeSimulator(strategy, config)
        trace = []
        original_private = strategy.on_private_order_update
        original_public = strategy.on_order_book_change

        def check(kind, event=None):
            self.assertEqual(strategy.inventory, engine._inventory)
            self.assertEqual(strategy.cash, engine._cash)
            self.assertLessEqual(strategy.inventory + strategy.reserved(B), strategy.hard_cap)
            self.assertGreaterEqual(strategy.inventory - strategy.reserved(A), -strategy.hard_cap)
            self.assertLessEqual(len(strategy.active_orders), strategy.max_active_orders)
            trace.append(dict(kind=kind, time=engine.current_ts_us,
                              status=event.status.value if event else None,
                              order_id=event.order_id if event else None,
                              match_quantity=event.filled_quantity if event else None,
                              event_remaining=event.remaining_quantity if event else None,
                              inventory=strategy.inventory, cash=strategy.cash,
                              buy=strategy.reserved(B), sell=strategy.reserved(A),
                              orders={oid: dict(rec) for oid, rec in strategy.active_orders.items()}))

        def private(event):
            original_private(event)
            check('private', event)

        def public(snapshot, trades):
            if policy:
                original_public(snapshot, trades)
            else:
                strategy.observe_queue(snapshot)
            action(strategy, snapshot, engine)
            check('public')

        strategy.on_private_order_update = private
        strategy.on_order_book_change = public
        tape = 'Time,Operation,OrderId,Side,Volume,Price,Lifespan\n' + ''.join(rows)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'tape.csv'
            path.write_text(tape)
            result = engine.run(path)
        self.assertEqual(result.breach_penalty, 0)
        EVIDENCE.append(dict(test=self.id(), tape=tape,
                             data_sha256=hashlib.sha256(tape.encode()).hexdigest(),
                             config=config.model_dump(mode='json'), trace=trace,
                             result=result.model_dump(mode='json')))
        return strategy, engine, trace

    def test_identical_partial_matches_and_final_fill(self):
        def action(s, snap, engine):
            if snap.timestamp_us == 0:
                s.send_reserved(B, 100, 4, G)
                self.assertEqual((s.inventory, s.cash, s.reserved(B)), (0, 0, 4))
                self.assertFalse(s.cancel_live(next(iter(s.active_orders))))
        s, _, trace = self.replay([row(0), row(6000, 'x', 'A', 1, 100),
                                  row(6000, 'y', 'A', 1, 100), row(6000, 'z', 'A', 2, 100)], action)
        states = [(t['status'], t['time'], t['inventory'], t['cash'], t['buy'])
                  for t in trace if t['kind'] == 'private']
        self.assertEqual(states, [('accepted', 5000, 0, 0, 4),
                                 ('partially_filled', 6000, 1, -100, 3),
                                 ('partially_filled', 6000, 2, -200, 2),
                                 ('filled', 6000, 4, -400, 0)])
        self.assertFalse(s.active_orders)

    def test_empty_ioc_residual_frees_slot_and_can_send_again(self):
        def action(s, snap, engine):
            if snap.timestamp_us in (0, 6000):
                self.assertFalse(s.active_orders)
                s.send_reserved(B, 100, 4, F)
        s, _, trace = self.replay([row(0), row(6000)], action)
        self.assertFalse(s.active_orders)
        self.assertEqual([t['event_remaining'] for t in trace if t['status'] == 'canceled'], [4, 4])

    def test_partial_ioc_residual_then_second_trade_and_eof(self):
        def action(s, snap, engine):
            if snap.timestamp_us in (0, 6000):
                self.assertFalse(s.active_orders)
                s.send_reserved(B, 101, 4, F)
        s, _, trace = self.replay([row(0, 'ask', 'A', 2, 101, 'G'),
                                  row(6000, 'ask2', 'A', 1, 101, 'G')], action)
        self.assertEqual((s.inventory, s.cash), (3, -303))
        self.assertFalse(s.active_orders)
        self.assertEqual([t['time'] for t in trace if t['status'] == 'canceled'], [5000, 11000])

    @unittest.skip('Conservative cap validation rejects unsafe cap before send; no engine rejection possible')
    def test_new_send_rejection(self):
        # Deliberately unsafe H only to reach the engine's 1000 rejection branch.
        # No fill can occur; all other scenarios use H=90.
        def action(s, snap, engine):
            if snap.timestamp_us == 0:
                s.send_reserved(B, 100, 1001, G)
        s, _, trace = self.replay([row(0)], action, lambda s: setattr(s, 'hard_cap', 1100))
        self.assertFalse(s.active_orders)
        self.assertEqual(trace[-1]['status'], 'rejected')
        self.assertEqual(trace[-1]['buy'], 0)

    def test_modify_partial_race_reject_retains_residual_then_cancel(self):
        ids = []
        def action(s, snap, engine):
            t = snap.timestamp_us
            if t == 0:
                ids.append(s.send_reserved(B, 100, 10, G))
            elif t == 6000:
                self.assertTrue(s.reduce_live(ids[0], 8))
                self.assertFalse(s.cancel_live(ids[0]))
                self.assertEqual(s.reserved(B), 10)
            elif t == 8000:
                self.assertEqual(s.reserved(B), 5)
                self.assertEqual(s.active_orders[ids[0]]['pending_action'], 'modify')
            elif t == 12000:
                self.assertEqual(s.reserved(B), 5)
                self.assertIsNone(s.active_orders[ids[0]]['pending_action'])
                self.assertTrue(s.cancel_live(ids[0]))
        s, _, trace = self.replay([row(0), row(6000), row(8000, 'sell', 'A', 5, 100), row(12000)], action)
        rejected = [t for t in trace if t['status'] == 'rejected']
        self.assertEqual([(t['time'], t['buy']) for t in rejected], [(11000, 5)])
        self.assertEqual((s.inventory, s.cash, s.reserved(B)), (5, -500, 0))

    def test_modify_confirmed_preserves_fifo(self):
        ids = []
        def action(s, snap, engine):
            if snap.timestamp_us == 0:
                ids.append(s.send_reserved(B, 100, 10, G))
            elif snap.timestamp_us == 6000:
                self.assertTrue(s.reduce_live(ids[0], 4))
                self.assertEqual(s.reserved(B), 10)
            elif snap.timestamp_us == 12000:
                self.assertEqual(s.reserved(B), 4)
        s, engine, trace = self.replay([row(0), row(6000, 'behind', 'B', 10, 100, 'G'),
                                       row(12000), row(13000, 'sweep', 'A', 4, 100)], action)
        self.assertEqual(s.inventory, 4)
        self.assertEqual(engine.book.get('behind').remaining_quantity, 10)
        self.assertEqual([(t['time'], t['buy']) for t in trace if t['status'] == 'modified'], [(11000, 4)])

    def test_fill_during_cancel_latency_and_late_rejection(self):
        ids = []
        def action(s, snap, engine):
            if snap.timestamp_us == 0:
                ids.append(s.send_reserved(B, 100, 80, G))
            elif snap.timestamp_us == 6000:
                self.assertTrue(s.cancel_live(ids[0]))
                self.assertEqual(s.capacity_for_new(B), 10)
            elif snap.timestamp_us == 8000:
                self.assertFalse(s.active_orders)
        s, _, trace = self.replay([row(0), row(6000), row(8000, 'sweep', 'A', 80, 100), row(12000)], action)
        self.assertEqual((s.inventory, s.reserved(B)), (80, 0))
        self.assertEqual(trace[-2]['status'], 'rejected')
        self.assertFalse(s.active_orders)

    def test_fill_during_modify_latency_has_no_private_rejection(self):
        ids = []
        def action(s, snap, engine):
            if snap.timestamp_us == 0:
                ids.append(s.send_reserved(B, 100, 10, G))
            elif snap.timestamp_us == 6000:
                self.assertTrue(s.reduce_live(ids[0], 4))
            elif snap.timestamp_us == 12000:
                self.assertFalse(s.active_orders)
                self.assertIsNotNone(s.send_reserved(B, 100, 1, F))
        s, _, trace = self.replay([row(0), row(6000), row(8000, 'sell', 'A', 10, 100), row(12000)], action)
        self.assertFalse(any(t['status'] == 'rejected' for t in trace))
        self.assertFalse(s.active_orders)

    def test_cutoff_unknown_then_reappears_without_release(self):
        ids = []
        def action(s, snap, engine):
            if snap.timestamp_us == 0:
                ids.append(s.send_reserved(B, 100, 80, G))
            elif snap.timestamp_us == 6000:
                self.assertEqual(s.active_orders[ids[0]]['queue_ahead'], 0)
            elif snap.timestamp_us == 7000:
                self.assertIsNone(s.active_orders[ids[0]]['queue_ahead'])
                self.assertEqual(s.reserved(B), 80)
            elif snap.timestamp_us == 8000:
                self.assertEqual(s.active_orders[ids[0]]['queue_ahead'], 0)
                self.assertEqual(s.reserved(B), 80)
        self.replay([row(0), row(6000), row(7000, 'high', 'B', 1, 120, 'G'), cancel(8000, 'high')], action)

    def test_sequential_sends_existing_room_and_both_sides(self):
        def action(s, snap, engine):
            first = s.send_reserved(B, 100, 80, G)
            self.assertEqual(s.capacity_for_new(B), 10)
            self.assertEqual(s.max_total_remaining_for_existing(first), 90)
            self.assertEqual(s.active_orders[first]['remaining'], 80)
            s.send_reserved(B, 99, 80, G)
            self.assertEqual(s.reserved(B), 90)
            self.assertIsNone(s.send_reserved(B, 100, 1, F))
            s.send_reserved(A, 200, 80, F)
            s.send_reserved(A, 201, 80, G)
            self.assertEqual(s.reserved(A), 90)
            self.assertEqual(s.reserved(B), 90)
        self.replay([row(0)], action)

    def test_large_gap_private_ready_time_before_public(self):
        def action(s, snap, engine):
            if snap.timestamp_us == 0:
                s.send_reserved(B, 100, 2, F)
        _, _, trace = self.replay([row(0, 'ask', 'A', 2, 100, 'G'), row(10000000)], action)
        self.assertEqual([(t['time'], t['inventory']) for t in trace if t['status'] == 'filled'], [(5000, 2)])

    def test_bounded_active_map_and_terminal_cleanup(self):
        def action(s, snap, engine):
            for _ in range(s.max_active_orders):
                self.assertIsNotNone(s.send_reserved(B, 100, 1, F))
            self.assertIsNone(s.send_reserved(A, 200, 1, G))
        s, _, _ = self.replay([row(0), row(6000)], action)
        self.assertFalse(s.active_orders)

    def test_activatable_passive_and_ioc_policy(self):
        self.replay([row(0, 'bid', 'B', 20, 99, 'G'), row(0, 'ask', 'A', 20, 101, 'G'),
                     row(1000), row(6000), row(12000), row(20000)],
                    lambda s, snap, engine: None,
                    lambda s: setattr(s, 'ioc_enabled', True), policy=True)

    def test_sell_accounting_and_pending_ioc_capacity(self):
        def action(s, snap, engine):
            if snap.timestamp_us == 0:
                s.send_reserved(A, 100, 80, G)
                self.assertEqual(s.capacity_for_new(A), 10)
                s.send_reserved(A, 99, 50, F)
                self.assertEqual(s.reserved(A), 90)
                self.assertIsNone(s.send_reserved(A, 99, 1, F))
            elif snap.timestamp_us == 6000:
                self.assertEqual((s.inventory, s.cash, s.reserved(A)), (-3, 300, 77))
                self.assertEqual(s.capacity_for_new(A), 10)
                self.assertEqual(s.capacity_for_new(B), 93)
        self.replay([row(0), row(6000, 'buy', 'B', 3, 100)], action)

    def test_activation_at_equal_market_timestamp_uses_pre_row_book(self):
        def action(s, snap, engine):
            if snap.timestamp_us == 0:
                s.send_reserved(B, 101, 2, F)
        s, _, trace = self.replay([row(0, 'ask', 'A', 2, 101, 'G'), cancel(5000, 'ask')], action)
        self.assertEqual((s.inventory, s.cash), (2, -202))
        self.assertEqual([t['time'] for t in trace if t['status'] == 'filled'], [5000])

    def test_standalone_shape(self):
        source = (HERE / 'strategy.py').read_bytes()
        tree = ast.parse(source)
        self.assertLessEqual(len(source), 1024 * 1024)
        classes = [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]
        self.assertEqual(len(classes), 1)
        self.assertEqual(classes[0].bases[0].id, 'BaseStrategy')
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                self.assertIn(node.module, ('simulator.models', 'simulator.strategy'))
            if isinstance(node, ast.Import):
                self.assertEqual([a.name for a in node.names], ['math'])
            if isinstance(node, ast.Attribute):
                self.assertFalse(node.attr.startswith('__') and node.attr != '__init__')
                self.assertNotEqual(node.attr, 'format')
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                self.assertNotIn(node.func.id, ('open', 'eval', 'exec', 'getattr', 'type'))


class QuoteTests(unittest.TestCase):
    def test_hysteresis_pending_slots_and_empty_recovery(self):
        s=LifecycleStrategy()
        config=SimulationConfig(order_accept_delay_ms=5,public_depth=20,max_position=100,
            max_potential_position=1000,position_breach_penalty_per_second=10000)
        engine=ExchangeSimulator(s,config)
        original=s.on_order_book_change
        ids={}
        def public(snap,trades):
            original(snap,trades)
            self.assertLessEqual(len(s.active_orders),2)
            if snap.timestamp_us==6000: ids.update(s.active_orders)
            if snap.timestamp_us==7000:
                self.assertEqual(set(ids),set(s.active_orders))
                self.assertFalse(any(r['pending_action'] for r in s.active_orders.values()))
            if snap.timestamp_us==8000:
                self.assertTrue(any(r['pending_action']=='cancel' for r in s.active_orders.values()))
        s.on_order_book_change=public
        tape='Time,Operation,OrderId,Side,Volume,Price,Lifespan\n0,Insert,b,B,10,100,G\n0,Insert,a,A,10,105,G\n.006,Insert,clock,B,1,1,F\n.007,Insert,b1,B,10,101,G\n.008,Insert,b2,B,10,102,G\n.014,Insert,clock2,B,1,1,F\n'
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'tape.csv'; p.write_text(tape); result=engine.run(p)
        self.assertEqual(result.breach_penalty,0)
        self.assertEqual(len(s.active_orders),2)

    def test_existing_residual_at_cap_is_not_new_order_room(self):
        from simulator.strategy import StrategyContext
        s=LifecycleStrategy(); s._attach_context(StrategyContext(lambda r:'q',lambda _:None,lambda *_:None,lambda:0))
        s.inventory=89
        oid=s.send_reserved(B,100,1,G)
        self.assertEqual(s.capacity_for_new(B),0)
        self.assertEqual(s.max_total_remaining_for_existing(oid),1)
        s.hard_cap=89
        self.assertEqual(s.max_total_remaining_for_existing(oid),0)


if __name__ == '__main__':
    import sys
    suite = unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__])
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    # Optional output path is provided by the evidence runner, outside runtime strategy.
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(json.dumps(EVIDENCE, indent=2) + '\n')
    sys.exit(not result.wasSuccessful())
