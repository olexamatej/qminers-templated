"""Load the 1 s market grid and order book recording written by `dashboard.build_market` / `build_book`."""

import csv
import math
from pathlib import Path

GRID = Path(__file__).with_name('market') / 'round4_1s.csv'
BOOK = Path(__file__).with_name('market') / 'round4_book_1s.csv'
FIELDS = ('mid', 'bid', 'ask', 'spread', 'bid_q', 'ask_q', 'bid_visible', 'ask_visible',
          'imbalance', 'trades', 'volume', 'signed_volume', 'ofi')


def load(path: Path = GRID) -> list[dict]:
    """Grid rows as dicts with `timestamp_us`; a missing quote is None (a gap), never a zero."""
    if not path.exists():
        return []
    with path.open(newline='') as stream:
        points = []
        for row in csv.DictReader(stream):
            point = {'timestamp_us': round(float(row['t_s']) * 1_000_000)}
            for name in FIELDS:
                value = float(row[name]) if row[name] else math.nan
                point[name] = value if math.isfinite(value) else None
            points.append(point)
        return points


def parse_levels(text: str) -> list[tuple[int, int]]:
    """`price:quantity;...` as (price, quantity) pairs, best first."""
    return [(int(price), int(quantity)) for price, quantity in (level.split(':') for level in text.split(';'))] if text else []


def load_book(path: Path = BOOK) -> list[dict]:
    """Book recording rows as `{timestamp_us, bids, asks}`; each side is (price, quantity) levels, best first."""
    if not path.exists():
        return []
    with path.open(newline='') as stream:
        return [{'timestamp_us': round(float(row['t_s']) * 1_000_000), 'bids': parse_levels(row['bids']), 'asks': parse_levels(row['asks'])}
                for row in csv.DictReader(stream)]
