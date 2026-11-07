"""Build ten public market-by-order stress tapes for the Arena simulator."""
from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
from collections import Counter
from pathlib import Path

SOURCES = {
    'cme': {'symbol': 'ESZ5', 'tick': 4, 'sha256': '78583fb4f708f763b95f77cae4f84fdb9a9f823e6c46334b5332fb6828f450b4', 'date': '2025-09-22'},
    'ice': {'symbol': 'BRN FMQ0025!', 'tick': 100, 'sha256': '40d66cee40d1243346db053fd44bbf5c11570dd7cd01f5edbecd4164e53cd842', 'date': '2025-06-09'},
    'xnas': {'symbol': 'NVDA', 'tick': 100, 'sha256': 'e9edb1c50ea0ad85e20c67551e735caf855598c5650cfbae7bdc1ee34821ccd0', 'date': '2025-09-16'},
}
# Each ten-minute window is intentionally nonoverlapping within an instrument.
SCENARIOS = (
    ('es-quiet', 'cme', '02:00', 'S&P futures: quiet overnight'),
    ('es-selloff', 'cme', '07:00', 'S&P futures: early selling'),
    ('es-open', 'cme', '13:30', 'S&P futures: US equity open'),
    ('es-uptrend', 'cme', '14:00', 'S&P futures: active morning'),
    ('brent-quiet', 'ice', '04:00', 'Brent: quiet overnight'),
    ('brent-active', 'ice', '08:00', 'Brent: active European session'),
    ('brent-selloff', 'ice', '13:00', 'Brent: midday selloff'),
    ('brent-rebound', 'ice', '14:00', 'Brent: rebound'),
    ('nvda-open', 'xnas', '13:30', 'Nvidia: US equity open'),
    ('nvda-selloff', 'xnas', '15:00', 'Nvidia: active decline'),
)
HEADER = ['Time', 'Operation', 'OrderId', 'Side', 'Volume', 'Price', 'Lifespan']


def clock_us(value: str) -> int:
    """Return microseconds since UTC midnight, truncating nanoseconds."""
    return ((int(value[11:13]) * 60 + int(value[14:16])) * 60 + int(value[17:19])) * 1_000_000 + int(value[20:26])


def price_ticks(value: str, multiplier: int) -> int | None:
    whole, _, fraction = value.partition('.')
    if not whole:
        return None
    nano = int(whole) * 1_000_000_000 + int((fraction + '000000000')[:9])
    ticks, remainder = divmod(nano * multiplier, 1_000_000_000)
    return ticks if not remainder and ticks > 0 else None


def event_time(elapsed_us: int) -> str:
    return f'{elapsed_us // 1_000_000}.{elapsed_us % 1_000_000:06d}'


class Tape:
    def __init__(self, path: Path, initial: dict, start_us: int):
        self.file = path.open('x', newline='')
        self.writer = csv.writer(self.file, lineterminator='\n')
        self.writer.writerow(HEADER)
        self.start_us = start_us
        self.counts = Counter()
        self.pending_fills: Counter[str] = Counter()
        self.trade_number = 0
        self.prices: dict[int, int] = {}
        for oid, (side, price, size) in initial.items():
            self.insert(0, oid, side, price, size, 'G')
        self.counts['starting_orders'] = len(initial)

    def insert(self, elapsed: int, oid: str, side: str, price: int, size: int, kind: str) -> None:
        self.writer.writerow([event_time(elapsed), 'Insert', oid, side, size, price, kind])
        self.counts['insert_' + kind] += 1

    def cancel(self, elapsed: int, oid: str) -> None:
        self.writer.writerow([event_time(elapsed), 'Cancel', oid, '', '', '', ''])
        self.counts['cancel'] += 1

    def close(self) -> None:
        self.file.close()


def process_source(path: Path, spec: dict, windows: list, output: Path) -> list[dict]:
    book: dict[str, tuple[str, int, int]] = {}
    tape = None
    next_window = 0
    last_time = -1
    finished = []
    start = end = 0
    with path.open(newline='') as file:
        for row in csv.DictReader(file):
            if row['symbol'] != spec['symbol']:
                raise ValueError(f"Unexpected symbol {row['symbol']} in {path}")
            if row['ts_recv'][:10] != spec['date']:
                raise ValueError(f"Unexpected date {row['ts_recv']} in {path}")
            now = clock_us(row['ts_recv'])
            if now < last_time:
                raise ValueError(f'Nonmonotone receive time in {path}')
            last_time = now
            if tape is not None and now >= end:
                tape.close()
                finished.append({'id': name, 'title': title, 'source': source, 'start_utc': start_label,
                                 'duration_seconds': 600, 'counts': dict(tape.counts), 'points': tape.prices})
                tape = None
            if tape is None and next_window < len(windows) and now >= windows[next_window][0]:
                start, name, source, title = windows[next_window]
                start_label = f"{spec['date']}T{start // 3_600_000_000:02d}:{(start // 60_000_000) % 60:02d}:00Z"
                end = start + 600_000_000
                if now >= end:
                    raise ValueError(f'No records within {name}')
                tape = Tape(output / f'{name}.csv', book, start)
                next_window += 1
            active = tape is not None and now >= start
            elapsed = now - start if active else 0
            action, side, oid = row['action'], row['side'], 'm' + row['order_id']
            size = int(row['size'])
            price = price_ticks(row['price'], spec['tick']) if row['price'] else None
            if action == 'R':
                if active:
                    for old in book:
                        tape.cancel(elapsed, old)
                    tape.pending_fills.clear()
                    tape.counts['book_clears'] += 1
                book.clear()
            elif action == 'A':
                if side not in ('A', 'B') or price is None or size <= 0:
                    if active:
                        tape.counts['unsupported_add'] += 1
                    continue
                if oid in book:
                    raise ValueError(f'Duplicate order {oid} at {row["ts_recv"]}')
                book[oid] = (side, price, size)
                if active:
                    tape.insert(elapsed, oid, side, price, size, 'G')
            elif action == 'M':
                if oid not in book:
                    if active:
                        tape.counts['unknown_modify'] += 1
                    continue
                if side not in ('A', 'B') or price is None or size <= 0:
                    raise ValueError(f'Unsupported modification {row}')
                if active:
                    tape.cancel(elapsed, oid)
                    tape.insert(elapsed, oid, side, price, size, 'G')
                    tape.counts['modify_requeues'] += 1
                del book[oid]
                book[oid] = (side, price, size)
            elif action == 'F':
                if active:
                    if oid not in book or price is None or side not in ('A', 'B', 'N') or size <= 0:
                        tape.counts['unrepresented_fill'] += 1
                    else:
                        maker_side = book[oid][0]
                        if side != 'N' and side != maker_side:
                            raise ValueError(f'Fill side mismatch for {oid}')
                        tape.trade_number += 1
                        tape.insert(elapsed, 'f' + str(tape.trade_number), 'A' if maker_side == 'B' else 'B', price, size, 'F')
                        tape.pending_fills[oid] += size
                        tape.counts['source_fills'] += 1
            elif action == 'C':
                if oid not in book:
                    if active:
                        tape.counts['unknown_cancel'] += 1
                    continue
                old_side, old_price, old_size = book[oid]
                if size <= 0 or size > old_size:
                    raise ValueError(f'Invalid cancel for {oid}: {size} of {old_size}')
                remaining = old_size - size
                accounted = min(size, tape.pending_fills[oid]) if active else 0
                if active and accounted:
                    tape.pending_fills[oid] -= accounted
                if active and size > accounted:
                    tape.cancel(elapsed, oid)
                    if remaining:
                        tape.insert(elapsed, oid, old_side, old_price, remaining, 'G')
                        tape.counts['partial_cancel_requeues'] += 1
                if remaining:
                    book[oid] = (old_side, old_price, remaining)
                else:
                    del book[oid]
            elif action == 'T' and active and price is not None:
                tape.prices[elapsed // 5_000_000] = price
    if tape is not None:
        tape.close()
        finished.append({'id': name, 'title': title, 'source': source, 'start_utc': start_label,
                         'duration_seconds': 600, 'counts': dict(tape.counts), 'points': tape.prices})
    if len(finished) != len(windows):
        raise ValueError(f'{path}: built {len(finished)} of {len(windows)} windows')
    return finished


def render_svg(scenarios: list[dict], path: Path) -> None:
    w, h = 1100, 1500
    pieces = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
              '<rect width="100%" height="100%" fill="#f7f8fa"/>']
    for i, s in enumerate(scenarios):
        x, y = 20 + (i % 2) * 540, 20 + (i // 2) * 295
        points = sorted((int(t), p) for t, p in s.pop('points').items())
        pieces.append(f'<rect x="{x}" y="{y}" width="520" height="275" rx="8" fill="white" stroke="#d7dce3"/>')
        pieces.append(f'<text x="{x+16}" y="{y+28}" font-family="sans-serif" font-size="16" font-weight="bold">{html.escape(s["title"])}</text>')
        pieces.append(f'<text x="{x+16}" y="{y+48}" font-family="sans-serif" font-size="11" fill="#596579">{s["start_utc"]} · last trade per 5 sec · ticks</text>')
        if points:
            p0 = points[0][1]; lo = min(p for _, p in points); hi = max(p for _, p in points); span = max(hi - lo, 1)
            segments = [[]]
            for j, (t, p) in enumerate(points):
                if j and t != points[j - 1][0] + 1:
                    segments.append([])
                segments[-1].append((x + 16 + t / 119 * 488, y + 225 - (p - lo) / span * 155))
            for segment in segments:
                coords = ' '.join(f'{px:.1f},{py:.1f}' for px, py in segment)
                pieces.append(f'<polyline points="{coords}" fill="none" stroke="#1264a3" stroke-width="1.6"/>')
                if len(segment) == 1:
                    px, py = segment[0]
                    pieces.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="2" fill="#1264a3"/>')
            pieces.append(f'<text x="{x+16}" y="{y+250}" font-family="sans-serif" font-size="11" fill="#596579">Range {lo}–{hi} · change {points[-1][1]-p0:+d} ticks · {len(points)} observed buckets</text>')
    pieces.append('</svg>')
    path.write_text('\n'.join(pieces) + '\n')


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    for key in SOURCES:
        parser.add_argument('--' + key, required=True, type=Path, help='Original Databento MBO sample CSV')
    parser.add_argument('--output', default=Path('data/backtest_suite'), type=Path)
    args = parser.parse_args()
    for source, spec in SOURCES.items():
        with getattr(args, source).open('rb') as file:
            digest = hashlib.file_digest(file, 'sha256').hexdigest()
        if digest != spec['sha256']:
            raise ValueError(f'{source}: unexpected source SHA-256 {digest}')
    args.output.mkdir(parents=True, exist_ok=False)
    built = []
    for source, spec in SOURCES.items():
        windows = []
        for name, src, hm, title in SCENARIOS:
            if src == source:
                hour, minute = map(int, hm.split(':'))
                windows.append(((hour * 60 + minute) * 60_000_000, name, src, title))
        built.extend(process_source(getattr(args, source), spec, windows, args.output))
    assert len(built) == 10
    render_svg(built, args.output / 'charts.svg')
    for item in built:
        with (args.output / (item['id'] + '.csv')).open('rb') as file:
            item['sha256'] = hashlib.file_digest(file, 'sha256').hexdigest()
        item['symbol'] = SOURCES[item['source']]['symbol']
        item['tick_size'] = 1 / SOURCES[item['source']]['tick']
    with Path(__file__).open('rb') as file:
        generator_sha256 = hashlib.file_digest(file, 'sha256').hexdigest()
    (args.output / 'manifest.json').write_text(json.dumps({
        'generator_sha256': generator_sha256, 'sources': SOURCES, 'scenarios': built,
    }, indent=2) + '\n')
    print(f'Built {len(built)} tapes in {args.output}')


if __name__ == '__main__':
    main()
