"""Load optional compiled modules; stale builds fall back to the Python source."""

import ast
from collections import deque
import hashlib
import importlib
import inspect
import builtins
import math
import os
import textwrap
import types
from functools import lru_cache
from pathlib import Path


_EXP = math.exp
_BUILTINS = {name: getattr(builtins, name)
             for name in ('sum', 'next', 'len', 'zip', 'min', 'max', 'abs', 'float', 'super')}


@lru_cache(maxsize=1)
def available():
    if os.environ.get('QMINERS_PYTHON') == '1':
        return False
    try:
        from simulator._native_manifest import SOURCES
    except ModuleNotFoundError:
        return False
    root = Path(__file__).resolve().parent.parent
    return all((root / name).is_file() and hashlib.sha256((root / name).read_bytes()).hexdigest() == digest
               for name, digest in SOURCES.items())


def load_module(name):
    if not available():
        return None
    try:
        return importlib.import_module(f'simulator.{name}')
    except ImportError:
        return None


def _function_ast(function):
    return ast.parse(textwrap.dedent(inspect.getsource(function))).body[0]


def _forward_public(self, snapshot, trades):
    return self._native_regression.on_order_book_change(snapshot, trades)


def accelerate_strategy(strategy):
    """Fuse only the known strategy templates; other callbacks stay intact."""
    cls = type(strategy)
    features = cls.__dict__.get('_features')
    callback = cls.__dict__.get('on_order_book_change')
    if callback is None or 'on_order_book_change' in strategy.__dict__:
        return
    regression = features is not None
    if regression and '_features' in strategy.__dict__:
        return
    expected = {
        '__init__': '3e3f6169fc281ea9c6514a0651a35c0331887944efb36e54ed7c3d8345cbe160',
        '_features': '9599dd49f78d1a707c8879a0a0bf1be4c5e89ae7b7bd402354951a7b2d215791',
        'on_order_book_change': '6f9928257d16fbd0da6490e68ca16547d76cef90f3cfe37ef1a94c9c4cf5da55',
        'on_private_order_update': '30067bfac149bcbee2db070169e45440bd19a7f413ff4c5fea0e3c6baad0d340',
    } if regression else {
        '__init__': '2762e9f4b3d493d1488434debbcf5780ccdaaee9f49842e38cd9a52c5e713d3e',
        'on_order_book_change': 'b33416beaf257e0801e05b4493f2cc93afa2c73fd9ade03e6951b11bebda3ea7',
        'on_private_order_update': '32ba0377c1046a6f51c0f9ea1441a2e69e2fd9a022935ec152b3891c3862a27e',
    }
    try:
        for name, digest in expected.items():
            function = cls.__dict__.get(name)
            if (not isinstance(function, types.FunctionType) or hasattr(function, '__wrapped__')
                    or name in strategy.__dict__
                    or hashlib.sha256(ast.dump(_function_ast(function)).encode()).hexdigest() != digest):
                return
    except (OSError, TypeError, SyntaxError, IndentationError):
        return
    namespace = callback.__globals__
    builtins_used = _BUILTINS if regression else {name: _BUILTINS[name] for name in ('sum', 'super')}
    if any(namespace.get(name, callback.__builtins__.get(name)) is not value
           for name, value in builtins_used.items()):
        return
    if regression:
        if not {'POWERS', 'COEFFICIENTS', 'THRESHOLD'} <= namespace.keys():
            return
        import numpy as np
        if (namespace.get('exp') is not _EXP or namespace.get('deque') is not deque
                or namespace.get('np') is not np
                or np.power is not np._core.umath.power
                or np.prod is not np._core.fromnumeric.prod):
            return
        if (any(strategy._history) or strategy._flow_time is not None or strategy._flow_side != 0):
            return
        native = load_module('_strategy_native')
        if native is None:
            return
        callbacks = native.RegressionCallbacks(strategy, namespace)
        strategy._features = callbacks.features
    else:
        native = load_module('_trend_native')
        if native is None:
            return
        callbacks = native.TrendCallbacks(strategy, namespace)
    strategy._native_regression = callbacks
    forward = types.FunctionType(_forward_public.__code__, namespace, callback.__name__)
    strategy.on_order_book_change = types.MethodType(forward, strategy)
    return callbacks
