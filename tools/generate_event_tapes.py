"""Generate separate, train-only Arena event tapes for execution stress tests."""
from __future__ import annotations

import argparse
from contextlib import ExitStack
import csv
import hashlib
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from data.generate_snapshots import OrderBook, open_text

HEADER = ['Time', 'Operation', 'OrderId', 'Side', 'Volume', 'Price', 'Lifespan']
# name, replay speed, G quantity multiplier, F (IOC) quantity multiplier
SCENARIOS = (('baseline', 1, 1, 1), ('fast', 2, 1, 1),
             ('thin', 1, 0.5, 1), ('large-ioc', 1, 1, 2))


def sha256(path):
    with path.open('rb') as file:
        return hashlib.file_digest(file, 'sha256').hexdigest()


class StressTape:
    def __init__(self, directory, scenario, stack):
        self.name, self.speed, self.limit_scale, self.ioc_scale = scenario
        self.path = directory / (self.name + '.csv')
        self.writer = csv.writer(stack.enter_context(self.path.open('x', newline='')),
                                 lineterminator='\n')
        self.writer.writerow(HEADER)
        self.book = OrderBook()
        self.ids = {}
        self.next_id = 0
        self.rows = self.reused_id_cancels = self.unmapped_source_cancels = 0
        self.last_us = 0

    def write(self, timestamp, operation, oid, side='', size='', price='', kind=''):
        self.writer.writerow([f'{timestamp // 1_000_000}.{timestamp % 1_000_000:06d}',
                              operation, oid, side, size, price, kind])
        self.rows += 1
        self.last_us = timestamp

    def insert(self, timestamp, source_id, side, price, size, kind):
        old_id = self.ids.get(source_id)
        if old_id in self.book.orders:
            # Changed fills can leave the previous source-ID incarnation alive.
            self.write(timestamp, 'Cancel', old_id)
            self.book.cancel(old_id)
            self.reused_id_cancels += 1
        self.next_id += 1
        oid = self.ids[source_id] = self.next_id
        scale = self.limit_scale if kind == 'G' else self.ioc_scale
        size = max(1, round(size * scale))
        self.book.insert(oid, side, price, size, kind)
        self.write(timestamp, 'Insert', oid, side, size, price, kind)

    def cancel(self, timestamp, source_id):
        oid = self.ids.pop(source_id, None)
        if oid is None:
            # Even a no-op cancel advances the clock and triggers a public callback.
            self.next_id += 1
            oid = self.next_id
            self.unmapped_source_cancels += 1
        self.book.cancel(oid)
        self.write(timestamp, 'Cancel', oid)


def generate(input_path, out_dir, start=60, end=660, train_end=7200):
    input_path, out_dir = Path(input_path), Path(out_dir)
    for value in (start, end, train_end):
        if not math.isfinite(value) or value < 0 or value > 1e9:
            raise ValueError('Window times must be finite, nonnegative and <= 1e9 seconds')
        if not math.isclose(value * 1_000_000, round(value * 1_000_000), rel_tol=0, abs_tol=1e-6):
            raise ValueError('Window times must be whole microseconds')
    if not start < end <= train_end:
        raise ValueError('Require 0 <= --start < --end <= --train-end')
    start_us, end_us = round(start * 1_000_000), round(end * 1_000_000)
    if out_dir.exists() or out_dir.is_symlink():
        raise FileExistsError(f'Output already exists: {out_dir}')
    out_dir.parent.mkdir(parents=True, exist_ok=True)
    source = OrderBook()
    previous = -1.0
    prefix_events = window_events = bootstrap_orders = 0
    covered_end = False
    tapes = []
    with TemporaryDirectory(prefix='.event-tapes-', dir=out_dir.parent) as temporary:
        directory = Path(temporary)
        with ExitStack() as stack, open_text(input_path, 'rt') as file:
            reader = csv.DictReader(file)
            if not set(HEADER).issubset(reader.fieldnames or []):
                raise ValueError('Input must contain ' + ','.join(HEADER))
            for line, row in enumerate(reader, 2):
                try:
                    seconds = float(row['Time'])
                    if not math.isfinite(seconds) or seconds < 0 or seconds < previous:
                        raise ValueError('Invalid or unsorted Time')
                    previous = seconds
                    timestamp = round(seconds * 1_000_000)
                    if timestamp >= end_us:
                        covered_end = True
                        break
                    oid, operation = row['OrderId'], row['Operation']
                    if not oid or operation not in ('Insert', 'Cancel'):
                        raise ValueError('Missing OrderId or unsupported Operation')
                    if operation == 'Insert':
                        side, kind = row['Side'], row['Lifespan']
                        price, size = int(row['Price']), int(row['Volume'])
                        if side not in ('B', 'A') or kind not in ('G', 'F') or price <= 0 or size <= 0:
                            raise ValueError('Invalid Insert fields')
                    if timestamp >= start_us and not tapes:
                        tapes = [StressTape(directory, scenario, stack) for scenario in SCENARIOS]
                        bootstrap_orders = len(source.orders)
                        # Dict insertion order preserves arrival/FIFO order, including ID reuse.
                        for resting_id, (resting_side, resting_price, remaining) in source.orders.items():
                            for tape in tapes:
                                tape.insert(0, resting_id, resting_side, resting_price, remaining, 'G')
                    if operation == 'Insert':
                        source.insert(oid, side, price, size, kind)
                    else:
                        source.cancel(oid)
                    if timestamp < start_us:
                        prefix_events += 1
                        continue
                    window_events += 1
                    for tape in tapes:
                        elapsed = 1 + round((timestamp - start_us) / tape.speed)
                        if operation == 'Insert':
                            tape.insert(elapsed, oid, side, price, size, kind)
                        else:
                            tape.cancel(elapsed, oid)
                except (ValueError, TypeError, RuntimeError, OverflowError) as exc:
                    raise ValueError(f'CSV line {line}: {exc}') from exc
            if not covered_end:
                raise ValueError('Input ends before --end; choose an earlier exclusive end')
            if not window_events:
                raise ValueError('No events in the selected window')
        report = {
            'source': str(input_path.resolve()), 'source_file_sha256': sha256(input_path),
            'generator_sha256': sha256(Path(__file__)),
            'orderbook_helper_sha256': sha256(Path(__file__).resolve().parents[1] / 'data/generate_snapshots.py'),
            'source_start_us': start_us, 'source_end_exclusive_us': end_us,
            'train_end_exclusive_us': round(train_end * 1_000_000),
            'prefix_events': prefix_events, 'source_window_events': window_events,
            'bootstrap_orders': bootstrap_orders, 'strategy_start_us': 1,
            'warning': 'Derived execution stress cases, not independent markets. No strategy validation. '
                       'Scaling G orders also scales marketable LIMITs. IOC means F, not every aggressive order. '
                       'Bootstrap rows are setup; start the strategy at 1 us. Never concatenate tapes.',
            'scenarios': [{
                'name': tape.name, 'file': tape.path.name, 'sha256': sha256(tape.path),
                'speed': tape.speed, 'limit_size_scale': tape.limit_scale, 'ioc_size_scale': tape.ioc_scale,
                'rows': tape.rows, 'last_event_us': tape.last_us,
                'end_exclusive_us': 1 + round((end_us - start_us) / tape.speed),
                'reused_id_cancels': tape.reused_id_cancels,
                'unmapped_source_cancels': tape.unmapped_source_cancels,
                'matching_stats': tape.book.stats, 'final_resting_orders': len(tape.book.orders),
            } for tape in tapes],
        }
        (directory / 'manifest.json').write_text(json.dumps(report, indent=2) + '\n')
        directory.rename(out_dir)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True, help='Arena CSV or CSV.GZ, including its prefix')
    parser.add_argument('--out-dir', type=Path, default=Path('data/event_stress'), help='New output directory')
    parser.add_argument('--start', type=float, default=60, help='Inclusive source start in seconds')
    parser.add_argument('--end', type=float, default=660, help='Exclusive source end in seconds')
    parser.add_argument('--train-end', type=float, default=7200, help='Exclusive training cutoff; keep 7200 for Round 1')
    args = parser.parse_args(argv)
    try:
        report = generate(args.input, args.out_dir, args.start, args.end, args.train_end)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
