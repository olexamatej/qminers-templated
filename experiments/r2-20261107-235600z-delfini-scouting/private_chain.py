"""Verify and align the authoritative PRIVATE joint6 evaluation with the leaderboard.

No archive entry is executed or extracted to disk. Bid/ask reconstruction uses
market-owner book deltas (which include our fills' impact on exogenous liquidity);
own cash, signed inventory and volume are independently rebuilt from trades.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
from collections import Counter
from pathlib import Path
import zipfile

import numpy as np

from analyze_scouting import linear, multifactor, stats

ROUND2 = 'a717d948-0703-4a36-b0ce-c6c6b1660da6'
JOINT6 = '1d9c33c2a5b30aadfb3c16cf7286706fa8ad68f1566db360999a097df3dbb780'


def rows(archive: zipfile.ZipFile, name: str):
    with archive.open(name) as binary:
        text = io.TextIOWrapper(binary, encoding='utf-8', newline='')
        reader = csv.DictReader(text)
        yield reader.fieldnames
        yield from reader


def times(raw: list[dict]) -> np.ndarray:
    return np.rint(np.asarray([float(point['elapsedS']) for point in raw]) * 1_000_000).astype(np.int64)


def grid_summary(grid_us: np.ndarray) -> dict:
    arrays = {name: np.full(len(grid_us), np.nan) for name in
              ('source_t_us', 'source_age_ms', 'bid', 'ask', 'mid', 'spread', 'bq', 'aq',
               'b20', 'a20', 'bid_levels20', 'ask_levels20')}
    counts = Counter()
    errors = []
    return {'arrays': arrays, 'counts': counts, 'errors': errors, 'grid_us': grid_us}


def reconstruct_book(archive: zipfile.ZipFile, grid_us: np.ndarray) -> dict:
    result = grid_summary(grid_us)
    arrays = result['arrays']
    counts = result['counts']
    errors = result['errors']
    bids = {}
    asks = {}
    last_market_delta = None
    index = 0
    previous = None
    origin_us = None
    targets = None

    def capture(position, target):
        best_bid = max((price for price, quantity in bids.items() if quantity > 0), default=None)
        best_ask = min((price for price, quantity in asks.items() if quantity > 0), default=None)
        arrays['source_t_us'][position] = last_market_delta if last_market_delta is not None else np.nan
        arrays['source_age_ms'][position] = (target - last_market_delta) / 1000 if last_market_delta is not None else np.nan
        if best_bid is not None:
            arrays['bid'][position] = best_bid
            arrays['bq'][position] = bids[best_bid]
            bid_levels = sorted(((price, quantity) for price, quantity in bids.items() if quantity > 0), reverse=True)[:20]
            arrays['b20'][position] = sum(quantity for _, quantity in bid_levels)
            arrays['bid_levels20'][position] = len(bid_levels)
        if best_ask is not None:
            arrays['ask'][position] = best_ask
            arrays['aq'][position] = asks[best_ask]
            ask_levels = sorted((price, quantity) for price, quantity in asks.items() if quantity > 0)[:20]
            arrays['a20'][position] = sum(quantity for _, quantity in ask_levels)
            arrays['ask_levels20'][position] = len(ask_levels)
        if best_bid is not None and best_ask is not None and best_ask > best_bid:
            arrays['mid'][position] = (best_bid + best_ask) / 2
            arrays['spread'][position] = best_ask - best_bid

    iterator = rows(archive, 'book_deltas.csv')
    header = next(iterator)
    expected = ['timestamp_us', 'side', 'price', 'owner', 'qty_diff']
    if header != expected:
        errors.append(f'book header mismatch: {header!r}')
    min_time = max_time = None
    for row in iterator:
        counts['rows'] += 1
        try:
            timestamp = int(row['timestamp_us'])
            price = int(row['price'])
            owner = row['owner']
            side = row['side']
            difference = int(row['qty_diff'])
            if timestamp < 0 or price <= 0 or difference == 0 or owner not in ('market', 'user') or side not in ('B', 'A'):
                raise ValueError('invalid range/category/zero qty_diff')
            if previous is not None and timestamp < previous:
                errors.append(f'decreasing book timestamp at row {counts["rows"] + 1}')
            previous = timestamp
            min_time = timestamp if min_time is None else min(min_time, timestamp)
            max_time = timestamp if max_time is None else max(max_time, timestamp)
            if origin_us is None:
                origin_us = timestamp
                targets = grid_us + origin_us
            while index < len(targets) and targets[index] < timestamp:
                capture(index, int(targets[index]))
                index += 1
            if owner == 'market':
                book = bids if side == 'B' else asks
                updated = book.get(price, 0) + difference
                if updated < 0:
                    counts['negative_market_quantity_rows'] += 1
                    if len(errors) < 20:
                        errors.append(f'negative market quantity at row {counts["rows"] + 1}, price {price}, qty {updated}')
                if updated:
                    book[price] = updated
                else:
                    book.pop(price, None)
                last_market_delta = timestamp
                counts[f'{side}_delta_rows'] += 1
                counts[f'{side}_absolute_delta_lots'] += abs(difference)
        except (ValueError, KeyError) as exc:
            counts['invalid_rows'] += 1
            if len(errors) < 20:
                errors.append(f'book row {counts["rows"] + 1}: {exc}')
    if targets is None:
        errors.append('empty book log')
        targets = grid_us
    while index < len(grid_us):
        capture(index, int(targets[index]))
        index += 1
    result.update(min_time_us=min_time, max_time_us=max_time, origin_us=origin_us)
    return result


def reconstruct_trades(archive: zipfile.ZipFile, grid_us: np.ndarray, origin_us: int) -> dict:
    names = ('own_inventory_delta', 'own_cash_delta', 'own_buy_lots', 'own_sell_lots', 'own_volume',
             'aggressive_buy_lots', 'aggressive_sell_lots', 'market_taker_buy_lots', 'market_taker_sell_lots',
             'user_taker_buy_lots', 'user_taker_sell_lots', 'all_volume', 'match_count')
    aggregates = {name: np.zeros(len(grid_us), dtype=float) for name in names}
    counts = Counter()
    errors = []
    filled_order_ids = set()
    previous = min_time = max_time = None
    iterator = rows(archive, 'trades.csv')
    expected = ['timestamp_us', 'price', 'taker_side', 'quantity', 'taker_order_id', 'maker_order_id',
                'taker_owner', 'maker_owner']
    if next(iterator) != expected:
        errors.append('trade header mismatch')
    for row in iterator:
        counts['rows'] += 1
        try:
            timestamp = int(row['timestamp_us'])
            price = int(row['price'])
            quantity = int(row['quantity'])
            side = row['taker_side']
            taker_owner = row['taker_owner']
            maker_owner = row['maker_owner']
            if timestamp < 0 or price <= 0 or quantity <= 0 or side not in ('B', 'A'):
                raise ValueError('invalid trade fields')
            if taker_owner not in ('market', 'user') or maker_owner not in ('market', 'user'):
                raise ValueError('invalid owners')
            if previous is not None and timestamp < previous:
                errors.append(f'decreasing trade timestamp at row {counts["rows"] + 1}')
            previous = timestamp
            min_time = timestamp if min_time is None else min(min_time, timestamp)
            max_time = timestamp if max_time is None else max(max_time, timestamp)
            # Trades belong to the first sample at or after their timestamp.
            # This avoids lookahead in as-of account features and bounds every
            # arbitrary-window interval on both sides.
            position = int(np.searchsorted(grid_us + origin_us, timestamp, side='left'))
            if position < 0 or position >= len(grid_us):
                raise ValueError('trade outside public curve grid')
            aggressive = 'aggressive_buy_lots' if side == 'B' else 'aggressive_sell_lots'
            aggregates[aggressive][position] += quantity
            aggregates[f'{taker_owner}_taker_{"buy_lots" if side == "B" else "sell_lots"}'][position] += quantity
            aggregates['all_volume'][position] += quantity
            aggregates['match_count'][position] += 1
            if taker_owner == 'user' or maker_owner == 'user':
                sign = (1 if side == 'B' else -1) if taker_owner == 'user' else (-1 if side == 'B' else 1)
                user_id = row['taker_order_id'] if taker_owner == 'user' else row['maker_order_id']
                filled_order_ids.add(user_id)
                aggregates['own_inventory_delta'][position] += sign * quantity
                aggregates['own_cash_delta'][position] -= sign * quantity * price
                aggregates['own_volume'][position] += quantity
                aggregates['own_buy_lots' if sign > 0 else 'own_sell_lots'][position] += quantity
                counts['own_matches'] += 1
        except (ValueError, KeyError) as exc:
            counts['invalid_rows'] += 1
            if len(errors) < 20:
                errors.append(f'trade row {counts["rows"] + 1}: {exc}')
    result = {'counts': counts, 'errors': errors, 'filled_order_ids': len(filled_order_ids),
              'min_time_us': min_time, 'max_time_us': max_time}
    for name, values in aggregates.items():
        result[name] = values if name in ('all_volume', 'match_count', 'market_taker_buy_lots',
                                         'market_taker_sell_lots', 'user_taker_buy_lots',
                                         'user_taker_sell_lots', 'aggressive_buy_lots',
                                         'aggressive_sell_lots') else np.cumsum(values)
    return result


def verify_events(archive: zipfile.ZipFile) -> dict:
    iterator = rows(archive, 'events.csv')
    expected = ['timestamp_us', 'source', 'operation', 'order_id', 'side', 'price', 'quantity']
    header = next(iterator)
    counts = Counter()
    errors = [] if header == expected else [f'event header mismatch: {header!r}']
    previous = min_time = max_time = None
    fingerprints = set()
    first = last = None
    for row in iterator:
        counts['rows'] += 1
        if first is None:
            first = dict(row)
        last = dict(row)
        try:
            timestamp = int(row['timestamp_us'])
            source = row['source']
            if timestamp < 0 or source not in ('market', 'user') or not row['order_id']:
                raise ValueError('invalid time/source/order ID')
            if previous is not None and timestamp < previous:
                errors.append(f'decreasing event timestamp at row {counts["rows"] + 1}')
            if previous == timestamp:
                counts['duplicate_timestamp_rows'] += 1
            previous = timestamp
            min_time = timestamp if min_time is None else min(min_time, timestamp)
            max_time = timestamp if max_time is None else max(max_time, timestamp)
            counts[f'source_{source}'] += 1
            counts[f'operation_{row["operation"]}'] += 1
            signature = int.from_bytes(hashlib.blake2b('\x1f'.join(row.values()).encode(), digest_size=16).digest(), 'big')
            if signature in fingerprints:
                counts['duplicate_full_row_fingerprint_rows'] += 1
            fingerprints.add(signature)
        except (ValueError, KeyError) as exc:
            counts['invalid_rows'] += 1
            if len(errors) < 20:
                errors.append(f'event row {counts["rows"] + 1}: {exc}')
    return {'counts': dict(sorted(counts.items())), 'errors': errors[:20], 'min_time_us': min_time,
            'max_time_us': max_time, 'first_event': first, 'last_event': last}


def write_grid(path: Path, grid_us: np.ndarray, book: dict, trades: dict) -> None:
    arrays = book['arrays']
    fields = ('elapsed_s', 'timestamp_us', 'source_age_ms', 'bid', 'ask', 'mid', 'spread', 'bq', 'aq',
              'b20', 'a20', 'bid_levels20', 'ask_levels20', 'aggressive_buy_lots', 'aggressive_sell_lots',
              'market_taker_buy_lots', 'market_taker_sell_lots', 'user_taker_buy_lots', 'user_taker_sell_lots',
              'own_inventory', 'own_cash', 'own_buy_lots', 'own_sell_lots', 'own_volume', 'all_volume', 'match_count')
    with path.open('w', newline='') as handle:
        writer = csv.writer(handle, lineterminator='\n')
        writer.writerow(fields)
        for position, target in enumerate(grid_us):
            values = [arrays[name][position] for name in
                      ('source_t_us', 'source_age_ms', 'bid', 'ask', 'mid', 'spread', 'bq', 'aq',
                       'b20', 'a20', 'bid_levels20', 'ask_levels20')]
            values += [trades[name][position] for name in
                       ('aggressive_buy_lots', 'aggressive_sell_lots', 'market_taker_buy_lots',
                        'market_taker_sell_lots', 'user_taker_buy_lots', 'user_taker_sell_lots',
                        'own_inventory_delta', 'own_cash_delta', 'own_buy_lots', 'own_sell_lots',
                        'own_volume', 'all_volume', 'match_count')]
            writer.writerow([target / 1e6] + ['' if not math.isfinite(float(value)) else value for value in values])


def verify_and_build(archive_path: Path, evidence: Path) -> dict:
    evaluation = json.loads((evidence / 'evaluation.safe.json').read_text())
    verification = json.loads((evidence / 'archive-verification.json').read_text())
    public = json.loads((evidence.parent / 'public-leaderboard.raw.json').read_text())
    own = next(row for row in public if row['teamName'] == 'Olexa namichej')
    if evaluation.get('type') != 'PRIVATE' or evaluation.get('roundId') != ROUND2:
        raise ValueError('Not an explicit Round 2 PRIVATE evaluation')
    if verification['source_sha256'] != JOINT6:
        raise ValueError('Not the frozen joint6 source')
    grid_us = times(own['pnlSeries'])
    errors = []
    with zipfile.ZipFile(archive_path) as archive:
        metadata = json.loads(archive.read('metadata.json'))
        result = json.loads(archive.read('result.json'))
        book = reconstruct_book(archive, grid_us)
        trades = reconstruct_trades(archive, grid_us, book['origin_us'])
        events = verify_events(archive)
        pnl_iterator = rows(archive, 'pnl.csv')
        pnl_header = next(pnl_iterator)
        curve = {}
        previous = None
        for row in pnl_iterator:
            timestamp = int(round(float(row['elapsed_s']) * 1_000_000))
            value = float(row['pnl'])
            if previous is not None and timestamp < previous:
                errors.append('decreasing PnL curve timestamps')
            previous = timestamp
            if timestamp in curve and curve[timestamp] != value:
                errors.append('conflicting duplicate PnL timestamp')
            curve[timestamp] = value
        if pnl_header != ['elapsed_s', 'pnl']:
            errors.append('PnL header mismatch')
    own_public_values = np.asarray([float(point['pnl']) for point in own['pnlSeries']])
    aligned = np.asarray([curve.get(int(timestamp), np.nan) for timestamp in grid_us])
    differences = np.abs(aligned - own_public_values)
    if not np.isfinite(differences).all() or float(differences.max()) > 1e-6:
        errors.append('PRIVATE PnL does not reproduce all 481 public leaderboard points')
    for metric, value in evaluation['metrics'].items():
        if metric in result and result[metric] != value:
            errors.append(f'API/archive result mismatch: {metric}')
    for condition, message in [
        (result['inventory'] != trades['own_inventory_delta'][-1], 'independent final inventory mismatch'),
        (result['cash'] != trades['own_cash_delta'][-1], 'independent final cash mismatch'),
        (result['traded_volume'] != trades['own_volume'][-1], 'independent traded volume mismatch'),
        (result['fills'] != trades['filled_order_ids'], 'independent distinct filled order count mismatch'),
        (metadata.get('latency') != 0.005 or metadata.get('position_limit') != 100
         or metadata.get('max_potential_position') != 1000
         or metadata.get('position_breach_penalty_per_second') != 10000.0,
         'official execution/risk settings mismatch'),
        (book['origin_us'] != events['min_time_us'], 'book/event first timestamp mismatch'),
        (book['origin_us'] + grid_us[-1] != book['max_time_us'], 'book/grid final timestamp mismatch'),
        (book['arrays']['source_t_us'][0] != book['origin_us'], 'first grid state does not include first event'),
    ]:
        if condition:
            errors.append(message)
    errors = errors + book['errors'] + trades['errors'] + events['errors']
    accepted = not errors and not book['counts']['invalid_rows'] and not trades['counts']['invalid_rows']
    receipt = {
        'accepted_for_identical_private_curve_analysis': accepted,
        'evaluation_id': evaluation['id'], 'source_evaluation_id': evaluation.get('sourceEvaluationId'),
        'evaluation_type': evaluation['type'], 'source_sha256': verification['source_sha256'],
        'archive_sha256': verification['archive_sha256'], 'archive_crc_verified': verification['archive_crc_verified'],
        'archive_metadata': metadata, 'archive_result': result,
        'curve_points': len(grid_us), 'curve_first_elapsed_s': grid_us[0] / 1e6,
        'curve_last_elapsed_s': grid_us[-1] / 1e6,
        'evaluator_origin_us': book['origin_us'],
        'timestamp_mapping': 'absolute_time_us = evaluator_origin_us + round(elapsed_s * 1e6)',
        'curve_max_absolute_difference': float(np.nanmax(differences)),
        'curve_6000s': float(aligned[np.searchsorted(grid_us, 6_000_000_000)]),
        'public_6000s': float(own_public_values[np.searchsorted(grid_us, 6_000_000_000)]),
        'book_counts': dict(sorted(book['counts'].items())), 'book_time_us': [book['min_time_us'], book['max_time_us']],
        'trade_counts': dict(sorted(trades['counts'].items())), 'trade_time_us': [trades['min_time_us'], trades['max_time_us']],
        'event_verification': events,
        'own_footprint_caveat': 'Market-owner depth includes consumption by this run; it is the realized own-policy private book, not an unperturbed competitor book. No competitor fills/order IDs are available.',
        'errors': errors,
    }
    return {'receipt': receipt, 'book': book, 'trades': trades, 'grid_us': grid_us}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--archive', type=Path, required=True)
    parser.add_argument('--evidence', type=Path, required=True)
    args = parser.parse_args()
    built = verify_and_build(args.archive, args.evidence)
    receipt = built['receipt']
    (args.evidence / 'private-chain-verification-v3.json').write_text(json.dumps(receipt, indent=2) + '\n')
    if not receipt['accepted_for_identical_private_curve_analysis']:
        (args.evidence / 'curve-private-alignment-error-v3.json').write_text(json.dumps(receipt, indent=2) + '\n')
        raise SystemExit(json.dumps(receipt, indent=2))
    grid_path = args.evidence.parent / 'private-grid-25s-v3.csv'
    write_grid(grid_path, built['grid_us'], built['book'], built['trades'])
    receipt['private_grid_sha256'] = hashlib.sha256(grid_path.read_bytes()).hexdigest()
    (args.evidence / 'private-chain-verification-v3.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    main()
