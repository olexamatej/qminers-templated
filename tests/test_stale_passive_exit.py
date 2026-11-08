from pathlib import Path
from types import SimpleNamespace as NS
import tempfile
import unittest

from experiment_tools.execution_observer import ExecutionObserver
from simulator.main import load_strategy_from_file
from simulator.models import OrderStatus, PrivateOrderEvent
from simulator.simulator import ExchangeSimulator, SimulationConfig

DIRECTORY = Path(__file__).resolve().parents[1] / 'experiments/r3-20261108-013500z-stale-passive-exit'


def model(**params):
    return load_strategy_from_file(DIRECTORY / 'strategy.py',
                                   parameters={'CB_ISOLATED': 1, 'CB_TP': 1, **params})


def attach(p):
    sent, canceled = [], []
    p.send_order = lambda request: (sent.append(request) or 'order' + str(len(sent)))
    p.cancel_order = lambda oid: canceled.append(oid)
    return sent, canceled


def enter(p, sign=1):
    p.orders['entry'] = [sign, 100, 25, 0, 4]
    p.on_private_order_update(PrivateOrderEvent(timestamp_us=205000, order_id='entry',
        status=OrderStatus.FILLED, filled_quantity=25, remaining_quantity=0, fill_price=100))


def run_tape(p, tail):
    rows = ['Time,Operation,OrderId,Side,Volume,Price,Lifespan',
            '0,Insert,1,B,100,99,G', '.001,Insert,2,A,100,100,G',
            '.12,Insert,3,B,10,99,G', '.13,Insert,4,A,10,104,G',
            '.14,Insert,5,B,10,99,G', '.15,Insert,6,A,10,104,G',
            '.2,Cancel,missing,,,,', '.206,Cancel,missing,,,,', '.211,Cancel,missing,,,,']
    config = SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100,
        max_potential_position=1000, position_breach_penalty_per_second=10000.)
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / 'tape.csv'
        path.write_text('\n'.join(rows + tail) + '\n')
        engine = ExchangeSimulator(p, config)
        trace = ExecutionObserver(p)
        outcome = engine.run(path)
        return outcome, trace.result(), engine.pnl_curve(outcome.pnl)


class StalePassiveExitTests(unittest.TestCase):
    def test_actual_fill_vwap_sets_target_and_preserves_one_limit(self):
        p = model()
        sent, _ = attach(p)
        enter(p)
        p._cb_exit(206000, 99, 100)
        p._cb_exit(207000, 99, 100)
        self.assertEqual(len(sent), 1)
        self.assertEqual((sent[0].side.value, sent[0].price, sent[0].quantity,
                          sent[0].order_type.value), ('A', 101, 25, 'limit'))

    def test_short_target_is_one_tick_below_actual_entry(self):
        p = model()
        sent, _ = attach(p)
        enter(p, -1)
        p._cb_exit(206000, 99, 100)
        self.assertEqual((sent[0].side.value, sent[0].price, sent[0].quantity), ('B', 99, 25))

    def test_multimatch_vwap_rounds_toward_at_least_one_tick_profit(self):
        p = model()
        sent, _ = attach(p)
        p.orders['entry'] = [1, 101, 25, 0, 4]
        for status, quantity, remaining, price in (
            (OrderStatus.PARTIALLY_FILLED, 10, 15, 100),
            (OrderStatus.FILLED, 15, 0, 101)):
            p.on_private_order_update(PrivateOrderEvent(timestamp_us=205000, order_id='entry',
                status=status, filled_quantity=quantity, remaining_quantity=remaining, fill_price=price))
        p._cb_exit(206000, 100, 101)
        self.assertEqual(sent[0].price, 102)

    def test_timeout_waits_for_cancel_ack_then_exits_remaining_inventory(self):
        p = model()
        sent, canceled = attach(p)
        enter(p)
        p._cb_exit(206000, 99, 100)
        p._cb_exit(1205000, 99, 100)
        p._cb_exit(1206000, 99, 100)
        self.assertEqual((len(sent), canceled), (1, ['order1']))
        p.on_private_order_update(PrivateOrderEvent(timestamp_us=1207000, order_id='order1',
            status=OrderStatus.PARTIALLY_FILLED, filled_quantity=10, remaining_quantity=15, fill_price=101))
        p.on_private_order_update(PrivateOrderEvent(timestamp_us=1210000, order_id='order1',
            status=OrderStatus.CANCELED))
        p._cb_exit(1211000, 99, 100)
        self.assertEqual((sent[-1].quantity, sent[-1].order_type.value), (15, 'ioc'))
        p.on_private_order_update(PrivateOrderEvent(timestamp_us=1216000, order_id='order2',
            status=OrderStatus.FILLED, filled_quantity=15, remaining_quantity=0, fill_price=99))
        self.assertEqual((p.inv, p.cb_completed, p.cb_closed_cash), (0, 1, -5))

    def test_full_profit_fill_during_cancel_race_prevents_ioc_sign_flip(self):
        p = model()
        sent, _ = attach(p)
        enter(p)
        p._cb_exit(206000, 99, 100)
        p._cb_exit(1205000, 99, 100)
        p.on_private_order_update(PrivateOrderEvent(timestamp_us=1207000, order_id='order1',
            status=OrderStatus.FILLED, filled_quantity=25, remaining_quantity=0, fill_price=101))
        p._cb_exit(1211000, 99, 100)
        self.assertEqual((p.inv, p.cb_completed, p.cb_closed_cash, len(sent)), (0, 1, 25, 1))

    def test_native_passive_profit_fill_realizes_the_target(self):
        if ExchangeSimulator.__module__ != 'simulator._engine_native':
            self.skipTest('Native simulator is not built')
        p = model()
        result, _, _ = run_tape(p, ['.22,Insert,7,B,100,101,F'])
        self.assertEqual((result.pnl, result.inventory, p.cb_completed, p.cb_closed_cash), (25, 0, 1, 25))
        self.assertEqual((p.cb_profit_limits, p.cb_exits), (1, 0))

    def test_native_timeout_and_cancel_race(self):
        if ExchangeSimulator.__module__ != 'simulator._engine_native':
            self.skipTest('Native simulator is not built')
        p = model()
        result, _, _ = run_tape(p, ['1.205,Cancel,missing,,,,', '1.211,Cancel,missing,,,,',
                                    '1.217,Cancel,missing,,,,'])
        self.assertEqual((result.pnl, p.cb_closed_cash, p.inv, p.cb_completed), (-25, -25, 0, 1))
        self.assertEqual((p.cb_profit_cancels, p.cb_exits), (1, 1))
        p = model()
        result, _, _ = run_tape(p, ['1.205,Cancel,missing,,,,', '1.207,Insert,7,B,100,101,F',
                                    '1.211,Cancel,missing,,,,'])
        self.assertEqual((result.pnl, p.cb_closed_cash, p.inv, p.cb_completed), (25, 25, 0, 1))
        self.assertEqual((p.cb_profit_cancels, p.cb_exits), (1, 0))

    def test_frozen_defaults_reproduce_the_selected_parent(self):
        from experiment_tools.store import digest, read_json
        folder = DIRECTORY / 'frozen'
        path = folder / 'stale_round_trip.py'
        self.assertEqual(digest(path), read_json(folder / 'export.json')['export_sha256'])
        frozen = load_strategy_from_file(path)
        self.assertEqual((frozen.CB_ISOLATED, frozen.SP_ENABLED, frozen.SP_AGE_US), (1, 1, 100000))
        self.assertEqual((frozen.QUOTE, frozen.TAKE_TH, frozen.SNIPE, frozen.IMPJ_K, frozen.HB_ON), (0, 0, 0, 0, 0))
        if ExchangeSimulator.__module__ != 'simulator._engine_native':
            self.skipTest('Native simulator is not built')
        outcomes = []
        parent = load_strategy_from_file(DIRECTORY / 'baseline.py', parameters={'CB_ISOLATED': 1})
        for strategy in (parent, frozen):
            result, trace, curve = run_tape(strategy, ['1.205,Cancel,missing,,,,', '1.211,Cancel,missing,,,,'])
            outcomes.append((result.model_dump(), curve, trace['actions_sha256'], trace['private_sha256']))
        self.assertEqual(outcomes[0], outcomes[1])
    def test_disabled_exactly_reproduces_ioc_parent(self):
        if ExchangeSimulator.__module__ != 'simulator._engine_native':
            self.skipTest('Native simulator is not built')
        outcomes = []
        for p in (load_strategy_from_file(DIRECTORY / 'baseline.py', parameters={'CB_ISOLATED': 1}),
                  model(CB_TP=0)):
            result, trace, curve = run_tape(p, ['1.205,Cancel,missing,,,,',
                                               '1.211,Cancel,missing,,,,'])
            outcomes.append((result.model_dump(), curve, trace['actions_sha256'], trace['private_sha256']))
        self.assertEqual(outcomes[0], outcomes[1])


if __name__ == '__main__':
    unittest.main()
