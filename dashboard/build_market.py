"""Build the 1 s market grid the dashboard charts from a round recording.

    uv run python -m dashboard.build_market                      # data/round4_public.csv
    uv run python -m dashboard.build_market --csv data/x.csv --out dashboard/market/x_1s.csv

The grid is a descriptive view of the public book, not a signal. Every row is the state
after the last event at or before `t_s`; per-second counters cover (t-1, t].
"""

import argparse
import csv
import math
from pathlib import Path

from simulator.models import BookOrderView, OrderBookSnapshot, Trade
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CSV = ROOT / 'data' / 'round4_public.csv'
DEFAULT_OUT = Path(__file__).with_name('market') / 'round4_1s.csv'
COLUMNS = ('t_s', 'mid', 'bid', 'ask', 'spread', 'bid_q', 'ask_q', 'bid_visible', 'ask_visible',
           'imbalance', 'trades', 'volume', 'signed_volume', 'ofi')


def best(views: list[BookOrderView]) -> tuple[float, int]:
    """Price and resting quantity at the best level of one public side."""
    if not views:
        return math.nan, 0
    price = views[0].price
    quantity = 0
    for view in views:
        if view.price != price:
            break
        quantity += view.quantity
    return price, quantity


class GridFeed(BaseStrategy):
    """Samples the public book once per second; never sends orders."""

    def __init__(self) -> None:
        super().__init__()
        self.rows: list[dict[str, float]] = []
        self.next_us = 1_000_000
        self.last_us = 0
        self.state: dict[str, float] | None = None
        self.quote: tuple[float, float, int, int] | None = None
        self.trades = self.volume = self.signed = 0
        self.ofi = 0.0

    def flush(self, until_us: int) -> None:
        while self.state is not None and self.next_us < until_us:
            self.rows.append({'t_s': self.next_us / 1e6, **self.state, 'trades': self.trades,
                              'volume': self.volume, 'signed_volume': self.signed, 'ofi': self.ofi})
            self.trades = self.volume = self.signed = 0
            self.ofi = 0.0
            self.next_us += 1_000_000

    def on_order_book_change(self, snapshot: OrderBookSnapshot, trades: list[Trade]) -> None:
        # Events exactly at a grid time belong to that sample (as-of <= t).
        self.flush(snapshot.timestamp_us)
        self.last_us = snapshot.timestamp_us
        bid, bid_q = best(snapshot.bids)
        ask, ask_q = best(snapshot.asks)
        valid = math.isfinite(bid) and math.isfinite(ask)
        if self.quote is not None and valid and all(map(math.isfinite, self.quote[:2])):
            # Cont-Kukanov-Stoikov order flow imbalance at the best level, event by event.
            b0, a0, big_b0, big_a0 = self.quote
            self.ofi += (bid >= b0) * bid_q - (bid <= b0) * big_b0 - (ask <= a0) * ask_q + (ask >= a0) * big_a0
        self.quote = (bid, ask, bid_q, ask_q)
        for trade in trades:
            sign = 1 if trade.book_side == 'ask' else -1  # buyer-initiated when the maker rested on the ask
            self.trades += 1
            self.volume += trade.quantity
            self.signed += sign * trade.quantity
        self.state = {
            'mid': (bid + ask) / 2 if valid else math.nan, 'bid': bid, 'ask': ask,
            'spread': ask - bid if valid else math.nan, 'bid_q': bid_q, 'ask_q': ask_q,
            'bid_visible': sum(v.quantity for v in snapshot.bids),
            'ask_visible': sum(v.quantity for v in snapshot.asks),
            'imbalance': (bid_q - ask_q) / (bid_q + ask_q) if bid_q + ask_q else math.nan,
        }


def build(csv_path: Path, out: Path) -> int:
    """Replay `csv_path` and write the grid to `out`; returns the number of rows."""
    feed = GridFeed()
    ExchangeSimulator(feed, SimulationConfig(public_depth=20)).run(csv_path)
    feed.flush(feed.last_us + 1)  # close the last full second; never extrapolate past the tape
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, COLUMNS, lineterminator='\n')
        writer.writeheader()
        for row in feed.rows:
            writer.writerow({k: '' if isinstance(v, float) and not math.isfinite(v) else v for k, v in row.items()})
    return len(feed.rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--csv', type=Path, default=DEFAULT_CSV)
    parser.add_argument('--out', type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    print(f'{build(args.csv, args.out)} rows -> {args.out}')


if __name__ == '__main__':
    main()
