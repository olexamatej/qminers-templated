"""Post-fill markouts of a full-logs backtest: what the mid did after each of your fills.

    uv run exchange-simulator --strategy strategies/archive/round1/market_maker.py --backtest data/sample.csv --log-dir logs/mm
    uv run python tools/markouts.py logs/mm --horizons 0.1 1 5 30

For a fill of direction d (+1 buy, -1 sell) at price p and time t, with market mid m:

    post_fill_move(h) = d * (m[t+h] - m[t])   # did the price run against us afterwards?
    entry_markout(h)  = d * (m[t+h] - p)      # ...including the spread we earned or paid

Both are in ticks per lot and volume-weighted. A maker with a positive entry markout
at h=0 but a negative one at longer horizons is being picked off (adverse selection;
see the my-quant wiki page of that name). Fills whose t+h falls past the end of the
tape are left out of that horizon. The mid uses market orders only, not yours.
"""

from __future__ import annotations

import argparse
import heapq
from pathlib import Path

import numpy as np
import pandas as pd


def market_mid_series(book_deltas: Path) -> tuple[np.ndarray, np.ndarray]:
    """Rebuild the market-only best bid/ask from the book deltas; return (times_us, mid) after each timestamp."""
    deltas = pd.read_csv(book_deltas)
    deltas = deltas[deltas['owner'] == 'market']
    levels: dict[str, dict[int, int]] = {'B': {}, 'A': {}}
    # Heaps of candidate best prices with lazy deletion: bids negated for a max-heap.
    heaps: dict[str, list[int]] = {'B': [], 'A': []}

    def best(side: str) -> int | None:
        heap, book = heaps[side], levels[side]
        while heap:
            price = -heap[0] if side == 'B' else heap[0]
            if book.get(price, 0) > 0:
                return price
            heapq.heappop(heap)
        return None

    times: list[int] = []
    mids: list[float] = []
    ts_col = deltas['timestamp_us'].to_numpy()
    side_col = deltas['side'].to_numpy()
    price_col = deltas['price'].to_numpy()
    qty_col = deltas['qty_diff'].to_numpy()
    for i in range(len(deltas)):
        side, price = side_col[i], int(price_col[i])
        book = levels[side]
        before = book.get(price, 0)
        book[price] = before + int(qty_col[i])
        if before <= 0 < book[price]:
            heapq.heappush(heaps[side], -price if side == 'B' else price)
        last_of_timestamp = i + 1 == len(deltas) or ts_col[i + 1] != ts_col[i]
        if last_of_timestamp:
            bid, ask = best('B'), best('A')
            if bid is not None and ask is not None:
                times.append(int(ts_col[i]))
                mids.append((bid + ask) / 2)
    return np.asarray(times), np.asarray(mids)


def user_fills(trades_csv: Path) -> pd.DataFrame:
    """Your fills as (timestamp_us, price, quantity, direction), from either side of the trade."""
    trades = pd.read_csv(trades_csv)
    taker_buy = np.where(trades['taker_side'] == 'B', 1, -1)
    as_taker = trades['taker_owner'] == 'user'
    as_maker = trades['maker_owner'] == 'user'
    fills = trades[as_taker | as_maker].copy()
    fills['direction'] = np.where(as_taker, taker_buy, -taker_buy)[as_taker | as_maker]
    fills['role'] = np.where(as_taker[as_taker | as_maker], 'taker', 'maker')
    return fills[['timestamp_us', 'price', 'quantity', 'direction', 'role']]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('log_dir', type=Path, help='a full-logs run directory (not --no-logs)')
    parser.add_argument('--horizons', type=float, nargs='+', default=[0.0, 0.1, 1.0, 5.0, 30.0], metavar='SECONDS')
    args = parser.parse_args()

    times, mids = market_mid_series(args.log_dir / 'book_deltas.csv')
    fills = user_fills(args.log_dir / 'trades.csv')
    if fills.empty:
        raise SystemExit('no fills in this run')

    t = fills['timestamp_us'].to_numpy()
    d = fills['direction'].to_numpy()
    q = fills['quantity'].to_numpy()
    mid_at = mids[np.clip(np.searchsorted(times, t, side='right') - 1, 0, None)]

    rows = []
    for h in args.horizons:
        later = t + int(h * 1_000_000)
        ok = later <= times[-1]
        mid_later = mids[np.clip(np.searchsorted(times, later, side='right') - 1, 0, None)]
        for group, mask in [('all', ok), ('buys', ok & (d > 0)), ('sells', ok & (d < 0))]:
            if not mask.any():
                continue
            w = q[mask]
            rows.append({
                'horizon_s': h,
                'fills': group,
                'n': int(mask.sum()),
                'lots': int(w.sum()),
                'post_fill_move': np.average(d[mask] * (mid_later[mask] - mid_at[mask]), weights=w),
                'entry_markout': np.average(d[mask] * (mid_later[mask] - fills['price'].to_numpy()[mask]), weights=w),
            })

    roles = fills['role'].value_counts().to_dict()
    print(f'{len(fills)} fills ({roles}), {int(q.sum())} lots; markouts in ticks per lot, volume-weighted\n')
    print(pd.DataFrame(rows).to_string(index=False, float_format=lambda x: f'{x:.3f}'))


if __name__ == '__main__':
    main()
