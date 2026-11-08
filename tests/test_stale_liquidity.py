from pathlib import Path
from types import SimpleNamespace as NS
import tempfile
import unittest

from experiment_tools.execution_observer import ExecutionObserver as Trace
from experiment_tools.execution_metrics import ExecutionObserver as Metrics
from simulator.main import load_strategy_from_file
from simulator.models import PrivateOrderEvent, OrderStatus
from simulator.simulator import ExchangeSimulator, SimulationConfig

DIRECTORY = Path(__file__).resolve().parents[1] / 'experiments/r3-20261108-011000z-stale-liquidity'


def model(**params):
    return load_strategy_from_file(DIRECTORY / 'strategy.py', parameters=params)


def order(oid, price, quantity=80):
    return NS(order_id=str(oid), price=price, quantity=quantity, owner='market')


def snapshot(now, bids, asks):
    return NS(timestamp_us=now, bids=bids, asks=asks)


def stale_setup(**params):
    p = model(**params)
    bids, asks = [order(1, 99)], [order(2, 100)]
    p._sp_observe(snapshot(0, bids, asks), [])
    for now, side, oid, price in [(120000, 1, 3, 99), (130000, -1, 4, 104),
                                  (140000, 1, 5, 99), (150000, -1, 6, 104)]:
        (bids if side > 0 else asks).append(order(oid, price, 10))
        p._sp_observe(snapshot(now, bids, asks), [])
    p._sp_observe(snapshot(200000, bids, asks), [])
    sent, canceled = [], []
    p.send_order = lambda request: (sent.append(request) or 'extra' + str(len(sent)))
    p.cancel_order = lambda oid: canceled.append(oid)
    return p, bids, asks, sent, canceled


class StaleLiquidityTests(unittest.TestCase):
    def test_old_touch_is_displaced_from_fresh_center(self):
        p, _, _, _, _ = stale_setup()
        self.assertEqual((p.sp_side, p.sp_price, p.sp_old_lots), (1, 100, 80))
        p._sp_take(200000)
        self.assertEqual((p.sp_submits, p.sp_requested), (1, 25))

    def test_mirror_selects_the_other_old_touch(self):
        p, _, _, sent, _ = stale_setup(SP_REVERSE=1)
        self.assertEqual((p.sp_side, p.sp_price), (-1, 99))
        p._sp_take(200000)
        self.assertEqual(sent[0].side.value, 'A')

    def test_age_filter_has_an_agefree_control(self):
        for threshold, expected in ((100000, 0), (0, 1)):
            p, bids, asks, _, _ = stale_setup(SP_AGE_US=threshold)
            asks.append(order(7, 100, 200))
            p._sp_observe(snapshot(210000, bids, asks), [])
            self.assertEqual(p.sp_side, expected)

    def test_old_depth_reveal_is_not_a_fresh_insert(self):
        p, bids, asks, _, _ = stale_setup()
        old = len(p.sp_fresh)
        p._sp_observe(snapshot(201000, bids, asks + [order(0, 110)]), [])
        self.assertEqual(len(p.sp_fresh), old)
        self.assertEqual(p.sp_seen['0'], 201000)

    def test_window_expiration_gap_and_empty_book_reset_signal(self):
        for now, empty in ((400000, False), (1300000, False), (201000, True)):
            p, bids, asks, _, _ = stale_setup()
            p._sp_observe(snapshot(now, bids, [] if empty else asks), [])
            self.assertEqual(p.sp_side, 0)

    def test_pending_cancel_reserves_capacity_until_private_confirmation(self):
        p, _, _, sent, canceled = stale_setup()
        p.orders['old'] = [1, 99, 100, 2, 0]
        p._sp_take(200000)
        self.assertEqual((sent, canceled), ([], []))
        self.assertEqual(p.sp_wait_capacity, 1)
        p.on_private_order_update(PrivateOrderEvent(
            timestamp_us=205000, order_id='old', status=OrderStatus.CANCELED))
        p._sp_take(205000)
        self.assertEqual(sent[0].quantity, 25)

    def test_cancel_and_extra_take_together_never_exceed_available_band(self):
        p, _, _, sent, canceled = stale_setup()
        p.orders['quote'] = [1, 99, 80, 0, 0]
        p._sp_take(200000)
        self.assertEqual(canceled, ['quote'])
        self.assertEqual(sent[0].quantity, 20)
        self.assertEqual(sum(o[2] for o in p.orders.values() if o[0] == 1), 100)
        self.assertEqual(p.orders['quote'][3], 2)

    def test_inventory_pending_ioc_and_unwind_limits(self):
        p, _, _, sent, _ = stale_setup()
        p.inv = 90
        p._sp_take(200000)
        self.assertEqual(sent[0].quantity, 10)
        p, _, _, sent, _ = stale_setup()
        p.orders['ioc'] = [1, 100, 10, 0, 1]
        p._sp_take(200000)
        self.assertFalse(sent)
        for field, value in (('inv', 101), ('unwind_id', 'unwind')):
            p, _, _, sent, _ = stale_setup()
            setattr(p, field, value)
            p._sp_take(200000)
            self.assertFalse(sent)
            self.assertEqual(p.sp_side, 0)

    def test_signal_suppresses_same_side_quote_replenishment(self):
        p, _, _, sent, _ = stale_setup()
        p._side(1, 99)
        self.assertFalse(sent)
        p._side(-1, 101)
        self.assertEqual(len(sent), 1)
        self.assertEqual(sent[0].side.value, 'A')

    def test_extra_purpose_cannot_be_doubled_by_parent_take(self):
        p, _, _, sent, _ = stale_setup()
        p._sp_take(200000)
        p._take(1, 100, 200000)
        self.assertEqual(len(sent), 1)

    def test_purpose_observer_marks_stale_and_legacy_default_is_preserved(self):
        p, _, _, _, _ = stale_setup()
        p._sp_take(200000)
        observer = Metrics(p)
        observer.mid, observer.spread = 101, 1
        observer.private(PrivateOrderEvent(timestamp_us=205000, order_id='extra1',
            status=OrderStatus.FILLED, filled_quantity=25, remaining_quantity=0, fill_price=100))
        self.assertEqual(observer.groups['stale_s1_normal']['volume'], 25)
        self.assertEqual(p.inv, 25)
        dummy = NS(orders={}, on_order_book_change=lambda *args: None,
                   on_private_order_update=lambda *args: None)
        self.assertEqual(Metrics(dummy).sleeves, {8: 'take', 9: 'unwind'})

    def test_enabled_native_ioc_hits_old_quote_after_five_ms(self):
        if ExchangeSimulator.__module__ != 'simulator._engine_native':
            self.skipTest('Native simulator is not built')
        p = model()
        p.QUOTE = p.TAKE_TH = p.IMPJ_K = p.HB_ON = p.SNIPE = 0
        fills = []
        original = p.on_private_order_update

        def private(event):
            if event.filled_quantity:
                fills.append((event.timestamp_us, event.fill_price, event.filled_quantity))
            original(event)

        p.on_private_order_update = private
        rows = ['Time,Operation,OrderId,Side,Volume,Price,Lifespan',
                '0,Insert,1,B,100,99,G', '.001,Insert,2,A,100,100,G',
                '.12,Insert,3,B,10,99,G', '.13,Insert,4,A,10,104,G',
                '.14,Insert,5,B,10,99,G', '.15,Insert,6,A,10,104,G',
                '.2,Cancel,missing,,,,', '.206,Cancel,missing,,,,']
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'tape.csv'
            path.write_text('\n'.join(rows) + '\n')
            config = SimulationConfig(public_depth=20, order_accept_delay_ms=5,
                max_position=100, max_potential_position=1000, position_breach_penalty_per_second=10000.)
            result = ExchangeSimulator(p, config).run(path)
        self.assertEqual(fills, [(205000, 100, 25)])
        self.assertEqual((result.traded_volume, result.inventory, result.breach_penalty), (25, 25, 0))

    def test_disabled_reproduces_native_metrics_curve_and_ordered_traces(self):
        if ExchangeSimulator.__module__ != 'simulator._engine_native':
            self.skipTest('Native simulator is not built')
        rows = ['Time,Operation,OrderId,Side,Volume,Price,Lifespan',
                '0,Insert,1,B,100,99,G', '.001,Insert,2,A,100,101,G']
        for k in range(3, 100):
            side, price = ('B', 101) if k % 2 else ('A', 99)
            rows.append(str(k / 10) + ',Insert,' + str(k) + ',' + side + ',5,' + str(price) + ',F')
        outcomes = []
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'tape.csv'
            path.write_text('\n'.join(rows) + '\n')
            for p in (load_strategy_from_file(DIRECTORY / 'baseline.py'), model(SP_ENABLED=0)):
                config = SimulationConfig(public_depth=20, order_accept_delay_ms=5,
                    max_position=100, max_potential_position=1000, position_breach_penalty_per_second=10000.)
                engine = ExchangeSimulator(p, config)
                trace = Trace(p)
                result = engine.run(path)
                d = trace.result()
                outcomes.append((result.model_dump(), engine.pnl_curve(result.pnl),
                                 d['actions_sha256'], d['private_sha256']))
        self.assertEqual(outcomes[0], outcomes[1])


if __name__ == '__main__':
    unittest.main()
