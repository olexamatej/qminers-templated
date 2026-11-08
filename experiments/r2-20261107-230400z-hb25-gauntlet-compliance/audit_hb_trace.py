"""Bounded synthetic audit; no market data access or economic measurement.
Run with project Python: audit.py --output <new evidence directory>.
"""
import argparse
import ast
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
SOURCE = ROOT / 'research/ifj_fast_gauntlet_20261107/baseline_hb25.py'
PIN = '80123c78a02edd419ea54ac8f56a12fae1ae91990617984d51311229084ec9da'
from simulator.main import load_strategy_from_file
from simulator.models import BookOrderView, OrderBookSnapshot, Side, Trade
from simulator.strategy import StrategyContext


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def static_audit():
    tree = ast.parse(SOURCE.read_text())
    prohibited = set('os sys io pathlib socket subprocess threading importlib inspect gc'.split())
    calls = set('open eval exec getattr setattr delattr type globals locals vars dir compile __import__'.split())
    violations, imports = [], []
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            modules = [n.name for n in node.names] if isinstance(node, ast.Import) else [node.module]
            imports.extend(modules)
            for module in modules:
                if module.split('.')[0] in prohibited or module not in ('math', 'simulator.models', 'simulator.strategy'):
                    violations.append([node.lineno, 'import', module])
            if isinstance(node, ast.ImportFrom) and node.module == 'simulator.strategy':
                assert [n.name for n in node.names] == ['BaseStrategy']
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in calls:
            violations.append([node.lineno, 'call', node.func.id])
        if isinstance(node, ast.Attribute) and ((node.attr.startswith('__') and node.attr != '__init__') or node.attr == 'format'):
            violations.append([node.lineno, 'attribute', node.attr])
    classes = [n.name for n in tree.body if isinstance(n, ast.ClassDef)]
    strategy = load_strategy_from_file(SOURCE)
    assert classes == ['InsertFairMM'] and strategy._ctx is None
    assert len(SOURCE.read_bytes()) <= 1048576 and not violations
    return dict(bytes=SOURCE.stat().st_size, classes=classes, imports=imports,
                known_rule_violations=violations, no_argument_construction=True,
                server_acceptance='not tested; complete server allowlist unavailable')


def write_tape(path, seed, count=600, suffix=False):
    rng = random.Random(seed)
    rows = ['Time,Operation,OrderId,Side,Volume,Price,Lifespan',
            '0,Insert,1,B,400,100,G', '.001,Insert,2,A,400,102,G']
    outstanding = ['1', '2']
    now = 1000
    for i in range(count):
        now += rng.choice([0, 1, 999, 1000, 4000, 5000, 5001, 20000])
        oid = str(i + 3)
        if i % 11 == 0 and outstanding:
            old = outstanding.pop(rng.randrange(len(outstanding)))
            rows.append(f'{now/1e6:.6f},Cancel,{old},,,,')
        else:
            side = rng.choice(['B', 'A'])
            price = rng.randint(96, 106)
            qty = rng.choice([1, 7, 30, 100, 240, 600])
            lifespan = 'F' if i % 5 == 0 else 'G'
            rows.append(f'{now/1e6:.6f},Insert,{oid},{side},{qty},{price},{lifespan}')
            if lifespan == 'G':
                outstanding.append(oid)
    cutoff = now
    if suffix:
        rows += [f'{(now+10000)/1e6:.6f},Insert,900001,B,1000,110,F',
                 f'{(now+20000)/1e6:.6f},Insert,900002,A,1000,90,F']
    path.write_text('\n'.join(rows) + '\n')
    return cutoff


def replay(tape, output, instrument=True):
    from simulator.simulator import ExchangeSimulator, SimulationConfig
    native = not os.environ.get('QMINERS_PYTHON')
    assert ExchangeSimulator.__module__ == ('simulator._engine_native' if native else 'simulator.simulator')
    s = load_strategy_from_file(SOURCE)
    config = SimulationConfig(order_accept_delay_ms=5, public_depth=20, max_position=100,
                              max_potential_position=1000, position_breach_penalty_per_second=10000)
    engine = ExchangeSimulator(s, config)
    trace, ledger = [], dict(inventory=0, cash=0, volume=0)
    signs, filled_ids, statuses = {}, set(), Counter()
    max_inventory = 0
    if instrument:
        send, cancel = s.send_order, s.cancel_order
        public, private, features = s.on_order_book_change, s.on_private_order_update, s._features
        hb = s._hb
        def send_observer(req):
            oid = send(req)
            signs[oid] = 1 if req.side is Side.BUY else -1
            trace.append(['send', s.now_us(), oid, req.model_dump(mode='json')])
            return oid
        def cancel_observer(oid):
            trace.append(['cancel', s.now_us(), oid])
            return cancel(oid)
        def feature_observer(*args):
            values = features(*args)
            trace.append(['features', args[0], list(values)])
            return values
        def hb_observer(*args):
            value = hb(*args)
            trace.append(['hb_forecast', args[0], value, list(s.hb_fp), list(s.hb_mp), s.hb_cf, s.hb_cv])
            return value
        s._hb = hb_observer
        def public_observer(snapshot, trades):
            trace.append(['public', snapshot.timestamp_us, snapshot.model_dump(mode='json'),
                          [t.model_dump(mode='json') for t in trades]])
            public(snapshot, trades)
        def private_observer(event):
            nonlocal max_inventory
            statuses[event.status.value] += 1
            trace.append(['private', event.timestamp_us, event.model_dump(mode='json')])
            if event.filled_quantity:
                sign = signs[event.order_id]
                ledger['inventory'] += sign * event.filled_quantity
                ledger['cash'] -= sign * event.filled_quantity * event.fill_price
                ledger['volume'] += event.filled_quantity
                filled_ids.add(event.order_id)
            private(event)
            assert s.inv == ledger['inventory'], (event, s.inv, ledger)
            max_inventory = max(max_inventory, abs(s.inv))
        s.send_order, s.cancel_order = send_observer, cancel_observer
        s.on_order_book_change, s.on_private_order_update, s._features = public_observer, private_observer, feature_observer
    started = time.monotonic()
    result = engine.run(tape).model_dump(mode='json')
    elapsed = time.monotonic() - started
    if instrument:
        assert ledger['inventory'] == result['inventory']
        assert ledger['cash'] == result['cash']
        assert ledger['volume'] == result['traded_volume']
        assert len(filled_ids) == result['fills']
    record = dict(backend=ExchangeSimulator.__module__, result=result, trace=trace,
                  ledger=ledger, statuses=dict(statuses), max_abs_inventory=max_inventory,
                  runtime_seconds=elapsed, source_sha256=digest(SOURCE), tape_sha256=digest(tape),
                  config=config.model_dump(mode='json'), final_strategy_orders=s.orders)
    output.write_text(json.dumps(record, indent=2) + '\n')


def direct_probes():
    def strategy():
        s = load_strategy_from_file(SOURCE)
        actions = []
        def send(req):
            oid = 'u' + str(len(actions))
            actions.append(['send', oid, req.model_dump(mode='json')])
            return oid
        s._attach_context(StrategyContext(send, lambda oid: actions.append(['cancel', oid]), lambda *a: None, lambda: 0))
        return s, actions
    def snap(ts, bid_id, ask=True):
        return OrderBookSnapshot(ts, [BookOrderView(str(bid_id), Side.BUY, 100, 20, 'market')],
                                 [BookOrderView('2', Side.SELL, 102, 20, 'market')] if ask else [])
    s, actions = strategy()
    s.on_order_book_change(snap(0, 1), [])
    for i in range(1, 25001):
        s.on_order_book_change(snap(i * 1000000, i + 2, False), [])
    missing_side = dict(callbacks=25001, elapsed_market_us=25000000000,
                        retained_inserts=len(s.in_t), expired_inserts=sum(t <= 25000000000-s.INS_W2 for t in s.in_t),
                        oldest_us=s.in_t[0], newest_us=s.in_t[-1], window_us=s.INS_W2, p2=s.p2)
    assert missing_side['retained_inserts'] == 25000 and missing_side['expired_inserts'] == 24999
    s, _ = strategy()
    s.on_order_book_change(snap(0, 1), [])
    t = Trade(timestamp_us=1000, price=102, quantity=20, taker_order_id='3', maker_order_id='2',
              taker_owner='market', maker_owner='market', book_side='ask')
    s.on_order_book_change(snap(1000, 1, False), [t])
    s.on_order_book_change(snap(2000, 1), [])
    dropped_flow = dict(public_aggressive_buy_lots=20, cumulative_flow=s.cf,
                        last_flow_history=s.fl_c, expected_all_trade_flow=20)
    assert s.cf == 0
    s, actions = strategy()
    s.on_order_book_change(snap(0, 1), [])
    before = s._expo(1)
    s.on_order_book_change(snap(1000, 1, False), [])
    canceled = sum(o[2] for o in s.orders.values() if o[0] == 1 and o[3] == 2)
    exposure = dict(before=before, reported_after_cancel=s._expo(1), awaiting_cancel_ack=canceled,
                    actions=actions)
    assert before == 100 and s._expo(1) == 0 and canceled == 100
    return dict(one_sided_history=missing_side, one_sided_flow=dropped_flow, cancel_pending_exposure=exposure)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--replay', type=Path)
    parser.add_argument('--plain', action='store_true')
    args = parser.parse_args()
    assert digest(SOURCE) == PIN
    if args.replay:
        replay(args.replay, args.output, not args.plain)
        return
    args.output.mkdir(parents=True, exist_ok=False)
    out = args.output
    summary = dict(member='Dominik Huml', model='gpt-6-astra', effort='high', source_sha256=PIN,
                   static=static_audit(), direct_probes=direct_probes(), parity=[])
    for seed in (7, 41, 703, 20261107):
        tape = out / f'seed-{seed}.csv'
        cutoff = write_tape(tape, seed)
        records = []
        for backend in ('native', 'reference'):
            output = out / f'seed-{seed}-{backend}.json'
            env = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1')
            env.pop('QMINERS_PYTHON', None)
            if backend == 'reference':
                env['QMINERS_PYTHON'] = '1'
            subprocess.run([sys.executable, str(Path(__file__).resolve()), '--replay', str(tape), '--output', str(output)],
                           check=True, cwd=ROOT, env=env)
            records.append(json.loads(output.read_text()))
        a, b = records
        for key in ('result', 'trace', 'ledger', 'statuses', 'final_strategy_orders'):
            assert a[key] == b[key], (seed, key)
        altered = out / f'seed-{seed}-suffix.csv'
        write_tape(altered, seed, suffix=True)
        suffix_output = out / f'seed-{seed}-suffix-native.json'
        env.pop('QMINERS_PYTHON', None)
        subprocess.run([sys.executable, str(Path(__file__).resolve()), '--replay', str(altered), '--output', str(suffix_output)],
                       check=True, cwd=ROOT, env=env)
        suffix = json.loads(suffix_output.read_text())
        prefix_a = [row for row in a['trace'] if row[1] <= cutoff]
        prefix_b = [row for row in suffix['trace'] if row[1] <= cutoff]
        assert prefix_a == prefix_b, ('prefix', seed)
        plain_output = out / f'seed-{seed}-plain-native.json'
        subprocess.run([sys.executable, str(Path(__file__).resolve()), '--replay', str(tape), '--output', str(plain_output), '--plain'],
                       check=True, cwd=ROOT, env=env)
        plain = json.loads(plain_output.read_text())
        assert plain['result'] == a['result'] and plain['final_strategy_orders'] == a['final_strategy_orders']
        summary['parity'].append(dict(seed=seed, events=602, trace_entries=len(a['trace']),
            prefix_entries=len(prefix_a), statuses=a['statuses'], result=a['result'],
            max_abs_inventory=a['max_abs_inventory'], native_seconds=a['runtime_seconds'],
            reference_seconds=b['runtime_seconds'], suffix_invariant=True, observer_preserves_outcome=True))
    summary['sources'] = {str(p.relative_to(ROOT)): digest(p) for p in
        [SOURCE, Path(__file__).resolve(), ROOT/'simulator/simulator.py', ROOT/'simulator/models.py', ROOT/'simulator/strategy.py', ROOT/'build_native.py']}
    summary['commands'] = dict(argv=sys.argv, interpreter=sys.executable, python=sys.version)
    (out/'summary.json').write_text(json.dumps(summary, indent=2)+'\n')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
