"""Bounded synthetic histories; no market-data access or economic claims."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

from simulator.models import BookOrderView, OrderBookSnapshot, OrderRequest, OrderStatus, OrderType, PrivateOrderEvent, Side, Trade
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import StrategyContext

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.InsertFairMM


Baseline = load(HERE / 'baseline_hb25.py')
Reserved = load(HERE / 'reserve_cancel.py')
EVIDENCE = []


def event(oid, status, filled=0, remaining=0):
    return PrivateOrderEvent(timestamp_us=0, order_id=oid, status=status,
                             filled_quantity=filled, remaining_quantity=remaining)


def context(strategy):
    sent, canceled = [], []
    def send(request):
        sent.append(request)
        return str(len(sent))
    strategy._attach_context(StrategyContext(send, canceled.append, lambda *_: None, lambda: 0))
    return sent, canceled


class Accounting(unittest.TestCase):
    def test_fill_partitions(self):
        count = 0
        for cls in (Baseline, Reserved):
            for sign in (-1, 1):
                for quantity in (1, 2, 7, 40, 100):
                    for first in range(quantity):
                        strategy = cls()
                        context(strategy)
                        strategy.orders['x'] = [sign, 100, quantity, 0, 0]
                        strategy.on_private_order_update(event('x', OrderStatus.ACCEPTED, remaining=quantity))
                        strategy._cancel_quotes()
                        if first:
                            strategy.on_private_order_update(event('x', OrderStatus.PARTIALLY_FILLED, first, quantity-first))
                        self.assertEqual(strategy.inv, sign*first)
                        self.assertEqual(strategy.orders['x'][2], quantity-first)
                        self.assertEqual(strategy.orders['x'][3], 2)
                        strategy.on_private_order_update(event('x', OrderStatus.FILLED, quantity-first))
                        strategy.on_private_order_update(event('x', OrderStatus.REJECTED))
                        self.assertEqual(strategy.inv, sign*quantity)
                        self.assertEqual(strategy.orders, {})
                        count += 1
        EVIDENCE.append({'history':'partial-fill while cancel pending, full fill, late cancel rejection', 'cases':count})

    def test_reject_and_ioc_cleanup(self):
        for cls in (Baseline, Reserved):
            s = cls(); context(s)
            s.orders['x'] = [1, 100, 100, 0, 1]
            s.on_private_order_update(event('x', OrderStatus.REJECTED))
            self.assertEqual(s.orders, {})
            s.orders['x'] = [1, 100, 100, 0, 1]
            s.on_private_order_update(event('x', OrderStatus.ACCEPTED, remaining=100))
            s.on_private_order_update(event('x', OrderStatus.PARTIALLY_FILLED, 40, 60))
            s.on_private_order_update(event('x', OrderStatus.CANCELED, remaining=60))
            self.assertEqual(s.inv, 40)
            self.assertEqual(s.orders, {})

    def test_cancel_reservation_and_switch(self):
        for cls, reserve in ((Baseline, False), (Reserved, True)):
            for sign in (-1, 1):
                s = cls(); sent, canceled = context(s)
                s.orders['old'] = [sign, 100, 100, 1, 0]
                s._side(sign, 100+sign*2)
                self.assertEqual(len(sent), 0 if reserve else 1)
                self.assertEqual(canceled, ['old'])
                self.assertEqual(s.orders['old'][3], 2)
        s = Reserved(); s.RESERVE_CANCEL = 0
        sent, _ = context(s)
        s.orders['old'] = [1, 100, 100, 1, 0]
        s._take(1, 110, 6000)
        self.assertEqual(sent[0].quantity, 100)

    def test_sizing_bounds_and_disabled_equivalence(self):
        cases = 0
        for sign in (-1, 1):
            for inv in (-100, -50, 0, 50, 100):
                room = 100-sign*inv
                for qty in sorted(set((1, max(1,room//2), max(1,room)))):
                    for state in (0, 1, 2):
                        for method in ('_side', '_take', '_jtake'):
                            traces = []
                            for cls, enabled in ((Baseline, False), (Reserved, False), (Reserved, True)):
                                s = cls(); s.RESERVE_CANCEL = enabled; s.inv = inv
                                sent, canceled = context(s)
                                s.orders['old'] = [sign, 100, qty, state, 0]
                                if method == '_side':
                                    s._side(sign, 100+sign*2)
                                else:
                                    getattr(s, method)(sign, 100+sign*2, 0)
                                traces.append(([r.model_dump(mode='json') for r in sent], canceled, s.orders))
                                if enabled:
                                    total = sum(o[2] for o in s.orders.values() if o[0] == sign)
                                    self.assertLessEqual(sign*inv+total, max(100, sign*inv+qty))
                            self.assertEqual(traces[0], traces[1])
                            cases += 1
        EVIDENCE.append({'history':'sizing bound and flag-off equivalence', 'cases':cases,
                         'signs':[-1,1], 'inventories':[-100,-50,0,50,100],
                         'states':['sent','live','cancel pending'], 'consumers':['_side','_take','_jtake']})

    def test_actual_hb_public_callback(self):
        for cls in (Baseline, Reserved):
            s = cls(); sent, canceled = context(s)
            s.vg_until = 1_000_000
            s.orders['old'] = [1, 100, 100, 1, 0]
            bids = [BookOrderView('1', Side.BUY, 100, 100, 'market')]
            asks = [BookOrderView('2', Side.SELL, 101, 100, 'market')]
            trade = Trade(timestamp_us=10000, price=101, quantity=1000,
                          taker_order_id='3', maker_order_id='4', taker_owner='market',
                          maker_owner='market', book_side='ask')
            s.on_order_book_change(OrderBookSnapshot(10000, bids, asks), [trade])
            self.assertLess(s.pred, 0.5+s.TAKE_TH_G)
            self.assertGreater(s.p_hb, s.HB_TH)
            self.assertEqual(s.n_hb, 1)
            self.assertEqual(len(sent), 1 if cls is Baseline else 0)
            self.assertEqual(canceled, ['old'])
            s.on_order_book_change(OrderBookSnapshot(10001, bids, asks), [])
            self.assertEqual(len(sent), 1 if cls is Baseline else 0)
            self.assertEqual(s.n_hb, 2)
            EVIDENCE.append({'history':'actual unchanged IFJ/HB forecasts through public callback',
                             'strategy':cls.__module__, 'ifj_forecast':s.pred, 'hb_forecast':s.p_hb,
                             'hb_trigger_count':s.n_hb, 'actual_take_sends':s.n_take,
                             'note':'n_hb counts qualifying trigger attempts, including blocked sends'})

    def test_native_latency_race(self):
        self.assertEqual(ExchangeSimulator.__module__, 'simulator._engine_native')
        for cls in (Baseline, Reserved):
            for sell_at in (10999, 11000, 11001):
                s = cls()
                events = []
                original_private = s.on_private_order_update
                def private(e):
                    original_private(e)
                    events.append({'t':e.timestamp_us, 'id':e.order_id, 'status':e.status.value,
                                   'filled':e.filled_quantity, 'remaining':e.remaining_quantity, 'inv':s.inv})
                def public(snapshot, trades):
                    s.b1, s.a1, s.now_cb = 90, 110, snapshot.timestamp_us
                    if snapshot.timestamp_us == 1:
                        s._side(1, 100)
                    elif snapshot.timestamp_us == 6000:
                        s._take(1, 110, 6000)
                s.on_order_book_change = public
                s.on_private_order_update = private
                cfg = SimulationConfig(order_accept_delay_ms=5, public_depth=20, max_position=100,
                                       max_potential_position=1000, position_breach_penalty_per_second=10000)
                with tempfile.TemporaryDirectory(prefix='ifj-execution-') as tmp:
                    tape = Path(tmp)/'synthetic.csv'
                    tape.write_text('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n'
                                    '0,Insert,ask,A,1000,110,G\n'
                                    '0.000001,Insert,bid,B,1000,90,G\n'
                                    '0.006,Insert,deep,B,1,89,G\n'
                                    f'{sell_at/1000000:.6f},Insert,sell,A,40,100,F\n'
                                    '0.020,Cancel,deep,,,,\n')
                    engine = ExchangeSimulator(s, cfg)
                    result = engine.run(tape)
                expected = 100 if cls is Baseline else (40 if sell_at < 11000 else 0)
                peak = max(e['inv'] for e in events)
                self.assertEqual(peak, (140 if sell_at < 11000 else 100) if cls is Baseline else expected)
                self.assertEqual(result.inventory, expected)
                self.assertEqual(s.inv, result.inventory)
                self.assertEqual(s.orders, {})
                EVIDENCE.append({'strategy':cls.__module__, 'sell_at_us':sell_at,
                                 'inventory':result.inventory,'peak_inventory':peak,'penalty':result.breach_penalty,'events':events})

    def test_native_terminal_events(self):
        for cls in (Baseline, Reserved):
            for mode in ('send-reject', 'partial-ioc', 'cancel-before-accept'):
                s = cls()
                seen = []
                original = s.on_private_order_update
                def private(e):
                    original(e)
                    seen.append((e.timestamp_us, e.status.value, s.inv, len(s.orders)))
                def public(snapshot, trades):
                    if snapshot.timestamp_us == 1:
                        if mode == 'send-reject':
                            s.MAX_POS = s.ORDER_SIZE = 1001
                            s._side(1, 100)
                        elif mode == 'partial-ioc':
                            s._take(1, 110, 1)
                        else:
                            s._side(1, 100)
                    if snapshot.timestamp_us == 2 and mode == 'cancel-before-accept':
                        s._cancel_quotes()
                s.on_order_book_change, s.on_private_order_update = public, private
                with tempfile.TemporaryDirectory(prefix='ifj-terminal-') as tmp:
                    tape = Path(tmp)/'synthetic.csv'
                    tape.write_text('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n'
                                    '0,Insert,ask,A,40,110,G\n'
                                    '0.000001,Insert,bid,B,1,90,G\n'
                                    '0.000002,Insert,deep,B,1,89,G\n'
                                    '0.020,Cancel,deep,,,,\n')
                    result = ExchangeSimulator(s, SimulationConfig(order_accept_delay_ms=5,
                        public_depth=20, max_position=100, max_potential_position=1000,
                        position_breach_penalty_per_second=10000)).run(tape)
                expected = {'send-reject':['rejected'], 'partial-ioc':['accepted','partially_filled','canceled'],
                            'cancel-before-accept':['accepted','canceled']}[mode]
                self.assertEqual([e[1] for e in seen], expected)
                self.assertEqual(s.orders, {})
                self.assertEqual(s.inv, 40 if mode == 'partial-ioc' else 0)
                self.assertEqual(result.inventory, s.inv)
                if mode == 'cancel-before-accept':
                    self.assertEqual([e[0] for e in seen], [5001,5002])
                EVIDENCE.append({'strategy':cls.__module__, 'history':mode, 'events':seen})


if __name__ == '__main__':
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Accounting)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    (HERE/'synthetic-evidence.json').write_text(json.dumps({'backend':ExchangeSimulator.__module__,
        'tests':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),
        'histories':EVIDENCE}, indent=2)+'\n')
    raise SystemExit(not result.wasSuccessful())
