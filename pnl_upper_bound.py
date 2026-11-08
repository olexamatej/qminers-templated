"""Exact static-market optimum; an upper bound for flat-ending simulator PnL.

Run: python pnl_upper_bound.py data/archive/round1_ARCHIVED_DO_NOT_USE.csv.gz
This is not the attainable maximum under the simulator's execution rules.
"""

import argparse
from collections import Counter
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
import time


def match_profit(bids, asks):
    """Maximize flat cash by pairing highest demand with cheapest supply."""
    buys = iter(sorted(bids.items(), reverse=True))
    sells = iter(sorted(asks.items()))
    bid, bqty = next(buys, (0, 0))
    ask, aqty = next(sells, (0, 0))
    profit = volume = 0
    while bqty and aqty and bid > ask:
        qty = min(bqty, aqty)
        profit += qty * (bid - ask)
        volume += qty
        bqty -= qty
        aqty -= qty
        if not bqty:
            bid, bqty = next(buys, (0, 0))
        if not aqty:
            ask, aqty = next(sells, (0, 0))
    return profit, volume


def calculate(path):
    """Stream CSV/gzip, conserving every inserted lot, including unfilled IOC."""
    started = time.monotonic()
    path = Path(path)
    opener = gzip.open if path.suffix == '.gz' else open
    bids, asks = Counter(), Counter()
    events = inserts = 0
    first = previous = None
    with opener(path, 'rt', newline='', encoding='utf-8-sig') as stream:
        reader = csv.DictReader(stream)
        expected = {'Time', 'Operation', 'OrderId', 'Side', 'Volume', 'Price', 'Lifespan'}
        if reader.fieldnames is None or set(reader.fieldnames) != expected or len(reader.fieldnames) != len(expected):
            raise ValueError('Expected CSV header: Time,Operation,OrderId,Side,Volume,Price,Lifespan')
        for row in reader:
            try:
                if None in row or any(value is None for value in row.values()):
                    raise ValueError('Wrong column count')
                stamp = float(row['Time'])
                if not math.isfinite(stamp) or stamp < 0 or (previous is not None and stamp < previous):
                    raise ValueError('Time must be finite, nonnegative and nondecreasing')
                if not row['OrderId']:
                    raise ValueError('Missing OrderId')
                if row['Operation'] == 'Insert':
                    price, qty = int(row['Price']), int(row['Volume'])
                    if price <= 0 or qty <= 0 or row['Side'] not in ('B', 'A') or row['Lifespan'] not in ('G', 'F'):
                        raise ValueError('Invalid insert fields')
                    (bids if row['Side'] == 'B' else asks)[price] += qty
                    inserts += 1
                elif row['Operation'] != 'Cancel':
                    raise ValueError('Unsupported Operation')
            except (ValueError, TypeError) as error:
                raise ValueError(f'CSV line {reader.line_num}: {error}') from error
            first = stamp if first is None else first
            previous = stamp
            events += 1
    if not events:
        raise ValueError('Tape contains no events')
    # Hash decompressed bytes so CSV and gzip representations share an identity.
    with opener(path, 'rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    profit, volume = match_profit(bids, asks)
    return {
        'model': 'static_volume_conserving_flat_ending_relaxation',
        'exact_simulator_maximum': False,
        'flat_ending_pnl_upper_bound': profit,
        'units': 'price_ticks_times_lots',
        'matched_round_trip_lots': volume,
        'user_traded_lots_in_relaxation': 2 * volume,
        'ending_inventory': 0,
        'baseline_pnl': 0,
        'inserted_bid_lots': sum(bids.values()),
        'inserted_ask_lots': sum(asks.values()),
        'events': events,
        'inserts': inserts,
        'first_time_seconds': first,
        'last_time_seconds': previous,
        'input': str(path.resolve()),
        'csv_sha256': digest,
        'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'elapsed_seconds': time.monotonic() - started,
        'assumptions': [
            'Start and finish flat; each inserted market lot may be used at most once.',
            'All market bids and asks are simultaneously available at their limit prices.',
            'Ignore cancels, IOC expiry, market-market fills, queues, latency and intermediate position limits.',
            'No fees or inventory penalties; zero-profit trades may be omitted.',
        ],
        'limitations': [
            'A rigorous upper bound for flat-ending strategies, not an executable strategy or proven attainable PnL.',
            'Does not bound nonzero ending inventory under simulator sweep/fallback valuation.',
            'Does not validate matching-engine consistency of order IDs; assumes a valid event tape.',
            'Full hindsight over the input; this is not unseen validation evidence.',
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path, help='Market event CSV or CSV.gz')
    parser.add_argument('--output', type=Path, help='Also save the JSON result')
    args = parser.parse_args()
    if args.output and args.output.resolve() == args.data.resolve():
        parser.error('--output must not overwrite the input tape')
    result = json.dumps(calculate(args.data), indent=2) + '\n'
    if args.output:
        # Exclusive creation preserves evidence from previous calculations.
        with args.output.open('x') as stream:
            stream.write(result)
    print(result, end='')


if __name__ == '__main__':
    main()
