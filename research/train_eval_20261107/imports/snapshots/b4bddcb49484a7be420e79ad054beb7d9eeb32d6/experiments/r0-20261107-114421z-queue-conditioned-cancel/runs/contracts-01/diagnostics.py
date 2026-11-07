"""Offline instrumentation only; never imported by the standalone strategy.

Times/buckets use last observed public queue. They are NOT exact intra-sweep ranks.
Quote rows include unfilled/right-censored orders; no fill probability is inferred.
"""
import csv

from simulator.models import OrderStatus


class Diagnostics:
    def __init__(self, strategy, horizon_us=10_000):
        self.strategy = strategy
        self.horizon_us = horizon_us
        self.quotes = {}
        self.matches = []
        self.awaiting_markout = []
        self.last_us = 0
        self.quoted_us = 0
        self.bucket_us = {'front': 0, 'back': 0, 'unknown': 0}
        self.mid = None
        public, private = strategy.on_order_book_change, strategy.on_private_order_update

        def on_public(snapshot, trades):
            self.advance(snapshot.timestamp_us)
            public(snapshot, trades)
            bids = [o.price for o in snapshot.bids if o.owner == 'market']
            asks = [o.price for o in snapshot.asks if o.owner == 'market']
            self.mid = (bids[0] + asks[0]) / 2 if bids and asks and bids[0] < asks[0] else None
            for oid, rec in strategy.orders.items():
                row = self.quotes.get(oid)
                if row is not None:
                    row['entry_queue'] = rec['entry_queue']
                    row['entry_observed_us'] = rec['entry_observed_us']
                    row['entry_observation_delay_us'] = (
                        rec['entry_observed_us'] - rec['accepted_us']
                        if rec['entry_observed_us'] is not None else None)
            waiting = []
            for match in self.awaiting_markout:
                if snapshot.timestamp_us >= match['timestamp_us'] + self.horizon_us and self.mid is not None:
                    match['markout_ticks'] = match['sign'] * (self.mid - match['price'])
                    match['markout_observed_us'] = snapshot.timestamp_us
                else:
                    waiting.append(match)
            self.awaiting_markout = waiting

        def on_private(event):
            self.advance(event.timestamp_us)
            rec = strategy.orders.get(event.order_id)
            if event.status == OrderStatus.ACCEPTED:
                self.quotes[event.order_id] = {
                    'accepted_us': event.timestamp_us, 'end_us': None,
                    'filled_quantity': 0, 'entry_queue': None, 'entry_observed_us': None,
                    'entry_observation_delay_us': None, 'right_censored': True,
                }
            elif event.status in (OrderStatus.PARTIALLY_FILLED, OrderStatus.FILLED):
                q = rec['queue']
                match = {
                    'timestamp_us': event.timestamp_us, 'order_id': event.order_id,
                    'quantity': event.filled_quantity, 'price': event.fill_price,
                    'sign': 1 if rec['side'].value == 'B' else -1,
                    'wait_us': event.timestamp_us - rec['accepted_us'],
                    'queue': q.copy() if q is not None else None,
                    'queue_age_us': event.timestamp_us - rec['queue_us'] if q is not None else None,
                    'bucket': self.bucket(rec), 'markout_ticks': None,
                    'markout_observed_us': None,
                }
                self.matches.append(match)
                self.awaiting_markout.append(match)
                self.quotes[event.order_id]['filled_quantity'] += event.filled_quantity
            if event.status in (OrderStatus.FILLED, OrderStatus.CANCELED):
                row = self.quotes[event.order_id]
                row['end_us'] = event.timestamp_us
                row['right_censored'] = False
                row['terminal_status'] = event.status.value
            private(event)

        strategy.on_order_book_change = on_public
        strategy.on_private_order_update = on_private

    def bucket(self, rec):
        if rec['queue'] is None:
            return 'unknown'
        return 'front' if self.strategy.is_front(rec) else 'back'

    def advance(self, timestamp_us):
        dt = timestamp_us - self.last_us
        for rec in self.strategy.orders.values():
            if rec['accepted_us'] is not None:
                self.quoted_us += dt
                self.bucket_us[self.bucket(rec)] += dt
        self.last_us = timestamp_us

    def finish(self, timestamp_us, result):
        self.advance(timestamp_us)
        for row in self.quotes.values():
            if row['right_censored']:
                row['end_us'] = timestamp_us
        # Exact maker/taker quantities require the simulator's trade log, including EOF.
        return {
            'quoted_order_us': self.quoted_us,
            'pnl_per_quoted_order_second': result.pnl / (self.quoted_us / 1e6) if self.quoted_us else None,
            'last_observed_queue_bucket_us': self.bucket_us,
            'counts': self.strategy.stats.copy(),
            'quotes': self.quotes, 'matches': self.matches,
            'markout_missing': len(self.awaiting_markout),
            'bucket_markouts': bucket_markouts(self.matches),
            'markout_horizon_us': self.horizon_us,
            'maker_taker_quantity': 'read trade log including EOF; not inferred from public callbacks',
            'queue_interpretation': 'last public observation; may be stale within a sweep',
        }


def trade_quantities(path):
    """Exact local trade-log accounting, includes EOF matches and excludes market-market."""
    maker, taker = 0, 0
    with open(path, newline='') as stream:
        for row in csv.DictReader(stream):
            quantity = int(row['quantity'])
            if row['maker_owner'] == 'user':
                maker += quantity
            if row['taker_owner'] == 'user':
                taker += quantity
    return {'maker_quantity': maker, 'taker_quantity': taker}


def bucket_markouts(matches):
    """Quantity-weighted diagnostic markouts with missing observations made explicit."""
    result = {}
    for bucket in ('front', 'back', 'unknown'):
        rows = [m for m in matches if m['bucket'] == bucket]
        measured = [m for m in rows if m['markout_ticks'] is not None]
        quantity = sum(m['quantity'] for m in measured)
        result[bucket] = {
            'matches': len(rows), 'missing': len(rows) - len(measured),
            'measured_quantity': quantity,
            'mean_markout_ticks': sum(m['quantity'] * m['markout_ticks'] for m in measured) / quantity if quantity else None,
        }
    return result
