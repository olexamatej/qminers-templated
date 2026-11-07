"""Compare the installed engine with the Python source, including callback order."""

import importlib.util
import json
import random
import sys
import tempfile
import unittest
from pathlib import Path

from simulator import simulator
from simulator.models import OrderRequest, OrderType, Side
from simulator.strategy import BaseStrategy


def python_engine():
    path = Path(__file__).resolve().parents[1] / 'simulator' / 'simulator.py'
    spec = importlib.util.spec_from_file_location('simulator._reference', path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    module.ExchangeSimulator = module.PythonExchangeSimulator
    module.OrderBook = module.PythonOrderBook
    return module


class ExercisingStrategy(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.trace = []
        self.resting = None

    def on_order_book_change(self, snapshot, trades):
        self.trace.append(('public', snapshot.model_dump(mode='json'),
                           [trade.model_dump(mode='json') for trade in trades]))
        timestamp = snapshot.timestamp_us
        if timestamp == 2_000:
            self.send_order(OrderRequest(side=Side.BUY, price=103, quantity=8, order_type=OrderType.IOC))
        elif timestamp == 3_000:
            self.resting = self.send_order(OrderRequest(
                side=Side.SELL, price=105, quantity=8, order_type=OrderType.LIMIT))
        elif timestamp == 9_000:
            self.modify_order(self.resting, 5)
            self.modify_order(self.resting, 8)
            self.modify_order('unknown', 1)
        elif timestamp == 16_000:
            self.cancel_order(self.resting)
            self.cancel_order('unknown')
        elif timestamp == 22_000:
            self.send_order(OrderRequest(side=Side.BUY, price=110, quantity=1001, order_type=OrderType.IOC))
        elif timestamp == 28_000:
            self.send_order(OrderRequest(side=Side.SELL, price=100, quantity=2, order_type=OrderType.IOC))
        # A strategy may mutate its own snapshot lists without changing later feeds.
        snapshot.bids.clear()
        snapshot.asks.clear()

    def on_private_order_update(self, event):
        self.trace.append(('private', event.model_dump(mode='json'), self.now_us()))


class SimulatorEquivalenceTests(unittest.TestCase):
    def test_non_crossing_limit_still_calls_overridden_maker_lookup(self):
        tape = ('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n'
                '0,Insert,b,B,2,100,G\n.001,Insert,a,A,2,102,G\n')
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'tape.csv'
            path.write_text(tape)
            traces = []
            for module in (python_engine(), simulator):
                calls = []

                class Strategy(BaseStrategy):
                    def on_order_book_change(self, snapshot, trades):
                        if snapshot.timestamp_us == 0:
                            original = engine.book.best_opposite_order

                            def lookup(side, *, allow_user_orders=False):
                                calls.append((side, allow_user_orders))
                                return original(side, allow_user_orders=allow_user_orders)

                            engine.book.best_opposite_order = lookup

                engine = module.ExchangeSimulator(Strategy())
                engine.run(path)
                traces.append(calls)
            self.assertEqual(*traces)
            self.assertEqual(traces[0], [(Side.SELL, True)])

    def test_instance_method_overrides_during_callbacks_are_observed(self):
        tape = ('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n'
                '0,Insert,b1,B,10,100,G\n'
                '.001,Insert,a1,A,10,102,G\n'
                '.002,Insert,b2,B,5,99,G\n'
                '.003,Insert,a2,A,5,103,G\n')
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'tape.csv'
            path.write_text(tape)
            runs = []
            for module in (python_engine(), simulator):
                calls = []

                class Strategy(BaseStrategy):
                    def on_order_book_change(self, snapshot, trades):
                        if snapshot.timestamp_us == 0:
                            original_rest, original_insert = engine._rest, engine.book.insert

                            def rest(order):
                                calls.append(('rest', order.order_id))
                                return original_rest(order)

                            def insert(order):
                                calls.append(('insert', order.order_id))
                                return original_insert(order)

                            engine._rest = rest
                            engine.book.insert = insert

                engine = module.ExchangeSimulator(Strategy())
                result = engine.run(path)
                runs.append((calls, result.model_dump()))
            self.assertEqual(*runs)
            self.assertEqual(runs[0][0], [(kind, order) for order in ('a1', 'b2', 'a2')
                                          for kind in ('rest', 'insert')])

    def test_randomized_replay_with_fifo_and_duplicate_timestamps(self):
        class Strategy(BaseStrategy):
            def __init__(self):
                super().__init__()
                self.rng = random.Random(703)
                self.trace = []
                self.ids = []

            def on_order_book_change(self, snapshot, trades):
                self.trace.append(('public', snapshot.model_dump(mode='json'),
                                   [trade.model_dump(mode='json') for trade in trades]))
                action = self.rng.randrange(4)
                if action < 2:
                    side = self.rng.choice((Side.BUY, Side.SELL))
                    self.ids.append(self.send_order(OrderRequest(
                        side=side, price=104 if side == Side.BUY else 98,
                        quantity=self.rng.randint(1, 30),
                        order_type=OrderType.IOC if action else OrderType.LIMIT)))
                elif self.ids:
                    order_id = self.rng.choice(self.ids)
                    if action == 2:
                        self.cancel_order(order_id)
                    else:
                        self.modify_order(order_id, self.rng.randint(1, 8))

            def on_private_order_update(self, event):
                self.trace.append(('private', event.model_dump(mode='json'), self.now_us()))

        rng = random.Random(112)
        rows = ['Time,Operation,OrderId,Side,Volume,Price,Lifespan']
        for index in range(6):
            side = 'B' if index < 3 else 'A'
            rows.append(f'0,Insert,seed{index},{side},5,{100 if side == "B" else 102},G')
        timestamp = 0
        for index in range(500):
            timestamp += rng.choice((0, 0, 1000, 3000, 100000))
            if rng.randrange(4):
                rows.append(f'{timestamp / 1_000_000:.6f},Insert,m{index},'
                            f'{rng.choice(("B", "A"))},{rng.randint(1, 40)},'
                            f'{rng.randint(98, 104)},{rng.choice(("G", "G", "F"))}')
            else:
                rows.append(f'{timestamp / 1_000_000:.6f},Cancel,m{rng.randrange(index + 1)},,,,')
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'tape.csv'
            path.write_text('\n'.join(rows) + '\n')
            runs = []
            for module in (python_engine(), simulator):
                strategy = Strategy()
                engine = module.ExchangeSimulator(strategy, module.SimulationConfig(
                    max_position=5, max_potential_position=80,
                    position_breach_penalty_per_second=10000))
                result = engine.run(path)
                book = [(order.order_id, order.remaining_quantity, order.price, order.owner)
                        for side in (Side.BUY, Side.SELL) for order in engine.book.iter_levels(side)]
                runs.append((strategy.trace, result.model_dump(), engine.pnl_curve(result.pnl), book))
            self.assertEqual(*runs)

    def test_eof_callbacks_queue_work_after_the_current_pending_batch(self):
        class Strategy(BaseStrategy):
            def __init__(self):
                super().__init__()
                self.trace = []

            def on_order_book_change(self, snapshot, trades):
                self.send_order(OrderRequest(side=Side.BUY, price=100, quantity=2,
                                             order_type=OrderType.LIMIT))

            def on_private_order_update(self, event):
                self.trace.append((event.model_dump(mode='json'), self.now_us()))
                self.cancel_order(event.order_id)

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'tape.csv'
            path.write_text('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n'
                            '0,Insert,a,A,4,102,G\n')
            runs = []
            for module in (python_engine(), simulator):
                strategy = Strategy()
                engine = module.ExchangeSimulator(strategy)
                result = engine.run(path)
                runs.append((strategy.trace, result.model_dump(), engine.pnl_curve(result.pnl),
                             [(type(item).__name__, item.order_id, item.ready_at_us)
                              for item in engine._pending]))
            self.assertEqual(*runs)
            self.assertEqual(runs[0][0][0][1], 5000)
            self.assertEqual(runs[0][3], [('PendingUserCancel', 'u000000001', 10000)])

    def test_callback_exception_closes_every_logger(self):
        class Strategy(BaseStrategy):
            def on_order_book_change(self, snapshot, trades):
                raise RuntimeError('callback failed')

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'tape.csv'
            path.write_text('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n'
                            '0,Insert,b,B,4,100,G\n')
            for index, module in enumerate((python_engine(), simulator)):
                with self.subTest(module=module.__name__):
                    root = Path(directory) / str(index)
                    engine = module.ExchangeSimulator(Strategy(), module.SimulationConfig(
                        run_log_path=root / 'run.jsonl', event_log_path=root / 'events.csv',
                        trade_log_path=root / 'trades.csv', book_delta_log_path=root / 'book.csv'))
                    with self.assertRaisesRegex(RuntimeError, 'callback failed'):
                        engine.run(path)
                    for logger in (engine._logger, engine._event_logger,
                                   engine._trade_logger, engine._delta_logger):
                        self.assertIsNone(logger._file)

    def test_csv_parsing_and_validation_match_python(self):
        header = 'Time,Operation,OrderId,Side,Volume,Price,Lifespan\n'
        cases = (
            '', header,
            'OrderId,Price,Volume,Side,Operation,Time\n"with,comma",100,4,B,Insert,0.0000005\n',
            header + '0.0000015,Insert,"with\nnewline",B,4,100,F\n',
            header + '0.0000025,Insert,b,B,1_000,１００,G\n',
            header + f'1e30,Insert,b,B,{2 ** 100},{2 ** 100},G\n',
            header + '0,Cancel,unknown,,,,\n',
            header + '\n',
            header + '0,Insert,b,B,0,100,G\n',
            header + '-1,Cancel,b,,,,\n',
            header + '0,Insert,b,X,4,100,G\n',
            header + '0,Insert,b,B,4,-1,G\n',
            header + '0,Insert,b,B,no,100,G\n',
            header + 'nan,Cancel,b,,,,\n',
            header + 'inf,Cancel,b,,,,\n',
            header + '0,Unknown,b,,,,\n',
            header + '0,Insert,b\n',
            'Time,Operation\n0,Cancel\n',
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'tape.csv'
            reference = python_engine()
            for tape in cases:
                with self.subTest(tape=tape):
                    path.write_text(tape)
                    results = []
                    for module in (reference, simulator):
                        try:
                            results.append([event.model_dump(mode='json')
                                            for event in module.ExchangeSimulator.iter_backtest(path)])
                        except (ValueError, OverflowError, KeyError, IndexError) as error:
                            results.append((type(error), str(error)))
                    self.assertEqual(*results)

    def test_latency_fifo_sweeps_modifications_rejections_and_end_drain(self):
        tape = ('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n'
                '0,Insert,b,B,10,100,G\n'
                '.001,Insert,a1,A,3,102,G\n'
                '.002,Insert,a2,A,4,103,G\n'
                '.003,Insert,deep,B,4,99,G\n'
                '.007,Cancel,unknown,,,,\n'
                '.008,Insert,a3,A,1,104,G\n'
                '.009,Cancel,deep,,,,\n'
                '.014,Cancel,unknown,,,,\n'
                '.015,Insert,t1,B,3,105,F\n'
                '.016,Cancel,unknown,,,,\n'
                '.021,Insert,t2,B,8,105,F\n'
                '.022,Cancel,unknown,,,,\n'
                '.027,Cancel,unknown,,,,\n'
                '.028,Cancel,unknown,,,,\n')
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / 'tape.csv'
            path.write_text(tape)
            runs = []
            for index, module in enumerate((python_engine(), simulator)):
                logs = root / str(index)
                logs.mkdir()
                strategy = ExercisingStrategy()
                config = module.SimulationConfig(
                    max_position=5, max_potential_position=1000,
                    position_breach_penalty_per_second=10000,
                    min_log_level='DEBUG',
                    run_log_path=logs / 'run.jsonl', event_log_path=logs / 'events.csv',
                    trade_log_path=logs / 'trades.csv', book_delta_log_path=logs / 'book.csv')
                engine = module.ExchangeSimulator(strategy, config)
                result = engine.run(path)
                records = [json.loads(line) for line in (logs / 'run.jsonl').read_text().splitlines()]
                for record in records:
                    if record['kind'] == 'run_started':
                        for key in ('run_log_path', 'event_log_path', 'trade_log_path', 'book_delta_log_path'):
                            record['payload']['config'][key] = None
                runs.append((strategy.trace, result.model_dump(), engine.pnl_curve(result.pnl), records,
                             [(logs / name).read_bytes() for name in ('events.csv', 'trades.csv', 'book.csv')]))
            self.assertEqual(*runs)
            statuses = {event[1]['status'] for event in runs[0][0] if event[0] == 'private'}
            self.assertTrue({'accepted', 'partially_filled', 'filled', 'modified', 'rejected', 'canceled'} <= statuses)


if __name__ == '__main__':
    unittest.main()
