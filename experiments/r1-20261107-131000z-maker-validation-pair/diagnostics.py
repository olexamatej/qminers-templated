"""Train-only diagnostics for runner logs: 20-minute block PnL, inventory exposure and fill markouts.

Usage: python diagnostics.py <logs/experiments/run-id> [...]  -> JSON on stdout.
Block PnL is the increment of the per-second mark-to-market (sweep) series in pnl.csv.
Markout proxy: signed (last market-market trade price at fill+h) - fill price, per lot, h in {1 s, 10 s}.
"""

import bisect
import csv
import json
import sys
from pathlib import Path

BLOCK_US = 20 * 60 * 1_000_000
HORIZONS_US = (1_000_000, 10_000_000)


def blocks(logs, start_us):
    edges, last = {}, 0.0
    with (logs / 'pnl.csv').open() as stream:
        for row in csv.DictReader(stream):
            block = (int(row['timestamp_us']) - start_us) // BLOCK_US
            edges[block] = float(row['pnl'])
    out, previous = [], 0.0
    for block in sorted(edges):
        out.append(round(edges[block] - previous, 2))
        previous = edges[block]
    return out


def fills_and_markouts(logs):
    times, prices = [], []
    with (logs / 'trades.csv').open() as stream:
        for t in csv.DictReader(stream):
            if t['taker_owner'] == 'market' and t['maker_owner'] == 'market':
                times.append(int(t['timestamp_us']))
                prices.append(int(t['price']))
    sums = {h: [0.0, 0] for h in HORIZONS_US}
    volume, inventories = 0, []
    with (logs / 'fills.csv').open() as stream:
        for f in csv.DictReader(stream):
            ts, qty, price = int(f['timestamp_us']), int(f['quantity']), int(f['price'])
            sign = 1 if f['side'] == 'B' else -1
            volume += qty
            inventories.append(abs(int(f['inventory'])))
            for h in HORIZONS_US:
                i = bisect.bisect_right(times, ts + h) - 1
                if i >= 0 and times[i] > ts:
                    sums[h][0] += sign * (prices[i] - price) * qty
                    sums[h][1] += qty
    inventories.sort()
    q95 = inventories[int(0.95 * (len(inventories) - 1))] if inventories else 0
    return {'volume_lots': volume, 'abs_inventory_at_fill_q95': q95,
            'markout_ticks_per_lot': {f'{h // 1000}ms': round(s / n, 4) if n else None
                                      for h, (s, n) in sums.items()}}


def main():
    report = {}
    for path in sys.argv[1:]:
        logs = Path(path)
        start_us = json.loads((logs / 'metadata.json').read_text())['segment']['start_us']
        report[logs.name] = {'block_pnl_20min': blocks(logs, start_us), **fills_and_markouts(logs)}
    json.dump(report, sys.stdout, indent=1)


if __name__ == '__main__':
    main()
