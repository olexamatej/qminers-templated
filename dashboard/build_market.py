"""Offline 1 s market grid for the dashboard; reads the tape only up to a non-test segment end.

    uv run python -m dashboard.build_market --dataset <sha> --through train

The grid is a descriptive view of the public book, not a signal. Every row is the
state after the last event at or before `t_s`; per-second counters cover (t-1, t].
Round 1 rules allow charts only on train, so `--through` defaults to train and the
reserved test segment is always refused. Register the printed hash in market.py.
"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path

from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'research' / 'market_grid_20261107'
COLUMNS = ('t_s', 'mid', 'bid', 'ask', 'spread', 'bid_q', 'ask_q', 'bid_visible', 'ask_visible',
           'imbalance', 'trades', 'volume', 'signed_volume', 'ofi')


def sha256(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def best(views):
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

    def __init__(self, first_us):
        super().__init__()
        self.rows = []
        self.next_us = (first_us // 1_000_000 + 1) * 1_000_000
        self.state = None
        self.quote = None
        self.trades = self.volume = self.signed = 0
        self.ofi = 0.0

    def _flush(self, until_us):
        while self.state is not None and self.next_us < until_us:
            self.rows.append({'t_s': self.next_us / 1e6, **self.state, 'trades': self.trades,
                              'volume': self.volume, 'signed_volume': self.signed, 'ofi': self.ofi})
            self.trades = self.volume = self.signed = 0
            self.ofi = 0.0
            self.next_us += 1_000_000

    def on_order_book_change(self, snapshot, trades):
        # Events exactly at a grid time belong to that sample (as-of <= t).
        self._flush(snapshot.timestamp_us)
        bid, bid_q = best(snapshot.bids)
        ask, ask_q = best(snapshot.asks)
        valid = math.isfinite(bid) and math.isfinite(ask)
        if self.quote is not None and valid and all(map(math.isfinite, self.quote[:2])):
            # Cont-Kukanov-Stoikov order flow imbalance at the best level, event by event.
            b0, a0, B0, A0 = self.quote
            self.ofi += (bid >= b0) * bid_q - (bid <= b0) * B0 - (ask <= a0) * ask_q + (ask >= a0) * A0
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


def build(dataset_id, through='train', out=OUT, root=ROOT):
    dataset = json.loads((root / 'experiments' / 'datasets' / f'{dataset_id}.json').read_text())
    names = [s['name'] for s in dataset['segments']]
    if through == 'test' or through not in names:
        raise SystemExit(f'--through musí být netestovací segment z {names}')
    segments = dataset['segments'][:names.index(through) + 1]
    if any(s['name'] == 'test' for s in segments):
        raise SystemExit('Grid nesmí zasáhnout do rezervovaného testu')
    end_us = segments[-1]['end_us']
    tape = root / 'data' / 'snapshots' / f'{dataset_id}.csv'
    if sha256(tape) != dataset_id:
        raise SystemExit('Cache pásky nesouhlasí s hashem datasetu; spusť experiment.py cache')
    config = SimulationConfig(order_accept_delay_ms=5, public_depth=20, max_position=100,
                              max_potential_position=1000, position_breach_penalty_per_second=10000)
    feed = GridFeed(dataset['first_us'])
    ExchangeSimulator(feed, config).run(tape, end_us=end_us)
    # Close the last full second inside the window; never extrapolate past end_us.
    feed._flush(min(end_us, (dataset['last_us'] // 1_000_000 + 1) * 1_000_000) + 1)
    rows = [r for r in feed.rows if r['t_s'] * 1e6 < end_us]
    directory = out / dataset['name']
    directory.mkdir(parents=True, exist_ok=True)
    grid = directory / 'grid_1s.csv'
    with grid.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, COLUMNS, lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k: ('' if isinstance(v, float) and not math.isfinite(v) else
                                 (int(v) if isinstance(v, float) and v.is_integer() else v)) for k, v in row.items()})
    manifest = {
        'dataset': dataset_id, 'dataset_name': dataset['name'], 'through_segment': through,
        'end_us': end_us, 'points': len(rows), 'columns': list(COLUMNS),
        'sampling': 'stav po posledním eventu <= t_s; trades/volume/signed_volume/ofi za (t-1 s, t]',
        'source_sha256': {str(p.relative_to(root)): sha256(p) for p in
                          (Path(__file__), root / 'simulator' / 'simulator.py', root / 'simulator' / 'models.py')},
        'grid_sha256': sha256(grid),
    }
    (directory / 'manifest.json').write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + '\n')
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--dataset', required=True)
    parser.add_argument('--through', default='train', help='poslední zahrnutý segment (výchozí train; test nikdy)')
    args = parser.parse_args()
    manifest = build(args.dataset, args.through)
    print(json.dumps({k: manifest[k] for k in ('dataset_name', 'through_segment', 'end_us', 'points', 'grid_sha256')}, indent=2))


if __name__ == '__main__':
    main()
