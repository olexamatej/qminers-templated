"""Deterministic plan-06 contracts; no economic claim."""
import importlib.util
from pathlib import Path
import tempfile
import unittest
from types import SimpleNamespace

from simulator.models import BookOrderView, OrderBookSnapshot, OrderStatus, PrivateOrderEvent, Side
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import StrategyContext

HERE = Path(__file__).resolve().parent


def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f'{name}.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


m = load('strategy')
Diagnostics = load('diagnostics').Diagnostics


def setup_fake():
    s = m.QueueMaker()
    clock = [0]
    requests, cancels, modifies = [], [], []

    def submit(req):
        requests.append(req)
        return f'u{len(requests)}'

    s._attach_context(StrategyContext(submit, cancels.append,
                                     lambda oid, q: modifies.append((oid, q)), lambda: clock[0]))
    return s, clock, requests, cancels, modifies


def notify(s, oid, status, remaining=0, filled=0, price=None, ts=5000):
    s.on_private_order_update(PrivateOrderEvent(timestamp_us=ts, order_id=oid,
        status=status, remaining_quantity=remaining, filled_quantity=filled, fill_price=price))


class QueueContracts(unittest.TestCase):
    def test_warmup_observes_without_orders(self):
        s, _, requests, cancels, modifies = setup_fake()
        snapshot = OrderBookSnapshot(1000,
            [BookOrderView('bid', Side.BUY, 100, 10, 'market')],
            [BookOrderView('ask', Side.SELL, 104, 10, 'market')])
        s.on_warmup(snapshot, [])
        self.assertEqual((requests, cancels, modifies), ([], [], []))
        self.assertEqual((s.inventory, s.cash), (0, 0))

    def test_multiple_own_orders_and_price_reset(self):
        def view(oid, price, qty, owner='market'):
            return BookOrderView(oid, Side.BUY, price, qty, owner)
        positions = m.queue_positions([
            view('better', 101, 99), view('a', 100, 3), view('u1', 100, 2, 'user'),
            view('b', 100, 5), view('u2', 100, 1, 'user'), view('c', 100, 7)], {'u1', 'u2'})
        self.assertEqual(positions['u1'], dict(market_ahead=3, market_behind=12, total_ahead=3))
        self.assertEqual(positions['u2'], dict(market_ahead=8, market_behind=7, total_ahead=10))
        s, *_ = setup_fake()
        oid = s.submit(Side.BUY, 100, 1)
        s.observe(OrderBookSnapshot(1, [view(oid, 100, 1, 'user')], []))
        self.assertIsNone(s.orders[oid]['entry_queue'])  # acceptance is required

    def test_real_fifo_cancel_partial_modify_cutoff(self):
        s = m.QueueMaker()
        seen, ids, reserves = {}, [], []

        def public(snapshot, trades):
            s.observe(snapshot)
            if snapshot.timestamp_us == 2000:
                ids.append(s.submit(Side.BUY, 100, 4))
            if ids and ids[0] in s.orders:
                rec = s.orders[ids[0]]
                seen[snapshot.timestamp_us] = {
                    'queue': rec['queue'].copy() if rec['queue'] else None,
                    'remaining': rec['remaining'], 'entry_us': rec['entry_observed_us'],
                    'accepted_us': rec['accepted_us'],
                }
            if snapshot.timestamp_us == 11000:
                s.reconcile(Side.BUY, 100, 140, 2)
                reserves.append(s.reserved(Side.BUY))
        s.on_order_book_change = public
        diagnostic = Diagnostics(s)
        tape = '''Time,Operation,OrderId,Side,Volume,Price,Lifespan
0,Insert,a,B,3,100,G
0.001,Insert,b,B,5,100,G
0.002,Insert,ask,A,20,140,G
0.008,Insert,c,B,7,100,G
0.009,Cancel,a,,,,
0.010,Insert,sell1,A,2,100,F
0.011,Cancel,absent,,,,
0.017,Cancel,absent,,,,
0.018,Insert,sell2,A,3,100,F
0.019,Insert,better,B,1,130,G
0.020,Cancel,better,,,,
0.021,Insert,sell3,A,3,100,F
'''
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'fifo.csv'
            path.write_text(tape)
            engine = ExchangeSimulator(s, SimulationConfig(order_accept_delay_ms=5, public_depth=20,
                max_position=100, max_potential_position=1000, position_breach_penalty_per_second=10000))
            result = engine.run(path)
        self.assertEqual(seen[8000]['queue'], dict(market_ahead=8, market_behind=7, total_ahead=8))
        self.assertEqual(seen[9000]['queue']['market_ahead'], 5)
        self.assertEqual(seen[10000]['queue']['market_ahead'], 3)
        self.assertEqual(seen[8000]['accepted_us'], 7000)
        self.assertEqual(seen[8000]['entry_us'], 8000)
        self.assertEqual(reserves, [4])  # pending modify does not release capacity
        self.assertEqual(seen[17000]['remaining'], 2)
        self.assertEqual(seen[18000]['queue'], dict(market_ahead=0, market_behind=7, total_ahead=0))
        self.assertIsNone(seen[19000]['queue'])
        self.assertEqual(seen[19000]['remaining'], 2)
        self.assertEqual(result.inventory, 2)  # modify kept priority ahead of c
        self.assertEqual(result.cash, -200)
        self.assertEqual(result.breach_penalty, 0)
        self.assertEqual(s.inventory, result.inventory)
        self.assertEqual(s.cash, result.cash)
        report = diagnostic.finish(engine.current_ts_us, result)
        self.assertEqual(report['quotes'][ids[0]]['entry_observation_delay_us'], 1000)
        self.assertEqual(report['matches'][0]['queue']['market_ahead'], 0)
        self.assertEqual(report['matches'][0]['queue_age_us'], 1000)
        self.assertEqual(report['markout_missing'], 1)  # horizon beyond EOF, no invented label
        self.assertEqual(report['quoted_order_us'], 14000)
        self.assertGreater(report['last_observed_queue_bucket_us']['unknown'], 0)

    def test_cancel_latency_reservation_fill_race_and_no_double_count(self):
        s, clock, _, cancels, _ = setup_fake()
        s.hard_limit = 2
        oid = s.submit(Side.BUY, 100, 2)
        self.assertEqual(s.capacity(Side.BUY), 0)
        notify(s, oid, OrderStatus.ACCEPTED, remaining=2)
        s.request_cancel(oid)
        s.request_cancel(oid)
        self.assertEqual(cancels, [oid])
        self.assertEqual(s.reserved(Side.BUY), 2)
        notify(s, oid, OrderStatus.PARTIALLY_FILLED, remaining=1, filled=1, price=100)
        self.assertEqual((s.inventory, s.cash, s.reserved(Side.BUY)), (1, -100, 1))
        self.assertEqual(s.capacity(Side.BUY), 0)
        notify(s, oid, OrderStatus.FILLED, filled=1, price=100)
        notify(s, oid, OrderStatus.REJECTED)
        self.assertFalse(s.orders)
        self.assertEqual((s.inventory, s.cash), (2, -200))
        self.assertEqual(s.capacity(Side.SELL), 4)  # opposite orders never netted

    def test_rejection_modify_and_zero_size(self):
        s, _, _, cancels, modifies = setup_fake()
        oid = s.submit(Side.BUY, 100, 4)
        notify(s, oid, OrderStatus.ACCEPTED, remaining=4)
        s.reconcile(Side.BUY, 100, 103, 2)
        self.assertEqual(modifies, [(oid, 2)])
        notify(s, oid, OrderStatus.PARTIALLY_FILLED, remaining=1, filled=3, price=100)
        notify(s, oid, OrderStatus.REJECTED, remaining=1)
        self.assertEqual(s.orders[oid]['remaining'], 1)
        self.assertIsNone(s.orders[oid]['pending'])
        s.reconcile(Side.BUY, 100, 103, 0)
        self.assertEqual(cancels, [oid])
        self.assertEqual(len(modifies), 1)
        notify(s, oid, OrderStatus.CANCELED, remaining=1)
        oid2 = s.submit(Side.SELL, 103, 1)
        notify(s, oid2, OrderStatus.REJECTED)
        self.assertFalse(s.orders)

    def test_keep_vs_requote_and_risk_precedence(self):
        for persistence, expected in [(True, 0), (False, 1)]:
            s, _, _, cancels, _ = setup_fake()
            s.persistence = persistence
            oid = s.submit(Side.BUY, 100, 1)
            notify(s, oid, OrderStatus.ACCEPTED, remaining=1)
            s.reconcile(Side.BUY, 101, 104, 1)
            self.assertEqual(len(cancels), expected)
            if persistence:
                s.inventory = s.hard_limit
                s.reconcile(Side.BUY, 100, 104, 1)
                self.assertEqual(cancels, [oid])

    def test_unfilled_quotes_are_right_censored(self):
        s, _, _, _, _ = setup_fake()
        diag = Diagnostics(s)
        oid = s.submit(Side.BUY, 100, 1)
        notify(s, oid, OrderStatus.ACCEPTED, remaining=1)
        report = diag.finish(9000, SimpleNamespace(pnl=0))
        self.assertTrue(report['quotes'][oid]['right_censored'])
        self.assertEqual(report['quotes'][oid]['end_us'], 9000)
        self.assertEqual(report['quoted_order_us'], 4000)
        self.assertFalse(report['matches'])


class ToxicityContracts(unittest.TestCase):
    def test_three_policies_on_front_back_unknown_and_both_sides(self):
        for side in (Side.BUY, Side.SELL):
            s, *_ = setup_fake()
            oid = s.submit(side, 100, 1)
            notify(s, oid, OrderStatus.ACCEPTED, remaining=1)
            rec = s.orders[oid]
            for policy, at_half, at_seven in [('blind', False, True), ('deep', False, False), ('gemini', True, True)]:
                s.queue_policy = policy
                rec['queue'] = dict(market_ahead=0, market_behind=10, total_ahead=0)
                self.assertEqual(s.toxic(rec, 0.5), at_half)
                self.assertEqual(s.toxic(rec, 0.7), at_seven)
                self.assertTrue(s.toxic(rec, 0.9))
                self.assertFalse(s.toxic(rec, -0.9))
                for q in [None, dict(market_ahead=10, market_behind=0, total_ahead=10)]:
                    rec['queue'] = q
                    self.assertFalse(s.toxic(rec, 0.5))
                    self.assertTrue(s.toxic(rec, 0.7))

    def test_add_off_band_and_hysteresis_ablation(self):
        s, _, requests, cancels, _ = setup_fake()
        s.reconcile(Side.BUY, 100, 103, 1, adverse=0.3)
        self.assertFalse(requests)
        s.reconcile(Side.BUY, 100, 103, 1, adverse=0.1)
        oid = next(iter(s.orders))
        notify(s, oid, OrderStatus.ACCEPTED, remaining=1)
        s.reconcile(Side.BUY, 100, 103, 1, adverse=0.3)
        self.assertFalse(cancels)
        s.gate_hysteresis = False
        s.reconcile(Side.BUY, 100, 103, 1, adverse=0.3)
        self.assertEqual(cancels, [oid])

    def test_deep_queue_never_overrides_risk_or_pending_cancel(self):
        s, _, _, cancels, _ = setup_fake()
        s.queue_policy = 'deep'
        oid = s.submit(Side.BUY, 100, 1)
        notify(s, oid, OrderStatus.ACCEPTED, remaining=1)
        s.orders[oid]['queue'] = dict(market_ahead=0, market_behind=10, total_ahead=0)
        s.inventory = s.hard_limit
        s.reconcile(Side.BUY, 100, 103, 1, adverse=0.7)
        self.assertEqual(cancels, [oid])
        self.assertEqual(s.reserved(Side.BUY), 1)
        s.reconcile(Side.BUY, 100, 103, 1, adverse=0.9)
        self.assertEqual(cancels, [oid])


class DiagnosticContracts(unittest.TestCase):
    def test_observed_markout_and_trade_log_classification(self):
        s, *_ = setup_fake()
        s.on_order_book_change = lambda snapshot, trades: s.observe(snapshot)
        diag = Diagnostics(s, horizon_us=2000)
        oid = s.submit(Side.BUY, 100, 1)
        notify(s, oid, OrderStatus.ACCEPTED, remaining=1)
        notify(s, oid, OrderStatus.FILLED, filled=1, price=100, ts=6000)
        snapshot = OrderBookSnapshot(9000, [BookOrderView('b', Side.BUY, 101, 5, 'market')],
                                     [BookOrderView('a', Side.SELL, 103, 5, 'market')])
        s.on_order_book_change(snapshot, [])
        report = diag.finish(9000, SimpleNamespace(pnl=2))
        self.assertEqual(report['matches'][0]['markout_ticks'], 2)
        self.assertEqual(report['matches'][0]['markout_observed_us'], 9000)
        self.assertEqual(report['bucket_markouts']['unknown']['mean_markout_ticks'], 2)
        self.assertEqual(report['markout_missing'], 0)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'trades.csv'
            path.write_text('quantity,maker_owner,taker_owner\n2,user,market\n3,market,user\n9,market,market\n')
            self.assertEqual(load('diagnostics').trade_quantities(path),
                             {'maker_quantity': 2, 'taker_quantity': 3})


if __name__ == '__main__':
    unittest.main(verbosity=2)
