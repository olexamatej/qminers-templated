"""Build the 1 s order book recording the dashboard's book viewer reads.

    uv run python -m dashboard.build_book                      # data/round4_public.csv
    uv run python -m dashboard.build_book --csv data/x.csv --out dashboard/market/x_book_1s.csv

Same sampling as `build_market`: every row is the public book (aggregated per price level,
best first, as far as the simulator's public feed reaches) after the last event at or
before `t_s`. Levels are written as `price:quantity` joined by `;`.
"""

import argparse
import csv
from itertools import groupby
from pathlib import Path

from simulator.models import BookOrderView, OrderBookSnapshot, Trade
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CSV = ROOT / 'data' / 'round4_public.csv'
DEFAULT_OUT = Path(__file__).with_name('market') / 'round4_book_1s.csv'
COLUMNS = ('t_s', 'bids', 'asks')


def levels(views: list[BookOrderView]) -> str:
    """Aggregate one public side (already best first) into `price:quantity;...`."""
    return ';'.join(f'{price}:{sum(v.quantity for v in group)}' for price, group in groupby(views, key=lambda v: v.price))


class BookFeed(BaseStrategy):
    """Samples the public book once per second; never sends orders."""

    def __init__(self) -> None:
        super().__init__()
        self.rows: list[tuple[float, str, str]] = []
        self.next_us = 1_000_000
        self.last_us = 0
        self.state: tuple[str, str] | None = None

    def flush(self, until_us: int) -> None:
        while self.state is not None and self.next_us < until_us:
            self.rows.append((self.next_us / 1e6, *self.state))
            self.next_us += 1_000_000

    def on_order_book_change(self, snapshot: OrderBookSnapshot, trades: list[Trade]) -> None:
        # Events exactly at a grid time belong to that sample (as-of <= t).
        self.flush(snapshot.timestamp_us)
        self.last_us = snapshot.timestamp_us
        self.state = (levels(snapshot.bids), levels(snapshot.asks))


def build(csv_path: Path, out: Path) -> int:
    """Replay `csv_path` and write the recording to `out`; returns the number of rows."""
    feed = BookFeed()
    ExchangeSimulator(feed, SimulationConfig(public_depth=20)).run(csv_path)
    feed.flush(feed.last_us + 1)  # close the last full second; never extrapolate past the tape
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open('w', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(COLUMNS)
        writer.writerows(feed.rows)
    return len(feed.rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--csv', type=Path, default=DEFAULT_CSV)
    parser.add_argument('--out', type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    print(f'{build(args.csv, args.out)} rows -> {args.out}')


if __name__ == '__main__':
    main()
