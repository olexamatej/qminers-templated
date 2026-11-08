from pathlib import Path
from types import SimpleNamespace as NS
import tempfile
import unittest

from experiment_tools.execution_observer import ExecutionObserver
from simulator.main import load_strategy_from_file
from simulator.models import PrivateOrderEvent, OrderStatus
from simulator.simulator import ExchangeSimulator, SimulationConfig

DIRECTORY = Path(__file__).resolve().parents[1] / 'experiments/r3-20261108-012500z-stale-capacity'


def model(**params):
    return load_strategy_from_file(DIRECTORY / 'strategy.py', parameters=params)


def attach(p):
    sent, canceled = [], []
    p.send_order = lambda request: (sent.append(request) or 'order' + str(len(sent)))
    p.cancel_order = lambda oid: canceled.append(oid)
    return sent, canceled


class StaleCapacityTests(unittest.TestCase):
    def test_reserve_limits_ordinary_quotes_and_takes_to_75(self):
        p = model(CB_RESERVE=25, SP_ENABLED=0)
        sent, _ = attach(p)
        p._side(1, 99)
        self.assertEqual(sent[0].quantity, 75)
        p = model(CB_RESERVE=25, SP_ENABLED=0)
        sent, _ = attach(p)
        p._take(1, 100, 0)
        self.assertEqual(sent[0].quantity, 75)

    def test_reserve_counts_new_and_already_pending_cancels(self):
        for state in (0, 1, 2):
            p = model(CB_RESERVE=25, SP_ENABLED=0)
            sent, _ = attach(p)
            p.orders['old'] = [1, 99, 60, state, 0]
            p._take(1, 100, 0)
            self.assertEqual(sent[0].quantity, 15)
        p = model(CB_RESERVE=25, SP_ENABLED=0)
        sent, _ = attach(p)
        p.orders['old'] = [1, 98, 60, 2, 0]
        p._side(1, 99)
        self.assertEqual(sent[0].quantity, 15)

    def test_stale_entry_can_use_the_reserved_band(self):
        p = model(CB_RESERVE=25)
        sent, _ = attach(p)
        p.inv, p.sp_side, p.sp_price, p.sp_old_lots = 75, 1, 100, 100
        p._sp_take(0)
        self.assertEqual(sent[0].quantity, 25)

    def test_isolated_disables_every_parent_entry_and_quote_branch(self):
        p = model(CB_ISOLATED=1)
        self.assertEqual((p.QUOTE, p.TAKE_TH, p.SNIPE, p.IMPJ_K, p.HB_ON), (0, 0, 0, 0, 0))
        self.assertEqual(p.MAX_POS, 100)

    def test_isolated_allows_only_one_pending_or_filled_packet(self):
        p = model(CB_ISOLATED=1)
        sent, _ = attach(p)
        p.sp_side, p.sp_price, p.sp_old_lots = 1, 100, 100
        p._sp_take(0)
        p.sp_side, p.sp_price = -1, 99
        p._sp_take(100000)
        self.assertEqual(len(sent), 1)
        p.on_private_order_update(PrivateOrderEvent(timestamp_us=5000, order_id='order1',
            status=OrderStatus.FILLED, filled_quantity=25, fill_price=100))
        self.assertEqual(p.cb_entered_us, 5000)
        p._sp_take(100000)
        self.assertEqual(len(sent), 1)
        p._cb_exit(1004999, 99, 100)
        self.assertEqual(len(sent), 1)
        p._cb_exit(1005000, 99, 100)
        self.assertEqual((len(sent), sent[-1].side.value, sent[-1].quantity), (2, 'A', 25))

    def test_realized_packet_cash_counts_multimatch_entry_and_exit_once(self):
        p = model(CB_ISOLATED=1)
        attach(p)
        p.orders['entry'] = [1, 100, 25, 0, 4]
        p.on_private_order_update(PrivateOrderEvent(timestamp_us=1000, order_id='entry',
            status=OrderStatus.PARTIALLY_FILLED, filled_quantity=10, remaining_quantity=15, fill_price=100))
        p.on_private_order_update(PrivateOrderEvent(timestamp_us=1000, order_id='entry',
            status=OrderStatus.FILLED, filled_quantity=15, fill_price=101))
        self.assertEqual((p.inv, p.cb_entered_us), (25, 1000))
        p.orders['exit'] = [-1, 102, 25, 0, 5]
        p.unwind_id = 'exit'
        p.on_private_order_update(PrivateOrderEvent(timestamp_us=1006000, order_id='exit',
            status=OrderStatus.FILLED, filled_quantity=25, fill_price=102))
        self.assertEqual((p.inv, p.cb_completed, p.cb_closed_cash), (0, 1, 35))
        self.assertEqual((p.cb_packet_cash, p.cb_entered_us, p.unwind_id), (0, None, None))
        p.on_private_order_update(PrivateOrderEvent(timestamp_us=1006000, order_id='unknown',
            status=OrderStatus.CANCELED))
        self.assertEqual(p.cb_completed, 1)

    def test_partial_exit_waits_for_cancel_then_retries_only_remaining_inventory(self):
        p = model(CB_ISOLATED=1)
        sent, _ = attach(p)
        p.inv, p.cb_entered_us, p.cb_packet_cash = 25, 1000, -2500
        p._cb_exit(1001000, 101, 102)
        p.on_private_order_update(PrivateOrderEvent(timestamp_us=1006000, order_id='order1',
            status=OrderStatus.PARTIALLY_FILLED, filled_quantity=10, remaining_quantity=15, fill_price=101))
        p._cb_exit(1007000, 101, 102)
        self.assertEqual(len(sent), 1)
        p.on_private_order_update(PrivateOrderEvent(timestamp_us=1006000, order_id='order1',
            status=OrderStatus.CANCELED))
        p._cb_exit(1008000, 101, 102)
        self.assertEqual(sent[-1].quantity, 15)
        p.on_private_order_update(PrivateOrderEvent(timestamp_us=1013000, order_id='order2',
            status=OrderStatus.FILLED, filled_quantity=15, fill_price=101))
        self.assertEqual((p.inv, p.cb_completed, p.cb_closed_cash), (0, 1, 25))
        p._cb_exit(1014000, 101, 102)
        self.assertEqual(len(sent), 2)

    def test_native_round_trip_includes_both_real_delays_and_spread(self):
        if ExchangeSimulator.__module__ != 'simulator._engine_native':
            self.skipTest('Native simulator is not built')
        p = model(CB_ISOLATED=1)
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
                '.2,Cancel,missing,,,,', '.206,Cancel,missing,,,,',
                '1.204,Cancel,missing,,,,', '1.205,Cancel,missing,,,,', '1.211,Cancel,missing,,,,']
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'tape.csv'
            path.write_text('\n'.join(rows) + '\n')
            config = SimulationConfig(public_depth=20, order_accept_delay_ms=5,
                max_position=100, max_potential_position=1000, position_breach_penalty_per_second=10000.)
            result = ExchangeSimulator(p, config).run(path)
        self.assertEqual(fills, [(205000, 100, 25), (1210000, 99, 25)])
        self.assertEqual((result.pnl, result.inventory, p.cb_completed, p.cb_closed_cash), (-25, 0, 1, -25))

    def test_zero_allocation_modes_reproduce_old_aged_native_trace(self):
        if ExchangeSimulator.__module__ != 'simulator._engine_native':
            self.skipTest('Native simulator is not built')
        outcomes = []
        rows = ['Time,Operation,OrderId,Side,Volume,Price,Lifespan',
                '0,Insert,1,B,100,99,G', '.001,Insert,2,A,100,101,G']
        for k in range(3, 80):
            side, price = ('B', 101) if k % 2 else ('A', 99)
            rows.append(str(k / 10) + ',Insert,' + str(k) + ',' + side + ',5,' + str(price) + ',F')
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'tape.csv'
            path.write_text('\n'.join(rows) + '\n')
            for p in (load_strategy_from_file(DIRECTORY / 'baseline.py'), model()):
                config = SimulationConfig(public_depth=20, order_accept_delay_ms=5,
                    max_position=100, max_potential_position=1000, position_breach_penalty_per_second=10000.)
                engine = ExchangeSimulator(p, config)
                observer = ExecutionObserver(p)
                result = engine.run(path)
                trace = observer.result()
                outcomes.append((result.model_dump(), engine.pnl_curve(result.pnl),
                                 trace['actions_sha256'], trace['private_sha256']))
        self.assertEqual(outcomes[0], outcomes[1])


if __name__ == '__main__':
    unittest.main()
