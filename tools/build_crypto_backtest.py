"""Convert public Bitstamp L3 order/trade feeds into two Arena stress tapes."""
from __future__ import annotations
import argparse
import csv
from decimal import Decimal, ROUND_DOWN
import hashlib
import json
from collections import Counter
from pathlib import Path

SPECS = {'btcusd': {'lots_per_coin': 1_000_000, 'tick_per_usd': 100},
         'ethusd': {'lots_per_coin': 100_000, 'tick_per_usd': 100}}
EXCHANGE_SPECS = {'btcusd': {'lots_per_coin': 10_000, 'tick_per_usd': 1},
                  'ethusd': {'lots_per_coin': 1_000, 'tick_per_usd': 10}}
HEADER = ['Time', 'Operation', 'OrderId', 'Side', 'Volume', 'Price', 'Lifespan']
START = 60_000_000
END = 660_000_000


def clock_us(timestamp):
    return ((int(timestamp[11:13]) * 60 + int(timestamp[14:16])) * 60 + int(timestamp[17:19])) * 1_000_000 + int(timestamp[20:26])


def scaled(value, multiplier):
    return int((Decimal(str(value)) * multiplier).to_integral_value(rounding=ROUND_DOWN))


def price(value, multiplier=100):
    result = Decimal(str(value)) * multiplier
    if result != result.to_integral_value() or result <= 0:
        raise ValueError(f'Price is not a positive tick: {value}')
    return int(result)


def timestamp(value):
    return f'{value // 1_000_000}.{value % 1_000_000:06d}'


class Market:
    def __init__(self, symbol, output, spec=None):
        self.symbol = symbol
        spec = spec or SPECS[symbol]
        self.multiplier = spec['lots_per_coin']
        self.tick_multiplier = spec['tick_per_usd']
        self.book = {}
        self.aggressors = Counter()
        self.skipped_aggressors = set()
        self.counts = Counter()
        self.quotes = {}
        self.next_checkpoint = START + 10_000_000
        self.file = None
        self.path = output / (symbol + '.csv')
        self.has_snapshot = False
        self.pre_snapshot = []
        self.n = 0
        self.prices = {}

    def best(self, side):
        levels = {}
        for s, p, q in self.book.values():
            if s == side and q:
                levels[p] = levels.get(p, 0) + q
        if not levels:
            return None
        p = max(levels) if side == 'B' else min(levels)
        return (p, levels[p])

    def before(self, now):
        while self.next_checkpoint <= now and self.next_checkpoint < END:
            self.quotes[str((self.next_checkpoint - START) // 1_000_000)] = (self.best('B'), self.best('A'))
            self.next_checkpoint += 10_000_000
        if self.file is None and now >= START:
            if not self.has_snapshot:
                raise ValueError(f'{self.symbol}: initial order book snapshot missing')
            self.file = self.path.open('x', newline='')
            self.writer = csv.writer(self.file, lineterminator='\n')
            self.writer.writerow(HEADER)
            for oid, (side, p, q) in self.book.items():
                self.insert(0, oid, side, p, q, 'G')
            self.counts['starting_orders'] = len(self.book)

    def insert(self, now, oid, side, p, q, lifespan):
        self.writer.writerow([timestamp(now), 'Insert', oid, side, q, p, lifespan])

    def cancel(self, now, oid):
        self.writer.writerow([timestamp(now), 'Cancel', oid, '', '', '', ''])

    def event(self, now, obj):
        self.before(now)
        active = self.file is not None and START <= now < END
        elapsed = now - START
        e, data = obj.get('event'), obj.get('data', {})
        if not self.has_snapshot and e in ('order_created', 'order_changed', 'order_deleted', 'trade'):
            self.pre_snapshot.append((now, obj))
            return
        if e == 'snapshot':
            if self.has_snapshot:
                raise ValueError(f'{self.symbol}: unexpected repeated snapshot; do not silently bridge a reconnect')
            self.has_snapshot = True
            for side, key in [('B', 'bids'), ('A', 'asks')]:
                for p, q, raw_id in data[key]:
                    qty = scaled(q, self.multiplier)
                    if Decimal(str(p)) <= 0:
                        self.counts['invalid_snapshot_price'] += 1
                    elif qty:
                        self.book['m' + str(raw_id)] = (side, price(p, self.tick_multiplier), qty)
                    else:
                        self.counts['dust_snapshot'] += 1
            snapshot_us = int(data['microtimestamp'])
            for buffered_time, buffered in self.pre_snapshot:
                if int(buffered['data']['microtimestamp']) >= snapshot_us:
                    self.event(buffered_time, buffered)
            self.pre_snapshot.clear()
        elif e == 'trade':
            # Feeds use type 0 for buyer-initiated and 1 for seller-initiated trades.
            side = 'B' if data['type'] == 0 else 'A'
            maker = 'm' + str(data['sell_order_id'] if side == 'B' else data['buy_order_id'])
            taker = 'm' + str(data['buy_order_id'] if side == 'B' else data['sell_order_id'])
            q = scaled(data['amount_str'], self.multiplier)
            self.aggressors[taker] += q
            if active:
                self.prices[elapsed // 5_000_000] = price(data['price_str'], self.tick_multiplier)
                self.counts['source_trades'] += 1
                if q == 0:
                    self.counts['dust_trades'] += 1
                elif maker not in self.book or self.book[maker][0] == side:
                    self.counts['unrepresented_trades'] += 1
                else:
                    self.n += 1
                    self.insert(elapsed, 't' + str(self.n), side, price(data['price_str'], self.tick_multiplier), q, 'F')
                    self.counts['represented_trades'] += 1
        elif e in ('order_created', 'order_changed', 'order_deleted'):
            oid = 'm' + str(data['id'])
            prev = self.book.pop(oid, None)
            if e != 'order_deleted':
                q = scaled(data['amount_str'], self.multiplier)
                if q and Decimal(data['price_str']) > 0:
                    side = 'B' if data['order_type'] == 0 else 'A'
                    p = price(data['price_str'], self.tick_multiplier)
                    self.book[oid] = (side, p, q)
                elif q:
                    self.counts['invalid_order_price'] += 1
                elif active:
                    self.counts['dust_orders'] += 1
            if e == 'order_created' and oid in self.aggressors:
                self.skipped_aggressors.add(oid)
                self.counts['delayed_aggressors'] += 1
            if oid in self.skipped_aggressors:
                if e == 'order_deleted':
                    self.skipped_aggressors.remove(oid)
                    self.aggressors.pop(oid, None)
                elif e == 'order_changed':
                    self.counts['skipped_aggressor_updates'] += 1
                # shortcut: delayed aggressor residuals are omitted; upgrade when a reliable event join is available.
                return
            if active and prev is not None:
                self.cancel(elapsed, oid)
            if active and oid in self.book:
                side, p, q = self.book[oid]
                self.insert(elapsed, oid, side, p, q, 'G')
            if e != 'order_created' and prev is None and active:
                self.counts['unknown_order_updates'] += 1

    def close(self):
        if self.file is None:
            raise ValueError(f'{self.symbol}: no active events')
        self.before(END)
        self.file.close()
        if len(self.quotes) != 59:
            raise ValueError(f'{self.symbol}: missing quote checkpoints')


def build(source, output, exchange_scale=False):
    specs = EXCHANGE_SPECS if exchange_scale else SPECS
    files = sorted(source.glob('*.ndjson'))
    if [p.name for p in files] != [f'{n:02}.ndjson' for n in range(11)]:
        raise ValueError('Expected exact source files 00.ndjson through 10.ndjson')
    output.mkdir(parents=True, exist_ok=False)
    markets = {symbol: Market(symbol, output, spec) for symbol, spec in specs.items()}
    source_hashes = {}
    last = -1
    for f in files:
        with f.open('rb') as h:
            source_hashes[f.name] = hashlib.file_digest(h, 'sha256').hexdigest()
        with f.open() as h:
            for line in h:
                if not line.strip():
                    raise ValueError(f'{f}: source contains a disconnect marker')
                t, raw = line.split(' ', 1)
                now = clock_us(t)
                if now < last:
                    raise ValueError(f'{f}: local timestamps out of order')
                last = now
                if now >= END:
                    break
                obj = json.loads(raw)
                symbol = obj.get('channel', '').rsplit('_', 1)[-1]
                if symbol in markets:
                    markets[symbol].event(now, obj)
    result = {'source': 'Tardis Bitstamp raw public data, 2025-06-01', 'source_hashes': source_hashes, 'start_utc': '2025-06-01T00:01:00Z', 'duration_seconds': 600, 'instruments': {}}
    for symbol, market in markets.items():
        market.close()
        with market.path.open('rb') as f:
            digest = hashlib.file_digest(f, 'sha256').hexdigest()
        result['instruments'][symbol] = {**specs[symbol], 'sha256': digest, 'counts': dict(market.counts), 'source_quotes': market.quotes}
    from tools.build_backtest_suite import render_svg
    chart_data = [{'title': symbol.upper() + ': Bitstamp spot', 'start_utc': result['start_utc'], 'points': market.prices} for symbol, market in markets.items()]
    render_svg(chart_data, output / 'charts.svg')
    svg = (output / 'charts.svg').read_text()
    (output / 'charts.svg').write_text(svg.replace('height="1500" viewBox="0 0 1100 1500"', 'height="315" viewBox="0 0 1100 315"'))
    (output / 'manifest.json').write_text(json.dumps(result, indent=2) + '\n')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--exchange-scale', action='store_true', help='Use $1 BTC/$0.10 ETH ticks and larger lots')
    args = parser.parse_args()
    result = build(args.source, args.output, args.exchange_scale)
    for name, item in result['instruments'].items():
        print(name, item['counts'], item['sha256'])

if __name__ == '__main__':
    main()
