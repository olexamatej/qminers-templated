"""Optional acceleration must preserve custom callbacks and source freshness."""

import hashlib
import os
import tempfile
import unittest
from functools import wraps
from pathlib import Path
from types import FunctionType, SimpleNamespace
from unittest.mock import patch

import numpy as np

from simulator import native, simulator
from simulator.main import load_strategy_from_file
from simulator.strategy import BaseStrategy
from native_fixture import native_strategy


def strategy():
    return native_strategy()


class NativeLoadingTests(unittest.TestCase):
    def tearDown(self):
        native.available.cache_clear()

    def test_unchanged_strategy_is_eligible(self):
        callbacks = SimpleNamespace(features=lambda *_: None, on_order_book_change=lambda *_: None)
        backend = SimpleNamespace(RegressionCallbacks=lambda *_: callbacks)
        with patch.object(native, 'load_module', return_value=backend) as load:
            self.assertIs(native.accelerate_strategy(strategy()), callbacks)
            load.assert_called_once_with('_strategy_native')

    def test_trend_template_is_eligible_and_keeps_private_callback(self):
        item = load_strategy_from_file(Path(__file__).resolve().parents[1] / 'strategies' / 'archive' / 'round1' / 'trend_follower.py')
        private = item.on_private_order_update
        callbacks = SimpleNamespace(on_order_book_change=lambda *_: None)
        backend = SimpleNamespace(TrendCallbacks=lambda *_: callbacks)
        with patch.object(native, 'load_module', return_value=backend) as load:
            self.assertIs(native.accelerate_strategy(item), callbacks)
            load.assert_called_once_with('_trend_native')
        self.assertEqual(item.on_private_order_update, private)
        self.assertNotIn('_features', item.__dict__)

    def test_custom_strategies_do_not_import_native_strategy_modules(self):
        with patch.object(native, 'load_module') as load:
            self.assertIsNone(native.accelerate_strategy(BaseStrategy()))
            load.assert_not_called()

    def test_trend_modified_sum_and_class_wrappers_are_not_fused(self):
        for custom_sum in (False, True):
            item = load_strategy_from_file(Path(__file__).resolve().parents[1] / 'strategies' / 'archive' / 'round1' / 'trend_follower.py')
            callback = type(item).on_order_book_change
            if custom_sum:
                callback.__globals__['sum'] = lambda _: 0
            else:
                def wrapped(self, snapshot, trades, original=callback):
                    self.called = True
                    return original(self, snapshot, trades)
                wrapper = FunctionType(wrapped.__code__, callback.__globals__, argdefs=wrapped.__defaults__)
                type(item).on_order_book_change = wraps(callback)(wrapper)
            with self.subTest(custom_sum=custom_sum), \
                    patch.object(native, 'load_module', return_value=object()):
                self.assertIsNone(native.accelerate_strategy(item))

    def test_changed_globals_keep_the_original_callbacks(self):
        variants = {'exp': lambda _: 0, 'np': SimpleNamespace(power=np.power, prod=np.prod),
                    'min': lambda *_: 0, 'float': lambda _: 0, 'deque': list}
        for name, value in variants.items():
            with self.subTest(name=name):
                item = strategy()
                callback = item.on_order_book_change
                callback.__globals__[name] = value
                with patch.object(native, 'load_module', return_value=object()):
                    self.assertIsNone(native.accelerate_strategy(item))
                self.assertEqual(item.on_order_book_change, callback)

    def test_changed_numpy_functions_keep_the_original_callbacks(self):
        for name in ('power', 'prod'):
            with self.subTest(name=name):
                item = strategy()
                with patch.object(np, name, lambda *_: np.zeros(1)), \
                        patch.object(native, 'load_module', return_value=object()):
                    self.assertIsNone(native.accelerate_strategy(item))

    def test_class_callback_wrapper_is_not_removed(self):
        item = strategy()
        original = type(item).on_order_book_change

        def wrapped(self, snapshot, trades, callback=original):
            self.called = True
            return callback(self, snapshot, trades)

        wrapper = FunctionType(wrapped.__code__, original.__globals__, argdefs=wrapped.__defaults__)
        type(item).on_order_book_change = wraps(original)(wrapper)
        with patch.object(native, 'load_module', return_value=object()):
            self.assertIsNone(native.accelerate_strategy(item))

    def test_disabled_and_stale_builds_fall_back(self):
        with patch.dict(os.environ, QMINERS_PYTHON='1'):
            native.available.cache_clear()
            self.assertIsNone(native.load_module('_engine_native'))
        # A test manifest avoids depending on whether local extensions are built.
        manifest = SimpleNamespace(SOURCES={})
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / 'simulator' / 'example.py'
            source.parent.mkdir()
            source.write_text('original')
            manifest.SOURCES['simulator/example.py'] = hashlib.sha256(source.read_bytes()).hexdigest()
            with patch.dict(os.environ, QMINERS_PYTHON='0'), \
                    patch.dict('sys.modules', {'simulator._native_manifest': manifest}), \
                    patch.object(native, '__file__', str(root / 'simulator' / 'native.py')):
                native.available.cache_clear()
                self.assertTrue(native.available())
                source.write_text('changed')
                native.available.cache_clear()
                self.assertFalse(native.available())
                source.unlink()
                native.available.cache_clear()
                self.assertFalse(native.available())

    @unittest.skipUnless(Path('/proc/self/fd').is_dir(), 'requires Linux descriptor inspection')
    def test_tape_file_is_closed_while_strategy_runs(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'tape.csv'
            path.write_text('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n'
                            '0,Insert,b,B,4,100,G\n.001,Cancel,b,,,,\n')
            expected = str(path.resolve())
            test = self

            class Strategy(BaseStrategy):
                def on_order_book_change(self, snapshot, trades):
                    for descriptor in Path('/proc/self/fd').iterdir():
                        try:
                            target = os.readlink(descriptor)
                        except FileNotFoundError:
                            continue
                        test.assertNotEqual(target, expected)

            for engine in (simulator.PythonExchangeSimulator, simulator.ExchangeSimulator):
                with self.subTest(engine=engine):
                    engine(Strategy()).run(path)


if __name__ == '__main__':
    unittest.main()
