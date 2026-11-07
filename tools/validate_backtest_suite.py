"""Compare simulator best quotes with the source MBO books every ten seconds."""
from __future__ import annotations

import argparse
import csv
import hashlib
import heapq
import json
from pathlib import Path

from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy
from tools.build_backtest_suite import SCENARIOS, SOURCES, clock_us, price_ticks


class ReferenceBook:
    def __init__(self) -> None:
        self.orders = {}
        self.levels = {'B': {}, 'A': {}}
        self.heaps = {'B': [], 'A': []}

    def adjust(self, side, price, delta):
        levels = self.levels[side]
        old = levels.get(price, 0)
        new = old + delta
        if new < 0:
            raise ValueError('Negative source level')
        if not old and new:
            heapq.heappush(self.heaps[side], -price if side == 'B' else price)
        if new:
            levels[price] = new
        else:
            levels.pop(price, None)

    def put(self, oid, side, price, size):
        if oid in self.orders:
            self.remove(oid)
        self.orders[oid] = (side, price, size)
        self.adjust(side, price, size)

    def remove(self, oid):
        side, price, size = self.orders.pop(oid)
        self.adjust(side, price, -size)

    def best(self, side):
        heap, levels = self.heaps[side], self.levels[side]
        while heap and (-heap[0] if side == 'B' else heap[0]) not in levels:
            heapq.heappop(heap)
        if not heap:
            return None
        price = -heap[0] if side == 'B' else heap[0]
        return (price, levels[price])

    def quote(self):
        return (self.best('B'), self.best('A'))


def source_quotes(path, source):
    spec = SOURCES[source]
    windows = []
    for name, src, hm, _ in SCENARIOS:
        if src == source:
            hour, minute = map(int, hm.split(':'))
            windows.append(((hour * 60 + minute) * 60_000_000, name))
    book = ReferenceBook()
    index = 0
    next_mark = None
    result = {}
    with path.open(newline='') as file:
        for row in csv.DictReader(file):
            now = clock_us(row['ts_recv'])
            if next_mark is not None:
                while next_mark <= now and next_mark < start + 600_000_000:
                    result[name][(next_mark - start) // 1_000_000] = book.quote()
                    next_mark += 10_000_000
                if now >= start + 600_000_000:
                    next_mark = None
            if next_mark is None and index < len(windows) and now >= windows[index][0]:
                start, name = windows[index]
                index += 1
                result[name] = {}
                next_mark = start + 10_000_000
            action, side, oid = row['action'], row['side'], 'm' + row['order_id']
            size = int(row['size'])
            price = price_ticks(row['price'], spec['tick']) if row['price'] else None
            if action == 'R':
                book = ReferenceBook()
            elif action == 'A' and side in ('A', 'B') and price is not None and size > 0:
                book.put(oid, side, price, size)
            elif action == 'M' and oid in book.orders and side in ('A', 'B') and price is not None and size > 0:
                book.put(oid, side, price, size)
            elif action == 'C' and oid in book.orders:
                old_side, old_price, old_size = book.orders[oid]
                if size <= 0 or size > old_size:
                    raise ValueError(f'Invalid source cancellation for {oid}')
                if size == old_size:
                    book.remove(oid)
                else:
                    book.orders[oid] = (old_side, old_price, old_size - size)
                    book.adjust(old_side, old_price, -size)
    return result


class Capture(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.at = {}
        self.next = 10_000_000
        self.previous = None

    def on_order_book_change(self, snapshot, trades):
        while self.next <= snapshot.timestamp_us and self.next < 600_000_000:
            self.at[self.next // 1_000_000] = self.previous
            self.next += 10_000_000

        def best(orders):
            if not orders:
                return None
            price = orders[0].price
            return price, sum(order.quantity for order in orders if order.price == price)

        self.previous = best(snapshot.bids), best(snapshot.asks)


def main():
    if ExchangeSimulator.__module__ != 'simulator._engine_native':
        raise RuntimeError('Native simulator is not active; build it before validating the suite')
    parser = argparse.ArgumentParser(description=__doc__)
    for source in SOURCES:
        parser.add_argument('--' + source, required=True, type=Path)
    parser.add_argument('--suite', type=Path, default=Path('data/backtest_suite'))
    parser.add_argument('--report', type=Path, help='Write JSON results to this new file')
    args = parser.parse_args()
    manifest = json.loads((args.suite / 'manifest.json').read_text())
    if {s['id'] for s in manifest['scenarios']} != {s[0] for s in SCENARIOS} or len(manifest['scenarios']) != 10:
        raise ValueError('Suite does not contain the expected ten scenarios')
    for source, spec in SOURCES.items():
        with getattr(args, source).open('rb') as file:
            if hashlib.file_digest(file, 'sha256').hexdigest() != spec['sha256']:
                raise ValueError(f'{source} source hash mismatch')
    refs = {}
    for source in SOURCES:
        refs.update(source_quotes(getattr(args, source), source))
        print(f'Reconstructed {source} source quotes', flush=True)
    config = SimulationConfig(public_depth=20, max_position=100, max_potential_position=1000,
                              position_breach_penalty_per_second=10_000, order_accept_delay_ms=5)
    results = []
    for scenario in manifest['scenarios']:
        name = scenario['id']
        tape = args.suite / (name + '.csv')
        with tape.open('rb') as file:
            if hashlib.file_digest(file, 'sha256').hexdigest() != scenario['sha256']:
                raise ValueError(f'{name} tape hash mismatch')
        capture = Capture()
        result = ExchangeSimulator(capture, config).run(tape)
        if result.pnl != 0 or result.fills != 0:
            raise AssertionError(f'{name}: no-trade replay produced fills or PnL')
        common = sorted(set(capture.at) & set(refs[name]))
        if len(common) != 59:
            raise ValueError(f'{name}: expected 59 common quote checkpoints, got {len(common)}')
        same = sum(capture.at[x] == refs[name][x] for x in common)
        def prices(quote):
            return tuple(side[0] if side else None for side in quote) if quote else None
        price_match = sum(prices(capture.at[x]) == prices(refs[name][x]) for x in common)
        row = {'id': name, 'checkpoints': len(common), 'price_matches': price_match,
               'price_and_size_matches': same, 'no_trade_pnl': result.pnl, 'no_trade_fills': result.fills}
        results.append(row)
        print(json.dumps(row), flush=True)
    if args.report:
        with args.report.open('x') as file:
            json.dump({'sampling_seconds': 10, 'scenarios': results}, file, indent=2)
            file.write('\n')


if __name__ == '__main__':
    main()
