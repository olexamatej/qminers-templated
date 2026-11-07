"""Certified interval for the simulator's maximum PnL, not a heuristic maximum.

Lower end: actual strategy replay. Upper end: a lifetime/volume accounting bound
with the 100/1000 inventory limits and time penalty. An LP tightens the bound;
exact integer arithmetic checks its certificate independently of LP convergence.
"""

import argparse
from collections import Counter, defaultdict
import csv
import gzip
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import time

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig

CONFIG = dict(order_accept_delay_ms=5, public_depth=20, max_position=100,
              max_potential_position=1000, position_breach_penalty_per_second=10000)
SCALE = 1000
MICRO = 1000000


def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def opportunities(path, bucket_seconds=10):
    """Expand each possible counterparty lifetime outward onto a time grid."""
    if bucket_seconds <= 0:
        raise ValueError('bucket_seconds must be positive')
    step = bucket_seconds * MICRO
    groups, waiting, totals = Counter(), defaultdict(list), defaultdict(lambda: [0, 0])
    last_us = -1
    max_price = events = inserts = bid_notional = 0
    last_insert = None
    tail_canceled = False
    opener = gzip.open if Path(path).suffix == '.gz' else open

    def close(order, end):
        side, price, qty, start = order
        groups[side, price, start, end] += qty

    with opener(path, 'rt', newline='', encoding='utf-8-sig') as stream:
        reader = csv.reader(stream)
        header = next(reader, [])
        expected = ['Time', 'Operation', 'OrderId', 'Side', 'Volume', 'Price', 'Lifespan']
        if len(header) != len(expected) or set(header) != set(expected):
            raise ValueError('Invalid market CSV header')
        columns = [header.index(name) for name in expected]
        for raw in reader:
            if len(raw) != len(expected):
                raise ValueError(f'CSV line {reader.line_num}: wrong field count')
            stamp, operation, oid, side, volume, price, lifespan = [raw[i] for i in columns]
            seconds = float(stamp)
            if not math.isfinite(seconds) or seconds < 0:
                raise ValueError(f'CSV line {reader.line_num}: invalid time')
            now = int(round(seconds * MICRO))
            if now < last_us or not oid:
                raise ValueError(f'CSV line {reader.line_num}: unordered time or missing ID')
            end = (now + step - 1) // step
            if operation == 'Insert':
                price, qty = int(price), int(volume)
                if price <= 0 or qty <= 0 or side not in ('A', 'B') or lifespan not in ('G', 'F'):
                    raise ValueError(f'CSV line {reader.line_num}: invalid insert')
                order = side, price, qty, now // step
                if lifespan == 'G':
                    waiting[oid].append(order)
                else:
                    close(order, end)
                total = totals[now // step]
                total[0] += price * qty
                total[1] += qty
                max_price = max(max_price, price)
                if side == 'B':
                    bid_notional += price * qty
                last_insert, tail_canceled = (oid, side, lifespan), False
                inserts += 1
            elif operation == 'Cancel':
                for order in waiting.pop(oid, []):
                    close(order, end)
                if last_insert and oid == last_insert[0]:
                    tail_canceled = True
            else:
                raise ValueError(f'CSV line {reader.line_num}: unsupported operation')
            events += 1
            last_us = now
    if last_us < 0 or last_insert is None:
        raise ValueError('Tape has no inserts')
    # shortcut: this terminal-price proof covers an uncancelled final G buy;
    # extend the proof before certifying other tape tails, rather than assuming a midpoint mark.
    if last_insert[1:] != ('B', 'G') or tail_canceled:
        raise ValueError('No terminal price cap proved: require an uncancelled final G buy')
    if 2 * bid_notional + 1000 * max_price >= 2 ** 52 or last_us + 5001 >= 2 ** 52:
        raise ValueError('Tape exceeds the certified exact-cash/time range')
    # Every positive-earning path keeps cash in the exact-integer float range.
    # Bound penalty summation error by gamma_n, with at most one positive time advance per microsecond.
    end_us = last_us + 5000
    gamma_n = Fraction(end_us + 1, 2 ** 53 - end_us - 1)
    gamma_2 = Fraction(2, 2 ** 53 - 2)
    error = Fraction(10000 * end_us, MICRO) * (gamma_n + gamma_2 + gamma_n * gamma_2)
    roundoff = -(-error.numerator // error.denominator) + 1
    end = (last_us + step - 1) // step
    for orders in waiting.values():
        for order in orders:
            close(order, end)
    del waiting
    knots = list(range(0, last_us, step)) + [last_us]
    initial = []
    previous = max_price
    for i in range(len(knots)):
        numerator, denominator = totals.get(i, (0, 0))
        if denominator:
            previous = numerator / denominator
        initial.append(previous)
    with opener(path, 'rb') as stream:
        csv_hash = hashlib.file_digest(stream, 'sha256').hexdigest()
    return dict(groups=groups, knots=knots, initial=initial, max_price=max_price,
                events=events, inserts=inserts, csv_sha256=csv_hash,
                roundoff_allowance=roundoff, bid_notional=bid_notional)


def cover(start, end, size):
    """Disjoint segment-tree nodes covering an inclusive knot interval."""
    left, right = start + size, end + size + 1
    while left < right:
        if left & 1:
            yield left
            left += 1
        if right & 1:
            right -= 1
            yield right
        left //= 2
        right //= 2


def tighten(tape, time_limit=60):
    """Choose a reference curve; solver success is not an optimality claim."""
    n = len(tape['knots'])
    size = 1 << (n - 1).bit_length()
    # r leaves; two trees for max(r) and max(-r); execution, carry, terminal bounds.
    edge_start = n + 2 * (size - 1)
    carry_start = edge_start + len(tape['groups'])
    terminal = carry_start + n - 1
    costs = np.zeros(terminal + 1)
    costs[carry_start:] = 1
    rows, cols, values, rhs = [], [], [], []

    def node(index, negative):
        if index >= size:
            return min(index - size, n - 1), -1 if negative else 1
        return n + int(negative) * (size - 1) + index - 1, 1

    def constraint(terms, bound):
        row = len(rhs)
        for col, value in terms:
            rows.append(row)
            cols.append(col)
            values.append(value)
        rhs.append(bound)

    for negative in (False, True):
        for index in range(1, size):
            parent, _ = node(index, negative)
            for child in (2 * index, 2 * index + 1):
                col, sign = node(child, negative)
                constraint([(col, sign), (parent, -1)], 0)
    for j, ((side, price, start, end), qty) in enumerate(tape['groups'].items()):
        edge = edge_start + j
        costs[edge] = qty
        negative = side == 'B'
        for index in cover(start, end, size):
            col, sign = node(index, negative)
            constraint([(col, sign), (edge, -1)], -price if negative else price)
    for i, (start, end) in enumerate(zip(tape['knots'], tape['knots'][1:])):
        for capacity, penalty in ((100, 0), (1000, 10000 * (end - start) / MICRO)):
            for sign in (-1, 1):
                constraint([(i + 1, sign * capacity), (i, -sign * capacity),
                            (carry_start + i, -1)], penalty)
    constraint([(n - 1, -1000), (terminal, -1)], -1000 * tape['max_price'])
    constraint([(n - 1, 1000), (terminal, -1)], 1000)
    bounds = [(1, tape['max_price'])] * n
    bounds += [(1, tape['max_price'])] * (size - 1)
    bounds += [(-tape['max_price'], -1)] * (size - 1)
    bounds += [(0, None)] * (terminal + 1 - edge_start)
    matrix = coo_matrix((values, (rows, cols)), shape=(len(rhs), terminal + 1)).tocsr()
    result = linprog(costs, A_ub=matrix, b_ub=np.asarray(rhs), bounds=bounds,
                     method='highs', options={'time_limit': time_limit})
    reference = None if result.x is None else result.x[:n]
    return reference, dict(status=int(result.status), message=result.message,
                          variables=terminal + 1, constraints=len(rhs),
                          relaxed_lp_objective=None if result.fun is None else float(result.fun))


def certify(tape, reference):
    """Return an integer upper bound, using exact arithmetic after quantization."""
    if len(reference) != len(tape['knots']) or not all(math.isfinite(float(p)) for p in reference):
        raise ValueError('Reference must have one finite price per knot')
    prices = [int(round(float(p) * SCALE)) for p in reference]
    size = 1 << (len(prices) - 1).bit_length()
    trees = []
    for sign in (1, -1):
        tree = [0] * (2 * size)
        tree[size:] = [sign * p for p in prices] + [sign * prices[-1]] * (size - len(prices))
        for i in range(size - 1, 0, -1):
            tree[i] = max(tree[2 * i], tree[2 * i + 1])
        trees.append(tree)
    execution = 0
    for (side, price, start, end), qty in tape['groups'].items():
        tree = trees[side == 'B']
        extreme = max(tree[i] for i in cover(start, end, size))
        advantage = extreme + (price * SCALE if side == 'B' else -price * SCALE)
        execution += qty * max(0, advantage) * MICRO
    carry = 0
    for i, (start, end) in enumerate(zip(tape['knots'], tape['knots'][1:])):
        delta = abs(prices[i + 1] - prices[i])
        carry += max(100 * delta * MICRO, 1000 * delta * MICRO - 10000 * (end - start) * SCALE)
    terminal = 1000 * max(0, tape['max_price'] * SCALE - prices[-1], prices[-1] - SCALE) * MICRO
    units = SCALE * MICRO
    roundoff = tape.get('roundoff_allowance', 0)
    total = execution + carry + terminal + roundoff * units
    return dict(upper_bound=(total + units - 1) // units,
                components=dict(execution=execution / units, carry_net_penalty=carry / units,
                                terminal=terminal / units, roundoff_allowance=roundoff),
                exact_numerator=str(total), denominator=units,
                reference_milliticks=prices, knots_us=tape['knots'],
                terminal_proof='Uncancelled final G buy: it either remains as market bid depth or trades at <= max market limit; later user takers trade only against market prices. All terminal short marks are >= 1.')


def replay_baseline(path, strategy):
    started = time.monotonic()
    config = SimulationConfig(**CONFIG)
    policy = load_strategy_from_file(strategy)
    engine = ExchangeSimulator(policy, config)
    result = engine.run(Path(path)).model_dump(mode='json')
    return dict(result=result, config=config.model_dump(mode='json'),
                strategy_sha256=digest(strategy), engine_module=ExchangeSimulator.__module__,
                elapsed_seconds=time.monotonic() - started)


def interval(baseline, certificate):
    pnl = baseline['result']['pnl']
    if not math.isfinite(pnl):
        raise ValueError('Baseline PnL must be finite')
    lower = max(0, pnl)
    upper = certificate['upper_bound']
    if not math.isfinite(lower) or lower > upper:
        raise ValueError('Certificate contradicted by feasible baseline; do not publish a maximum')
    return dict(lower_bound=lower, upper_bound=upper, absolute_gap=upper - lower,
                exact_maximum=lower if lower == upper else None,
                status='exact' if lower == upper else 'bounded_not_solved')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path, help='CSV or CSV.gz')
    parser.add_argument('--strategy', type=Path, default=Path(__file__).resolve().parent / 'strategies/inventory_market_maker.py')
    parser.add_argument('--bucket-seconds', type=int, default=10)
    parser.add_argument('--solver-seconds', type=int, default=60)
    parser.add_argument('--output', type=Path, required=True, help='New JSON evidence file; never overwritten')
    args = parser.parse_args()
    if args.bucket_seconds <= 0 or args.solver_seconds <= 0:
        parser.error('bucket-seconds and solver-seconds must be positive')
    if ExchangeSimulator.__module__ != 'simulator._engine_native':
        parser.error('Build/activate the native simulator first: uv run --extra native python build_native.py')
    if args.output.exists():
        parser.error('--output exists; use a new evidence path')
    started = time.monotonic()
    input_hash, strategy_hash = digest(args.data), digest(args.strategy)
    tape = opportunities(args.data, args.bucket_seconds)
    print(f'Loaded {tape["events"]:,} events; {len(tape["groups"]):,} lifetime groups.', flush=True)
    optimized, solver = tighten(tape, args.solver_seconds)
    certificate = certify(tape, tape['initial'])
    if optimized is not None:
        candidate = certify(tape, optimized)
        if candidate['upper_bound'] < certificate['upper_bound']:
            certificate = candidate
    print(f'Certified upper bound: {certificate["upper_bound"]:,}; replaying baseline.', flush=True)
    # The real simulator expects plain CSV; decompress only into a temporary file.
    import tempfile
    import shutil
    with tempfile.TemporaryDirectory(prefix='maximum-pnl-') as directory:
        data = args.data
        if data.suffix == '.gz':
            data = Path(directory) / 'tape.csv'
            with gzip.open(args.data, 'rb') as source, data.open('wb') as target:
                shutil.copyfileobj(source, target)
        if digest(data) != tape['csv_sha256']:
            raise RuntimeError('Input identity changed before replay')
        baseline = replay_baseline(data, args.strategy)
        if digest(data) != tape['csv_sha256']:
            raise RuntimeError('Input changed during baseline replay')
    if digest(args.data) != input_hash or digest(args.strategy) != strategy_hash:
        raise RuntimeError('Input or baseline strategy changed during calculation')
    result = interval(baseline, certificate)
    import simulator.simulator as engine_source
    engine_root = Path(engine_source.__file__).resolve().parent
    result.update(dict(baseline=baseline, certificate=certificate, optimizer=solver,
        csv_sha256=tape['csv_sha256'], input_sha256=input_hash, script_sha256=digest(__file__),
        engine_source_sha256={name: digest(engine_root / name) for name in ('simulator.py', 'models.py', 'strategy.py', 'main.py')},
        events=tape['events'], groups=len(tape['groups']), bucket_seconds=args.bucket_seconds,
        elapsed_seconds=time.monotonic() - started,
        limitations=['Lower bound obeys every simulator execution rule.',
                     'Upper bound expands order lifetimes and relaxes queue competition, market-market consumption and 5 ms latency; it is not claimed attainable.',
                     'Inventory cap, band penalty and terminal sweep/fallback bounds are included in the certificate.',
                     'A nonzero gap leaves the exact maximum unresolved; no holdout or private-performance claim.']))
    with args.output.open('x') as stream:
        json.dump(result, stream, indent=2)
        stream.write('\n')
    summary = {key: result[key] for key in ('status', 'lower_bound', 'upper_bound', 'absolute_gap', 'exact_maximum', 'elapsed_seconds')}
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
