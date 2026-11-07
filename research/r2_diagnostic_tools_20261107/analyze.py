"""Offline FIFO round trips from the simulator's complete trades.csv ledger."""
import argparse
from collections import Counter, deque
import csv
import hashlib
import json
from pathlib import Path


def read_fills(path):
    with Path(path).open(newline='') as stream:
        rows = csv.DictReader(stream)
        required = {'timestamp_us', 'price', 'taker_side', 'quantity',
                    'taker_order_id', 'maker_order_id', 'taker_owner', 'maker_owner'}
        if not required.issubset(rows.fieldnames or []):
            raise ValueError('Missing TradeLogger columns: ' + str(sorted(required - set(rows.fieldnames or []))))
        previous = -1
        for row in rows:
            time = int(row['timestamp_us'])
            if time < previous:
                raise ValueError('Trade timestamps must be nondecreasing; preserve file order')
            previous = time
            if row['taker_side'] not in ('B', 'A'):
                raise ValueError('Invalid taker side')
            owners = row['taker_owner'], row['maker_owner']
            if any(owner not in ('market', 'user') for owner in owners) or owners == ('user', 'user'):
                raise ValueError('Unknown owners or unsupported self trade')
            if 'user' not in owners:
                continue
            role = 'taker' if owners[0] == 'user' else 'maker'
            sign = (1 if row['taker_side'] == 'B' else -1) * (1 if role == 'taker' else -1)
            quantity = int(row['quantity'])
            if quantity <= 0:
                raise ValueError('Fill quantity must be positive')
            yield dict(time=time, price=int(row['price']), quantity=quantity, sign=sign,
                       role=role, order_id=row[role + '_order_id'])


def analyze(fills, start_us, end_us):
    """Require a complete flat-start account; closing fills use FIFO cost basis."""
    if end_us <= start_us:
        raise ValueError('Require a positive window')
    inventory, previous, cash = 0, start_us, 0
    durations, counts, transitions = Counter(), Counter(), Counter()
    lots, trips, episodes = deque(), [], []
    episode_start = None
    ids = set()
    for fill in fills:
        time, quantity, sign = fill['time'], fill['quantity'], fill['sign']
        if not previous <= time <= end_us or quantity <= 0 or sign not in (-1, 1):
            raise ValueError('Invalid fill or incomplete window; do not slice a non-flat ledger')
        durations[inventory] += time - previous
        after = inventory + sign * quantity
        reduce = min(abs(inventory), quantity) if inventory * sign < 0 else 0
        increase = quantity - reduce
        counts[fill['role'] + '_reduce_lots'] += reduce
        counts[fill['role'] + '_increase_lots'] += increase
        counts['traded_lots'] += quantity
        counts['fill_matches'] += 1
        counts['cross_zero_fill_matches'] += int(inventory * after < 0)
        ids.add(fill['order_id'])
        transitions[f'{inventory}->{after}'] += 1
        remaining = quantity
        while remaining and lots and lots[0]['sign'] != sign:
            opening = lots[0]
            closed = min(remaining, opening['quantity'])
            trips.append(dict(side='long' if opening['sign'] == 1 else 'short',
                              quantity=closed, open_us=opening['time'], close_us=time,
                              holding_us=time - opening['time'],
                              pnl=closed * opening['sign'] * (fill['price'] - opening['price']),
                              open_price=opening['price'], close_price=fill['price'],
                              open_role=opening['role'], close_role=fill['role'],
                              open_order_id=opening['order_id'], close_order_id=fill['order_id']))
            remaining -= closed
            opening['quantity'] -= closed
            if opening['quantity'] == 0:
                lots.popleft()
        if remaining:
            lots.append(dict(fill, quantity=remaining))
        cash -= sign * quantity * fill['price']
        if episode_start is not None:
            episodes.append(dict(inventory=inventory, start_us=episode_start, end_us=time,
                                 duration_us=time - episode_start, right_censored=False))
        episode_start = time if after in (-100, 100) else None
        inventory, previous = after, time
    durations[inventory] += end_us - previous
    if episode_start is not None:
        episodes.append(dict(inventory=inventory, start_us=episode_start, end_us=end_us,
                             duration_us=end_us - episode_start, right_censored=True))
    summary = {}
    for side in ('long', 'short'):
        selected = [trip for trip in trips if trip['side'] == side]
        volume = sum(trip['quantity'] for trip in selected)
        pnl = sum(trip['pnl'] for trip in selected)
        summary[side] = dict(closed_lots=volume, realized_fifo_pnl=pnl,
                             pnl_per_closed_lot=pnl / volume if volume else None,
                             quantity_weighted_holding_us=sum(t['quantity'] * t['holding_us'] for t in selected) / volume if volume else None)
    duration = end_us - start_us
    return dict(window=dict(start_us=start_us, end_us=end_us, initial_inventory=0),
                final_inventory=inventory, cash=cash, fifo=summary, round_trips=trips,
                open_lots=[dict(lot, age_at_end_us=end_us - lot['time'], right_censored=True) for lot in lots],
                time_at_inventory_us=dict(sorted(durations.items())),
                mean_inventory=sum(i * t for i, t in durations.items()) / duration,
                mean_abs_inventory=sum(abs(i) * t for i, t in durations.items()) / duration,
                edge_time_fraction=sum(durations[i] for i in (-100, 100)) / duration,
                edge_episodes=episodes, transitions=dict(transitions),
                fills=dict(counts, distinct_filled_order_ids=len(ids)),
                missing_data={
                    'blocked_opportunities': 'trades.csv has inventory but no contemporaneous own resting orders. Requires ordered book_deltas.csv or event-order-aware DEBUG log join; not inferred from inventory alone.',
                    'markouts_0.1_1_5s': 'trades.csv has no midpoint. Requires DEBUG public_snapshot/book reconstruction; unavailable in this FIFO-only tool.'},
                interpretation='FIFO accounting attribution, no fees or penalties; open lots are censored. Not simulator total PnL or economic superiority. No blocked-order lost-profit estimate.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--trades', type=Path, required=True)
    parser.add_argument('--start-us', type=int, required=True)
    parser.add_argument('--end-us', type=int, required=True)
    args = parser.parse_args()
    result = analyze(read_fills(args.trades), args.start_us, args.end_us)
    with args.trades.open('rb') as stream:
        result['input'] = dict(path=str(args.trades.resolve()), sha256=hashlib.file_digest(stream, 'sha256').hexdigest())
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
