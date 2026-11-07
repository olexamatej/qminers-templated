"""Explicit TRAIN-only, FIFO-checked causal campaign inputs; never a strategy run."""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import importlib.util
import json
import math
import platform
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from simulator.models import MarketEvent, MarketOperation, OrderType, Side
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy

# Import definitions only. The old whole-tape audit's main() is never invoked.
spec = importlib.util.spec_from_file_location('round1_fifo_reference', ROOT / 'research/data_recheck_20261107/recheck.py')
reference_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reference_module)
Reference = reference_module.Reference

DATASET = '362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940'
TRAIN_START = 8661
TRAIN_END = 7_200_000_000
GRID_US = 100_000
HEADER = b'Time,Operation,OrderId,Side,Volume,Price,Lifespan'
GRID_FIELDS = ['timestamp_us', 'source_timestamp_us', 'mid', 'bid', 'ask', 'bid_qty', 'ask_qty',
    *[f'{side}_depth_{i}' for side in ('bid', 'ask') for i in range(1, 6)],
    'ofi_cumulative', 'signed_volume_cumulative', 'bid_missing', 'ask_missing', 'ofi_valid_transitions']
EVENT_FIELDS = ['sequence', 'timestamp_us', 'operation', 'order_id', 'side', 'volume', 'price', 'lifespan',
    'removed_side', 'removed_price', 'removed_quantity', 'created_timestamp_us', 'cancel_age_us',
    'matched_quantity', 'match_count', 'signed_volume', 'ioc_discarded', 'insert_resting_quantity',
    'mid_before', 'mid', 'bid', 'ask', 'bid_qty', 'ask_qty', 'bid_total_qty', 'ask_total_qty',
    'bid_public_qty', 'ask_public_qty', 'ofi_cumulative', 'signed_volume_cumulative']


def interval(start_us: int, end_us: int) -> None:
    if type(start_us) is not int or type(end_us) is not int or not (0 <= start_us < end_us <= TRAIN_END):
        raise ValueError('Explicit integer interval required; campaign end must be <=7200000000 us')


def bounded_events(path: Path, *, start_us: int, end_us: int, receipt: dict):
    """Yield prefix and measured events. At cutoff read ONLY the next Time token.

    gzip buffering can decompress later bytes internally; no economic fields of
    the first excluded row are requested, parsed, hashed, retained or exposed.
    Prefix bytes hash includes the header and every complete allowed CSV row.
    """
    interval(start_us, end_us)
    digest = hashlib.sha256()
    open_file = gzip.open if path.suffix == '.gz' else open
    previous = -1
    with open_file(path, 'rb') as source:
        header = source.readline()
        if header.rstrip(b'\r\n') != HEADER:
            raise ValueError('Unexpected dataset schema')
        digest.update(header)
        receipt.update(prefix_rows=0, train_rows=0, stop_reason='eof')
        while True:
            token = bytearray()
            while (char := source.read(1)) not in (b',', b''):
                if len(token) >= 40:
                    raise ValueError('Invalid Time token')
                token.extend(char)
            if not token and not char:
                break
            timestamp = int(round(float(token) * 1_000_000))
            if timestamp < previous:
                raise ValueError('Timestamps must be nondecreasing; never sort the tape')
            if timestamp >= end_us:
                receipt.update(stop_reason='end_time_token_before_economic_payload', first_excluded_timestamp_us=timestamp)
                break
            line = bytes(token) + b',' + source.readline()
            digest.update(line)
            row = next(csv.reader([line.decode('ascii')]))
            if len(row) != 7:
                raise ValueError('Invalid row width')
            _, operation, oid, side, quantity, price, lifespan = row
            if operation == 'Insert':
                if side not in ('B', 'A') or lifespan not in ('F', 'G'):
                    raise ValueError('Invalid insert enum')
                event = MarketEvent(timestamp, MarketOperation.INSERT, oid, Side(side), int(quantity), int(price),
                                    OrderType.IOC if lifespan == 'F' else OrderType.LIMIT)
            elif operation == 'Cancel':
                if any((side, quantity, price, lifespan)):
                    raise ValueError('Unexpected cancel payload')
                event = MarketEvent(timestamp, MarketOperation.CANCEL, oid)
            else:
                raise ValueError('Invalid operation')
            receipt['prefix_rows' if timestamp < start_us else 'train_rows'] += 1
            receipt['last_included_timestamp_us'] = timestamp
            previous = timestamp
            yield event
    receipt['allowed_csv_prefix_sha256'] = digest.hexdigest()
    receipt['excluded_economic_rows_parsed'] = 0


def ofi(previous, current):
    if previous is None or not all(math.isfinite(x) for x in (*previous, *current)):
        return 0, 0
    b0, a0, B0, A0 = previous
    b, a, B, A = current
    return int((b >= b0)*B - (b <= b0)*B0 - (a <= a0)*A + (a >= a0)*A0), 1


def state(ref, timestamp, cumulative_ofi, signed_volume, valid_transitions):
    bid, ask, bid_qty, ask_qty = ref.quote()
    result = dict(source_timestamp_us=timestamp, mid=(bid+ask)/2, bid=bid, ask=ask,
                  bid_qty=bid_qty, ask_qty=ask_qty, ofi_cumulative=cumulative_ofi,
                  signed_volume_cumulative=signed_volume, bid_missing=int(not math.isfinite(bid)),
                  ask_missing=int(not math.isfinite(ask)), ofi_valid_transitions=valid_transitions)
    # Sum lots over the first k occupied PUBLIC price levels, best first, not k orders or ticks.
    for side, name in [('B', 'bid'), ('A', 'ask')]:
        prices = list(reversed(ref.prices[side])) if side == 'B' else ref.prices[side]
        prices = [p for p in prices if abs(p-prices[0]) < 20] if prices else []
        total = 0
        for k in range(1, 6):
            if k <= len(prices):
                total += ref.levels[side][prices[k-1]][1]
            result[f'{name}_depth_{k}'] = total
    return result


def csv_safe(row):
    return {k: ('' if isinstance(v, float) and not math.isfinite(v) else v) for k, v in row.items()}


def checkpoint(ref, engine, sequence, timestamp):
    full = []
    for side in (Side.BUY, Side.SELL):
        expected = ref.views(side.value, depth=10**18)
        actual = [(o.order_id, o.price, o.remaining_quantity) for o in engine.book.iter_levels(side)]
        if expected != actual:
            raise AssertionError(f'Full FIFO book mismatch at event {sequence}')
        visible = [(o.order_id, o.price, o.quantity) for o in engine.book.visible_views(side, 20)]
        if visible != ref.views(side.value, 20):
            raise AssertionError(f'Public book mismatch at event {sequence}')
        full.append(expected)
    if len(ref.orders) != len(engine.book._orders):
        raise AssertionError('Resting order count differs')
    return dict(sequence=sequence, timestamp_us=timestamp, orders=len(ref.orders),
                bid_quantity=ref.volume['B'], ask_quantity=ref.volume['A'],
                full_fifo_sha256=hashlib.sha256(json.dumps(full, separators=(',', ':')).encode()).hexdigest())


def extract(path: Path, out: Path, *, start_us: int, end_us: int, expected_rows=None):
    interval(start_us, end_us)
    out.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    ref = Reference()
    engine = ExchangeSimulator(BaseStrategy(), SimulationConfig(order_accept_delay_ms=5, public_depth=20,
        max_position=100, max_potential_position=1000, position_breach_penalty_per_second=10000))
    receipt = {}
    n = matches = grid_rows = missing_grid = valid_transitions = cumulative_ofi = signed_volume = 0
    next_grid = ((start_us + GRID_US - 1)//GRID_US)*GRID_US
    previous = None
    last_state = state(ref, -1, 0, 0, 0)
    checkpoints = []
    grid_hash = hashlib.sha256()
    with (out/'grid_100ms.csv').open('w', newline='') as grid_file, gzip.open(out/'events.csv.gz', 'wt', newline='') as event_file:
        grid = csv.DictWriter(grid_file, fieldnames=GRID_FIELDS)
        events = csv.DictWriter(event_file, fieldnames=EVENT_FIELDS)
        grid.writeheader()
        events.writeheader()

        def emit_grid():
            nonlocal next_grid, grid_rows, missing_grid
            row = dict(timestamp_us=next_grid, **last_state)
            if row['source_timestamp_us'] > next_grid:
                raise AssertionError('Future source time')
            grid.writerow(csv_safe(row))
            grid_hash.update(json.dumps(csv_safe(row), sort_keys=True).encode())
            missing_grid += row['bid_missing'] or row['ask_missing']
            grid_rows += 1
            next_grid += GRID_US

        for e in bounded_events(path, start_us=start_us, end_us=end_us, receipt=receipt):
            # Strict < defers a grid at t until ALL equal-time rows have run in source order.
            while next_grid < e.timestamp_us:
                emit_grid()
            before = ref.quote()
            removed = list(ref.orders[e.order_id]) if e.operation == MarketOperation.CANCEL and e.order_id in ref.orders else None
            discarded_before = ref.discarded
            expected = ref.apply(e)
            # The legacy helper retains trade history; this streaming extractor does not.
            ref.trades.clear()
            engine.current_ts_us = e.timestamp_us
            engine._trades.clear()
            engine._process_market_event(e)
            actual = [(tr.timestamp_us, tr.price, tr.quantity, tr.taker_order_id, tr.maker_order_id,
                       1 if tr.book_side == 'ask' else -1) for tr in engine._trades]
            if actual != expected:
                raise AssertionError(f'Match mismatch at event {n+1}')
            residual = ref.inserted - 2*ref.executed - ref.cancelled - ref.discarded - sum(ref.volume.values())
            if residual:
                raise AssertionError(f'Volume conservation at event {n+1}: {residual}')
            quote = ref.quote()
            change, valid = ofi(previous, quote)
            cumulative_ofi += change
            valid_transitions += valid
            previous = quote
            flow = sum(tr[2]*tr[5] for tr in expected)
            signed_volume += flow
            last_state = state(ref, e.timestamp_us, cumulative_ofi, signed_volume, valid_transitions)
            n += 1
            matches += len(expected)
            if n <= 1000 or n % 1000 == 0:
                checkpoints.append(checkpoint(ref, engine, n, e.timestamp_us))
            if e.timestamp_us >= start_us:
                resting = ref.orders.get(e.order_id)
                row = dict(sequence=n, timestamp_us=e.timestamp_us, operation=e.operation.value, order_id=e.order_id,
                    side=e.side.value if e.side else '', volume=e.volume or '', price=e.price or '',
                    lifespan=('F' if e.order_type == OrderType.IOC else 'G') if e.side else '',
                    removed_side=removed[0] if removed else '', removed_price=removed[1] if removed else '',
                    removed_quantity=removed[2] if removed else 0, created_timestamp_us=removed[3] if removed else '',
                    cancel_age_us=e.timestamp_us-removed[3] if removed else '', matched_quantity=sum(tr[2] for tr in expected),
                    match_count=len(expected), signed_volume=flow, ioc_discarded=ref.discarded-discarded_before,
                    insert_resting_quantity=resting[2] if e.side and resting else 0,
                    mid_before=(before[0]+before[1])/2, **{k:last_state[k] for k in
                    ['mid','bid','ask','bid_qty','ask_qty','ofi_cumulative','signed_volume_cumulative']},
                    bid_total_qty=ref.volume['B'], ask_total_qty=ref.volume['A'],
                    bid_public_qty=ref.visible_volume('B'), ask_public_qty=ref.visible_volume('A'))
                events.writerow(csv_safe(row))
            if n % 250000 == 0:
                print(f'checked TRAIN/prefix events: {n}', flush=True)
        while next_grid < end_us:
            emit_grid()
    if n:
        checkpoints.append(checkpoint(ref, engine, n, receipt['last_included_timestamp_us']))
    if expected_rows is not None and receipt['train_rows'] != expected_rows:
        raise AssertionError(f'Expected {expected_rows} TRAIN rows, got {receipt["train_rows"]}')
    with (out/'checkpoints.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['sequence','timestamp_us','orders','bid_quantity','ask_quantity','full_fifo_sha256'])
        writer.writeheader()
        writer.writerows(checkpoints)
    with (out/'terminal_orders.csv').open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['order_id','side','price','remaining_quantity','created_timestamp_us','censored_at_us'])
        writer.writerows((oid, *order, end_us) for oid, order in ref.orders.items())
    summary = dict(schema_version=1, dataset=DATASET, interval_us=[start_us,end_us], grid_us=GRID_US,
        grid_alignment='epoch multiples; [start,end); last source row <=t including all equal-time rows',
        receipt=receipt, events_checked=n, match_records_checked=matches, conservation_events=n,
        conservation_residual=0, full_and_public_book_checkpoints=len(checkpoints), grid_rows=grid_rows,
        missing_grid_rows=missing_grid, grid_semantic_sha256=grid_hash.hexdigest(),
        volume_ledger=dict(inserted=ref.inserted, matched=ref.executed, cancelled=ref.cancelled,
                           ioc_discarded=ref.discarded, terminal_resting=sum(ref.volume.values())),
        schema=dict(grid=GRID_FIELDS,events=EVENT_FIELDS,missing='Empty numeric cell; explicit grid side flags. Never backfill.',
          depth='Cumulative lots over first k occupied PUBLIC price levels (within 20 ticks); saturates when fewer levels.',
          ofi='Sum of per-event Cont BBO changes only for consecutive two-sided states; omitted transitions counted via ofi_valid_transitions.',
          signed_volume='Market-market match quantity: aggressive buy positive, sell negative; cumulative from tape prefix.',
          events_description='One row per TRAIN market event, source sequence order. Cancel metadata from live order before removal.',
          terminal_orders='Live TRAIN-end orders, right censored at end_us; source identity string retained.'),
        engine_settings=dict(latency_ms=5,fifo=True,fees=0,public_depth_ticks=20,
          accounting='flat-cold-start-market-history-eof-drain-v1',scope='Market-only matching path; no user actions, strategy runs or PnL.'),
        python=platform.python_version(),elapsed_seconds=time.monotonic()-started,
        source_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        source_sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in
          [Path(__file__).resolve(), ROOT/'research/data_recheck_20261107/recheck.py',ROOT/'simulator/simulator.py',ROOT/'simulator/models.py']})
    summary['input'] = dict(path=str(path.resolve()), bytes=path.stat().st_size,
        identity='Locked manifest identity supplied by coordinator; full source hash not recomputed across closed suffix.')
    summary['artifacts'] = {}
    for p in out.iterdir():
        if p.is_file():
            with p.open('rb') as artifact:
                digest = hashlib.file_digest(artifact, 'sha256').hexdigest()
            summary['artifacts'][p.name] = dict(path=str(p.resolve()), bytes=p.stat().st_size, sha256=digest)
    (out/'summary.json').write_text(json.dumps(summary, indent=2, allow_nan=False)+'\n')
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', type=Path, required=True)
    parser.add_argument('--file', type=Path, required=True)
    parser.add_argument('--start-us', type=int, required=True)
    parser.add_argument('--end-us', type=int, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    interval(args.start_us, args.end_us)
    manifest = json.loads(args.manifest.read_text())
    train = next(s for s in manifest['segments'] if s['name'] == 'train')
    if manifest['id'] != DATASET or (train['start_us'],train['end_us']) != (TRAIN_START,TRAIN_END):
        parser.error('This campaign requires the locked Round 1 manifest')
    if (args.start_us,args.end_us) != (TRAIN_START,TRAIN_END):
        parser.error('Production scan must use the exact locked TRAIN interval')
    summary = extract(args.file, args.out, start_us=args.start_us,end_us=args.end_us,expected_rows=2646627)
    print(json.dumps({k:summary[k] for k in ('events_checked','grid_rows','conservation_residual','receipt')}),flush=True)


if __name__ == '__main__':
    main()
