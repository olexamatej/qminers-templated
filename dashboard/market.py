"""Load the 1 s market grid written by `dashboard.build_market`."""

import csv
import math
from pathlib import Path

GRID = Path(__file__).with_name('market') / 'round4_1s.csv'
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
