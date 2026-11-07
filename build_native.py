"""Build the optional local accelerator from the reference Python source."""

import ast
import contextlib
import copy
import hashlib
import json
from pathlib import Path
import platform
import re
import os
import shlex
import shutil
import subprocess
import sys
import sysconfig
import tempfile

import Cython
import numpy as np
from Cython.Build import cythonize
import setuptools
from setuptools import Extension, setup

ROOT = Path(__file__).resolve().parent
GENERATED = ROOT / 'build' / 'native' / 'simulator'
SOURCES = ['build_native.py', 'simulator/models.py', 'simulator/simulator.py', 'simulator/native.py',
           'simulator/_models_native.pxd', 'simulator/_engine_native.pxd',
           'simulator/_strategy_native.pyx', 'simulator/_trend_native.pyx',
           'simulator/_engine_native_helpers.pxi']
MODULES = ('_models_native', '_engine_native', '_strategy_native', '_trend_native')
CACHE_KEEP = 8


def cache_root():
    """Binary cache shared by checkouts, worktrees and captured run trees; 'off' disables it."""
    configured = os.environ.get('QMINERS_NATIVE_CACHE')
    if configured is not None:
        return None if configured.strip().lower() in ('', '0', 'off') else Path(configured)
    return Path(os.environ.get('XDG_CACHE_HOME') or Path.home() / '.cache') / 'qminers-native'


def toolchain():
    """Inputs other than the hashed sources that can change the compiled extensions."""
    def version(command):
        try:
            return subprocess.run([shlex.split(command)[0], '--version'], capture_output=True,
                                  text=True, timeout=60).stdout
        except (IndexError, OSError, subprocess.SubprocessError):
            return None
    compilers = {name: os.environ.get(name) or sysconfig.get_config_var(name) or '' for name in ('CC', 'CXX')}
    return {'python': sys.version, 'cache_tag': sys.implementation.cache_tag, 'machine': platform.machine(),
            'platform': sysconfig.get_platform(), 'ext_suffix': sysconfig.get_config_var('EXT_SUFFIX'),
            'cython': Cython.__version__, 'numpy': np.__version__, 'setuptools': setuptools.__version__,
            'config': {name: sysconfig.get_config_var(name) for name in
                       ('CC', 'CXX', 'CFLAGS', 'CCSHARED', 'LDSHARED', 'LDCXXSHARED', 'OPT')},
            'environment': {name: os.environ.get(name) for name in
                            ('CC', 'CXX', 'CFLAGS', 'CXXFLAGS', 'CPPFLAGS', 'LDFLAGS', 'LDSHARED',
                             'ARCHFLAGS', 'CYTHON_FORCE_REGEN')},
            'compiler_versions': {name: version(command) for name, command in compilers.items()}}


@contextlib.contextmanager
def locked(path):
    """Serialize identical builds so parallel runs wait for one compile instead of repeating it."""
    try:
        import fcntl
        handle = open(path, 'a')
    except (ImportError, OSError):
        yield
        return
    with handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(handle, fcntl.LOCK_UN)


def cached_binaries(entry):
    """Return verified cached binaries, or None for a missing, partial or corrupted entry."""
    try:
        binaries = json.loads((entry / 'meta.json').read_text())['binaries']
        if sorted(binaries) != sorted(MODULES):
            return None
        for filename, expected in binaries.values():
            if Path(filename).name != filename or hashlib.sha256((entry / filename).read_bytes()).hexdigest() != expected:
                return None
        os.utime(entry / 'meta.json')
    except (OSError, ValueError, KeyError, TypeError):
        return None
    return {module: entry / filename for module, (filename, _) in binaries.items()}


def store_binaries(root, key, inputs, built):
    staging = Path(tempfile.mkdtemp(dir=root, prefix='.staging-'))
    try:
        binaries = {}
        for module, path in built.items():
            shutil.copyfile(path, staging / path.name)
            binaries[module] = [path.name, hashlib.sha256((staging / path.name).read_bytes()).hexdigest()]
        (staging / 'meta.json').write_text(json.dumps({'inputs': inputs, 'binaries': binaries}, indent=1))
        shutil.rmtree(root / key, ignore_errors=True)
        os.rename(staging, root / key)
    finally:
        shutil.rmtree(staging, ignore_errors=True)
    # Prune only cache entries, never unrelated directories under a user-chosen cache path.
    entries = sorted((path for path in root.iterdir()
                      if path.is_dir() and re.fullmatch(r'[0-9a-f]{64}', path.name)),
                     key=lambda path: (path / 'meta.json').stat().st_mtime if (path / 'meta.json').exists() else 0,
                     reverse=True)
    for stale in entries[CACHE_KEEP:]:
        if stale.name != key:
            shutil.rmtree(stale, ignore_errors=True)


def specialize_core(source, declarations):
    """Keep Python overrides while avoiding their lookup on unchanged native objects."""
    methods = {}
    current = None
    for line in declarations.splitlines():
        if line.startswith('cdef class '):
            current = line.split()[2].rstrip(':')
            methods[current] = {}
        elif line and not line[0].isspace():
            current = None
        elif current and line.startswith('    cpdef '):
            name = re.search(r'(\w+)\(', line).group(1)
            methods[current][name] = line
    classes = set(methods)
    # The public window API is a Python def because Cython cpdef has no keyword-only arguments.
    methods['ExchangeSimulator']['run'] = '    cpdef run(self, backtest_csv)'
    class RewriteCalls(ast.NodeTransformer):
        def __init__(self, owner):
            self.owner = owner

        def visit_Call(self, node):
            self.generic_visit(node)
            if isinstance(node.func, ast.Attribute):
                owner = ast.unparse(node.func.value)
                target = ({'self': self.owner, 'self.book': 'OrderBook', 'book': 'OrderBook',
                           'self._logger': 'RunLogger', 'logger': 'RunLogger',
                           'level': '_PriceLevel'}).get(owner)
                if target in classes and node.func.attr in methods[target]:
                    node.func.attr = '_core_' + node.func.attr.lstrip('_')
            return node

    tree = ast.parse(source)
    additions = {}
    for node in tree.body:
        if not isinstance(node, ast.ClassDef) or node.name not in classes:
            continue
        additions[node.name] = []
        for function in list(node.body):
            if not isinstance(function, ast.FunctionDef):
                continue
            if function.name == '__init__':
                function.body.insert(0, ast.parse(
                    'self._native_instance_dict = cython.cast(object, self).__dict__').body[0])
            if function.name not in methods[node.name]:
                continue
            clone = copy.deepcopy(function)
            clone.name = '_core_' + function.name.lstrip('_')
            if function.name == 'run':
                clone.args.kwonlyargs, clone.args.kw_defaults = [], []
                class DefaultBounds(ast.NodeTransformer):
                    def visit_Name(self, value):
                        if isinstance(value.ctx, ast.Load) and value.id in ('start_us', 'end_us'):
                            return ast.copy_location(ast.Constant(value=None), value)
                        return value
                clone.body = [DefaultBounds().visit(statement) for statement in clone.body]
            clone.body = [RewriteCalls(node.name).visit(statement) for statement in clone.body]
            if node.name == 'ExchangeSimulator' and function.name == '_process_market_event':
                for call in ast.walk(clone):
                    if isinstance(call, ast.Call) and isinstance(call.func, ast.Name) and call.func.id == 'LiveOrder':
                        call.func = ast.Name(id='_market_order_from_event', ctx=ast.Load())
                        call.args, call.keywords = [ast.Name(id='event', ctx=ast.Load())], []
            if node.name == 'ExchangeSimulator' and function.name == '_execute_taker':
                for loop in ast.walk(clone):
                    if not isinstance(loop, ast.While):
                        continue
                    first = next(index for index, statement in enumerate(loop.body)
                                 if isinstance(statement, ast.Assign)
                                 and ast.unparse(statement.targets[0]) == 'trade')
                    last = next(index for index, statement in enumerate(loop.body)
                                if isinstance(statement, ast.If)
                                and ast.unparse(statement.test) == 'maker.remaining_quantity == 0')
                    branch = ast.parse('if _can_drop_trade(self, taker, maker):\n'
                                       '    self._last_trade_price = float(maker.price)').body[0]
                    branch.orelse = loop.body[first:last]
                    loop.body[first:last] = [branch]
            arguments = ', '.join(argument.arg for argument in function.args.args[1:])
            guard = ast.parse(
                f'if type(self) is not {node.name} or self._native_instance_dict:\n'
                f'    return self.{function.name}({arguments})').body[0]
            offset = int(bool(clone.body and isinstance(clone.body[0], ast.Expr)
                              and isinstance(clone.body[0].value, ast.Constant)
                              and isinstance(clone.body[0].value.value, str)))
            clone.body.insert(offset, guard)
            node.body.append(clone)
            declaration = methods[node.name][function.name]
            if clone.name + '(' not in declarations:
                additions[node.name].append(declaration.replace('cpdef ', 'cdef ', 1).replace(
                    function.name + '(', clone.name + '(', 1))
            if function.name == 'run':
                function.body.insert(offset, ast.parse(
                    f'if start_us is None and end_us is None and type(self) is {node.name} and not self._native_instance_dict:\n'
                    f'    return self.{clone.name}({arguments})').body[0])
    output = []
    current = None
    for line in declarations.splitlines():
        if line and not line[0].isspace():
            if current:
                output.extend(additions[current])
                current = None
            if line.startswith('cdef class '):
                current = line.split()[2].rstrip(':')
        output.append(line)
    if current:
        output.extend(additions[current])
    return ast.unparse(ast.fix_missing_locations(tree)), '\n'.join(output) + '\n'


def prepare_sources():
    GENERATED.mkdir(parents=True, exist_ok=True)
    models_path = ROOT / 'simulator' / 'models.py'
    models = ast.parse(models_path.read_text())
    names = {'LiveOrder', 'MarketEvent', 'OrderBookSnapshot'}
    classes = [node for node in models.body if isinstance(node, ast.ClassDef) and node.name in names]
    for node in classes:
        for decorator in node.decorator_list:
            if isinstance(decorator, ast.Call):
                decorator.keywords = [keyword for keyword in decorator.keywords if keyword.arg != 'slots']
    prelude = ('from __future__ import annotations\n'
               'from dataclasses import dataclass\n'
               'from typing import Any, Literal\n'
               'from simulator.models import (Side, OrderType, MarketOperation, OrderRequest, '
               'OrderStatus, PrivateOrderEvent, SimulationResult, Trade, BookOrderView)\n')
    (GENERATED / '_models_native.py').write_text(prelude + '\n\n'.join(ast.unparse(node) for node in classes))

    engine = (ROOT / 'simulator' / 'simulator.py').read_text().split('# Optional local native backend.')[0]
    engine = engine.replace("    __slots__ = ('queue', 'views')\n", '')
    engine = engine.replace('from simulator.models import (', 'from simulator._models_native import (')
    tree = ast.parse(engine)
    lines = engine.splitlines(keepends=True)
    for node in reversed(tree.body):
        if isinstance(node, ast.ClassDef) and node.name in ('LogLevel', 'SimulationConfig'):
            del lines[node.lineno - 1:node.end_lineno]
    engine = ''.join(lines)
    engine = engine.replace('import csv\n', 'import csv\nfrom simulator.simulator import LogLevel, SimulationConfig\n')
    engine = engine.replace('import csv\n', 'import csv\nimport cython\nfrom simulator.native import accelerate_strategy\n')
    engine = engine.replace('        self.strategy = strategy\n',
                            '        self.strategy = strategy\n'
                            '        self._native_callbacks = accelerate_strategy(strategy)\n'
                            '        self._native_public_callback = strategy.on_order_book_change if self._native_callbacks is not None else None\n'
                            '        self._native_on_top = self._native_callbacks.on_top if self._native_callbacks is not None and type(self) is ExchangeSimulator else None\n'
                            '        self._native_original_on_top = self._native_on_top\n'
                            '        self._native_market_only = self._native_callbacks.market_only if self._native_callbacks is not None else True\n'
                            '        self._native_bid_version = self._native_ask_version = None\n'
                            '        self._native_bid = self._native_ask = None\n'
                            '        self._native_depth = self.config.public_depth\n')
    engine = engine.replace('        self._inventory = 0\n',
                            '        self._inventory = 0\n'
                            '        self._native_inventory_level = 0\n'
                            '        self._native_inventory_since = None\n')
    engine = engine.replace('            self.current_ts_us = timestamp_us\n',
                            '            self.current_ts_us = timestamp_us\n'
                            '            self._native_inventory_since = timestamp_us\n')
    engine = engine.replace('            self._abs_inventory_time_us[abs(self._inventory)] += timestamp_us - self.current_ts_us\n',
                            '            level = abs(self._inventory)\n'
                            '            if level != self._native_inventory_level:\n'
                            '                if self.current_ts_us > self._native_inventory_since:\n'
                            '                    self._abs_inventory_time_us[self._native_inventory_level] += self.current_ts_us - self._native_inventory_since\n'
                            '                self._native_inventory_level = level\n'
                            '                self._native_inventory_since = self.current_ts_us\n')
    engine = engine.replace('        total_us = sum(self._abs_inventory_time_us.values())\n',
                            '        if self._native_inventory_since is not None and self.current_ts_us > self._native_inventory_since:\n'
                            '            self._abs_inventory_time_us[self._native_inventory_level] += self.current_ts_us - self._native_inventory_since\n'
                            '            self._native_inventory_since = self.current_ts_us\n'
                            '        total_us = sum(self._abs_inventory_time_us.values())\n')
    locals_by_method = {
        'insert': 'order=LiveOrder, level=_PriceLevel',
        'remove': 'order=LiveOrder, level=_PriceLevel',
        'reduce_quantity': 'order=LiveOrder, level=_PriceLevel',
        'best_opposite_order': 'order=LiveOrder',
        'iter_levels': 'order=LiveOrder',
        'visible_views': 'level=_PriceLevel',
        '_execute_taker': 'maker=LiveOrder',
        '_activate_order': 'order=LiveOrder',
        '_activate_cancel': 'order=LiveOrder, removed=LiveOrder',
        '_activate_modify': 'order=LiveOrder',
        '_mark_out_value': 'order=LiveOrder',
        'run': 'logger=RunLogger, show_progress=cython.bint, index=cython.Py_ssize_t',
    }
    for name, declarations in locals_by_method.items():
        engine = engine.replace(f'    def {name}(', f'    @cython.locals({declarations})\n    def {name}(')
    fast_snapshot = '''        if (self._native_on_top is not None and not self._native_instance_dict
                and not self.book._native_instance_dict and not self._logger.debug_enabled
                and self.strategy.on_order_book_change is self._native_public_callback):
            trades = self._trades
            self._trades = []
            if not self._native_market_only and (self.strategy._order_in_flight or not trades):
                if self._native_on_top is not self._native_original_on_top:
                    self._native_on_top(self.current_ts_us, None, None, trades)
                return
            if self._native_depth != self.config.public_depth:
                self._native_depth = self.config.public_depth
                self._native_bid_version = self._native_ask_version = None
            if self._native_bid_version != self.book.bid_version:
                self._native_bid = (_cached_top_market_order(self.book, _BUY, self._native_depth, self._native_bid)
                                    if self._native_market_only else _best_opposite_order(self.book, _SELL, True))
                self._native_bid_version = self.book.bid_version
            if self._native_ask_version != self.book.ask_version:
                self._native_ask = (_cached_top_market_order(self.book, _SELL, self._native_depth, self._native_ask)
                                    if self._native_market_only else _best_opposite_order(self.book, _BUY, True))
                self._native_ask_version = self.book.ask_version
            self._native_on_top(self.current_ts_us, self._native_bid, self._native_ask, trades)
            return
'''
    engine = engine.replace('        snapshot = OrderBookSnapshot(\n', fast_snapshot + '        snapshot = OrderBookSnapshot(\n')
    engine = engine.replace('logger.debug_enabled', '(logger._file is not None and logger._debug_enabled)')
    engine = engine.replace('self._(logger._file is not None and logger._debug_enabled)',
                            '(self._logger._file is not None and self._logger._debug_enabled)')
    engine = engine.replace('        progress = ProgressBar(',
                            '        show_progress = self.config.show_progress\n        progress = ProgressBar(')
    engine = engine.replace('\n                    progress.update(index)',
                            '\n                    if show_progress:\n                        progress.update(index)')
    engine = engine.replace('\n                progress.update(index)',
                            '\n                if show_progress:\n                    progress.update(index)')
    engine = engine.replace('        while taker.remaining_quantity > 0:\n',
                            '        if taker.order_type == _LIMIT and type(self.book) is OrderBook and not self.book._native_instance_dict:\n'
                            '            prices = self.book._ask_prices if taker.side == _BUY else self.book._bid_prices\n'
                            '            if not prices or (taker.price < prices[0] if taker.side == _BUY else taker.price > prices[-1]):\n'
                            '                return\n'
                            '        while taker.remaining_quantity > 0:\n')
    engine = engine.replace('            maker = self.book.best_opposite_order(\n'
                            '                taker.side,\n'
                            "                allow_user_orders=taker.owner == 'market',\n"
                            '            )',
                            "            maker = _best_opposite_order(self.book, taker.side, taker.owner == 'market')")
    engine = engine.replace('            for index, event in enumerate(self.iter_backtest(backtest_csv, end_us=end_us), start=1):',
                            '            events = (_native_iter_backtest(backtest_csv, self._native_instance_dict)\n'
                            '                      if end_us is None and type(self) is ExchangeSimulator and not self._native_instance_dict and self.iter_backtest is ExchangeSimulator.iter_backtest\n'
                            '                      else self.iter_backtest(backtest_csv, end_us=end_us))\n'
                            '            for index, event in enumerate(events, start=1):')
    engine += '\n' + (ROOT / 'simulator' / '_engine_native_helpers.pxi').read_text()
    engine = engine.replace('MarketOperation.INSERT', '_INSERT').replace('MarketOperation.CANCEL', '_CANCEL')
    engine = engine.replace('PNL_SAMPLE_INTERVAL_US =',
                            '_INSERT = MarketOperation.INSERT\n_CANCEL = MarketOperation.CANCEL\nPNL_SAMPLE_INTERVAL_US =')
    engine, declarations = specialize_core(engine, (ROOT / 'simulator' / '_engine_native.pxd').read_text())
    (GENERATED / '_engine_native.py').write_text(engine)
    (GENERATED / '_engine_native.pxd').write_text(declarations)
    (GENERATED / '_models_native.pxd').write_bytes((ROOT / 'simulator' / '_models_native.pxd').read_bytes())


def compile_extensions():
    extensions = [Extension(f'simulator.{name}', [str(GENERATED / f'{name}.py')],
                            extra_compile_args=['-O3', '-ffp-contract=off'])
                  for name in ('_models_native', '_engine_native')]
    extensions.append(Extension('simulator._strategy_native', ['simulator/_strategy_native.pyx'],
                                include_dirs=[np.get_include()], language='c++',
                                extra_compile_args=['-O3', '-ffp-contract=off']))
    extensions.append(Extension('simulator._trend_native', ['simulator/_trend_native.pyx'],
                                extra_compile_args=['-O3', '-ffp-contract=off']))
    distribution = setup(ext_modules=cythonize(extensions, include_path=[str(GENERATED.parent), str(ROOT)],
                               build_dir=str(ROOT / 'build' / 'cython'),
                               compiler_directives={'language_level': 3, 'annotation_typing': False,
                                                    'infer_types': True}),
          script_args=['build_ext'])
    command = distribution.get_command_obj('build_ext')
    return {extension.name.rpartition('.')[2]: Path(command.get_ext_fullpath(extension.name))
            for extension in extensions}


if __name__ == '__main__':
    manifest = ROOT / 'simulator' / '_native_manifest.py'
    manifest.unlink(missing_ok=True)
    fingerprints = {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in SOURCES}
    prepare_sources()
    # Binaries are reused only for identical source hashes and toolchain; any change recompiles.
    inputs = {'sources': fingerprints, 'toolchain': toolchain()}
    key = hashlib.sha256(json.dumps(inputs, sort_keys=True).encode()).hexdigest()
    cache = cache_root()
    try:
        if cache is not None:
            cache.mkdir(parents=True, exist_ok=True)
    except OSError:
        cache = None
    with locked(cache / f'.{key}.lock') if cache is not None else contextlib.nullcontext():
        binaries = cached_binaries(cache / key) if cache is not None else None
        if binaries is None:
            binaries = compile_extensions()
            if cache is not None:
                try:
                    store_binaries(cache, key, inputs, binaries)
                except OSError as error:
                    print(f'warning: native binary cache not updated: {error}', file=sys.stderr)
        else:
            print(f'Native extensions restored from cache {cache / key}')
        if any(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest
               for name, digest in fingerprints.items()):
            raise RuntimeError('Native sources changed during the build; run it again.')
        for built in binaries.values():
            with tempfile.NamedTemporaryFile(dir=ROOT / 'simulator', delete=False) as temporary:
                destination = Path(temporary.name)
            try:
                shutil.copyfile(built, destination)
                os.replace(destination, ROOT / 'simulator' / built.name)
            finally:
                destination.unlink(missing_ok=True)
    with tempfile.NamedTemporaryFile(mode='w', dir=manifest.parent, delete=False) as temporary:
        temporary.write(f'SOURCES = {fingerprints!r}\n')
        destination = Path(temporary.name)
    os.replace(destination, manifest)
