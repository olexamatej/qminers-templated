"""Measure quantity-weighted fill markouts on the original training prefix only."""
import argparse
from bisect import bisect_right
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from simulator.main import load_strategy_from_file
from simulator.models import OrderStatus, Side
from simulator.simulator import ExchangeSimulator, SimulationConfig

HORIZONS_US = (100_000, 500_000, 1_000_000, 5_000_000)


def summarize(fills, quotes, end_us):
    """Quotes may include None for unavailable two-sided public market depth."""
    times = [time for time, _ in quotes]
    rows = []
    for horizon in HORIZONS_US:
        entry_total = move_total = 0.0
        entry_volume = move_volume = eligible_fills = move_fills = 0
        censored_fills = censored_volume = missing_future_fills = 0
        negative_entry_volume = negative_move_volume = 0
        for time, sign, quantity, price, before_mid in fills:
            if time + horizon > end_us:
                censored_fills += 1
                censored_volume += quantity
                continue
            index = bisect_right(times, time + horizon) - 1
            future_mid = quotes[index][1] if index >= 0 else None
            if future_mid is None:
                missing_future_fills += 1
                continue
            entry = sign * (future_mid - price)
            entry_total += quantity * entry
            entry_volume += quantity
            eligible_fills += 1
            negative_entry_volume += quantity if entry < 0 else 0
            if before_mid is not None:
                move = sign * (future_mid - before_mid)
                move_total += quantity * move
                move_volume += quantity
                move_fills += 1
                negative_move_volume += quantity if move < 0 else 0
        rows.append(dict(horizon_seconds=horizon / 1_000_000,
            entry_markout=entry_total / entry_volume if entry_volume else None,
            post_fill_move=move_total / move_volume if move_volume else None,
            eligible_fill_events=eligible_fills, eligible_volume=entry_volume,
            post_fill_eligible_events=move_fills, post_fill_eligible_volume=move_volume,
            negative_entry_volume_fraction=negative_entry_volume / entry_volume if entry_volume else None,
            negative_move_volume_fraction=negative_move_volume / move_volume if move_volume else None,
            censored_fill_events=censored_fills, censored_volume=censored_volume,
            missing_future_midpoint_events=missing_future_fills))
    return rows


def self_check():
    # A buy loses after a fall; a sell gains. Quantity weighting and censoring matter.
    quotes = [(0, 100), (100_000, 97), (500_000, None), (1_000_000, 100)]
    fills = [(0, 1, 2, 99, 100), (0, -1, 1, 101, 100),
             (950_000, 1, 100, 100, 100)]
    rows = summarize(fills, quotes, 1_000_000)
    assert rows[0]['entry_markout'] == 0  # (-2*2 + 4)/3
    assert rows[0]['post_fill_move'] == -1  # (-3*2 + 3)/3
    assert rows[0]['eligible_volume'] == 3 and rows[0]['censored_volume'] == 100
    assert rows[1]['entry_markout'] is None and rows[1]['missing_future_midpoint_events'] == 2
    assert rows[3]['eligible_volume'] == 0 and rows[3]['censored_fill_events'] == 3


def measure(strategy_path, output):
    tape = ROOT / 'logs' / 'strategy-research' / 'fit.csv'
    source = strategy_path.read_bytes()
    strategy = load_strategy_from_file(strategy_path)
    public, private = strategy.on_order_book_change, strategy.on_private_order_update
    quotes, fills = [], []
    last_mid = None
    last_public_us = 0
    max_mid_age_us = 0

    def on_public(snapshot, trades):
        nonlocal last_mid, last_public_us
        bid = next((o.price for o in snapshot.bids if o.owner == 'market'), None)
        ask = next((o.price for o in snapshot.asks if o.owner == 'market'), None)
        mid = (bid + ask) / 2 if bid is not None and ask is not None and bid < ask else None
        last_public_us = snapshot.timestamp_us
        if not quotes or mid != last_mid:
            quotes.append((snapshot.timestamp_us, mid))
        last_mid = mid
        public(snapshot, trades)

    def on_private(event):
        nonlocal max_mid_age_us
        if event.status in (OrderStatus.PARTIALLY_FILLED, OrderStatus.FILLED):
            side = strategy.orders[event.order_id][0]
            fills.append((event.timestamp_us, 1 if side == Side.BUY else -1,
                          event.filled_quantity, event.fill_price, last_mid))
            max_mid_age_us = max(max_mid_age_us, event.timestamp_us - last_public_us)
        private(event)

    strategy.on_order_book_change = on_public
    strategy.on_private_order_update = on_private
    engine = ExchangeSimulator(strategy, SimulationConfig(max_position=100,
        max_potential_position=1000, position_breach_penalty_per_second=10000,
        order_accept_delay_ms=5))
    result = engine.run(tape)
    assert 0 < last_public_us < 2_300_000_000, 'Expected original training prefix only'
    assert sum(row[2] for row in fills) == result.traded_volume
    report = dict(
        scope='Original training prefix only; no validation or final-test data',
        dataset=str(tape.relative_to(ROOT)), dataset_sha256=hashlib.sha256(tape.read_bytes()).hexdigest(),
        strategy_sha256=hashlib.sha256(source).hexdigest(), strategy_source=source.decode(),
        engine=ExchangeSimulator.__module__,
        engine_source_sha256=hashlib.sha256((ROOT / 'simulator' / 'simulator.py').read_bytes()).hexdigest(),
        end_timestamp_us=last_public_us,
        midpoint_definition='Visible market-owned best bid/ask midpoint; own quotes excluded; unavailable/crossed book is missing',
        fill_midpoint_alignment='Last public observation preceding private fill callback; never post-fill public snapshot',
        horizon_alignment='Last public observation at or before fill timestamp + horizon',
        max_fill_reference_age_us=max_mid_age_us,
        weighting='Actual filled quantity; a partial-fill callback is one fill event',
        metric_units='Price ticks per traded unit; no fees or executable closing spread deducted',
        result=result.model_dump(mode='json'), fill_events=len(fills),
        all_fills=summarize(fills, quotes, last_public_us),
        buys=summarize([fill for fill in fills if fill[1] == 1], quotes, last_public_us),
        sells=summarize([fill for fill in fills if fill[1] == -1], quotes, last_public_us))
    output.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({key: report[key] for key in ('strategy_sha256', 'result', 'fill_events', 'all_fills')}, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--strategy', type=Path, default=ROOT / 'strategies' / 'inventory_market_maker.py')
    parser.add_argument('--output', type=Path, default=ROOT / 'research' / 'markout_results.json')
    parser.add_argument('--self-check', action='store_true')
    args = parser.parse_args()
    self_check()
    if args.self_check:
        print('Sell sign, quantity weighting, missing quotes, and horizon censoring checks pass.')
    else:
        measure(args.strategy, args.output)
