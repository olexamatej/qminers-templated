"""Optional evaluator-side execution counts and ordered digests; no trading policy."""
from collections import Counter
from heapq import heappush, heappop

import numpy as np
import hashlib

from .store import json_bytes


class ExecutionObserver:
    def __init__(self, strategy):
        self.pending_markouts = []
        self.markouts = {kind: Counter() for kind in ('limit', 'ioc', 'maker', 'taker')}
        self.liquidity_lots = 0
        self.first_accepted = {}
        self.live_limits = {}
        self.closed_limit_ages = []
        self.maker_fill_ages = []
        self.residence = Counter()
        self.last_market_mid = None
        self.actions = Counter()
        self.statuses = Counter()
        self.requested_lots = self.fill_matches = self.filled_lots = 0
        self.action_hash = hashlib.sha256()
        self.private_hash = hashlib.sha256()
        self.by_type = {kind: Counter() for kind in ('limit', 'ioc')}
        self.orders = {}
        self.inventory = 0
        self.inventory_us = Counter({str(x): 0 for x in (80, 90, 100)})
        self.last_us = 0
        self.strategy = strategy
        context = strategy._ctx
        self.now_us = context.now_us
        submit, cancel, modify = context.submit_order, context.cancel_order, context.modify_order
        private = strategy.on_private_order_update
        public = strategy.on_order_book_change

        def record(kind, payload):
            self.actions[kind] += 1
            self.action_hash.update(json_bytes([context.now_us(), kind, payload]))

        def on_submit(order):
            identifier = submit(order)
            record('submit', [identifier, order.model_dump(mode='json')])
            self.requested_lots += order.quantity
            kind = order.order_type.value
            self.orders[identifier] = (kind, 1 if order.side.value == 'B' else -1)
            self.by_type[kind]['orders'] += 1
            self.by_type[kind]['requested_lots'] += order.quantity
            return identifier

        def on_cancel(identifier):
            result = cancel(identifier)
            record('cancel', identifier)
            return result

        def on_modify(identifier, quantity):
            result = modify(identifier, quantity)
            record('modify', [identifier, quantity])
            return result

        def on_private(event):
            self.private_hash.update(json_bytes(event.model_dump(mode='json')))
            self.statuses[event.status.value] += 1
            self.accrue(event.timestamp_us)
            order = self.orders.get(event.order_id)
            if order is not None:
                kind, sign = order
                self.by_type[kind][event.status.value] += 1
                if kind == 'limit' and event.status.value == 'accepted':
                    self.first_accepted.setdefault(event.order_id, event.timestamp_us)
                    self.live_limits.setdefault(event.order_id, event.timestamp_us)
                if kind == 'limit' and event.status.value in ('filled', 'canceled'):
                    born = self.live_limits.pop(event.order_id, None)
                    if born is not None:
                        self.closed_limit_ages.append(event.timestamp_us - born)
                if event.filled_quantity:
                    self.by_type[kind]['fill_matches'] += 1
                    self.by_type[kind]['filled_lots'] += event.filled_quantity
                    self.inventory += sign * event.filled_quantity
                    if event.fill_price is None:
                        self.markouts[kind]['missing_price_lots'] += event.filled_quantity
                    else:
                        heappush(self.pending_markouts, (event.timestamp_us + 1_000_000, kind, sign,
                                                      event.fill_price, event.filled_quantity))
                if event.status.value in ('filled', 'canceled'):
                    del self.orders[event.order_id]
                elif event.status.value == 'rejected' and not event.remaining_quantity:
                    del self.orders[event.order_id]
            if event.filled_quantity:
                self.fill_matches += 1
                self.filled_lots += event.filled_quantity
            return private(event)

        def on_public(snapshot, trades):
            for trade in trades:
                roles = []
                if trade.maker_owner == 'user':
                    roles.append(('maker', 1 if trade.book_side == 'bid' else -1))
                    born = self.first_accepted.get(trade.maker_order_id)
                    if born is None or born > trade.timestamp_us:
                        self.residence['maker_missing_origin_lots'] += trade.quantity
                    else:
                        age = trade.timestamp_us - born
                        self.maker_fill_ages.append(age)
                        self.residence['maker_age_lot_us'] += age * trade.quantity
                        self.residence['maker_age_lots'] += trade.quantity
                if trade.taker_owner == 'user':
                    roles.append(('taker', -1 if trade.book_side == 'bid' else 1))
                for role, sign in roles:
                    self.liquidity_lots += trade.quantity
                    heappush(self.pending_markouts, (trade.timestamp_us + 1_000_000, role, sign,
                                                     trade.price, trade.quantity))
            # Strictly beyond an endpoint includes every same-timestamp book update.
            while self.pending_markouts and self.pending_markouts[0][0] < snapshot.timestamp_us:
                _, kind, sign, price, quantity = heappop(self.pending_markouts)
                stats = self.markouts[kind]
                if self.last_market_mid is None:
                    stats['missing_mid_lots'] += quantity
                else:
                    markout = sign * (self.last_market_mid - price)
                    stats['events'] += 1
                    stats['lots'] += quantity
                    stats['event_sum_ticks'] += markout
                    stats['lot_sum_tick_lots'] += markout * quantity
            bid = next((o.price for o in snapshot.bids if o.owner == 'market'), None)
            ask = next((o.price for o in snapshot.asks if o.owner == 'market'), None)
            if bid is not None and ask is not None and ask > bid:
                self.last_market_mid = (bid + ask) * .5
            return public(snapshot, trades)

        strategy.on_order_book_change = on_public
        context.submit_order, context.cancel_order, context.modify_order = on_submit, on_cancel, on_modify
        strategy.on_private_order_update = on_private

    def accrue(self, now):
        for threshold in (80, 90, 100):
            if abs(self.inventory) >= threshold:
                self.inventory_us[str(threshold)] += now - self.last_us
        self.last_us = now

    def result(self):
        self.accrue(self.now_us())
        summaries = {
                    kind: {**dict(stats), 'events': stats['events'], 'lots': stats['lots'],
                        'event_sum_ticks': stats['event_sum_ticks'], 'lot_sum_tick_lots': stats['lot_sum_tick_lots'],
                        'missing_price_lots': stats['missing_price_lots'], 'missing_mid_lots': stats['missing_mid_lots'],
                        'event_weighted_ticks': stats['event_sum_ticks'] / stats['events'] if stats['events'] else None,
                        'volume_weighted_ticks': stats['lot_sum_tick_lots'] / stats['lots'] if stats['lots'] else None,
                        'unmatured_events': sum(row[1] == kind for row in self.pending_markouts),
                        'unmatured_lots': sum(row[4] for row in self.pending_markouts if row[1] == kind)}
                    for kind, stats in self.markouts.items()}
        residence = {**dict(self.residence),
            'completed_limit_orders': len(self.closed_limit_ages),
            'completed_limit_mean_us': float(np.mean(self.closed_limit_ages)) if self.closed_limit_ages else None,
            'completed_limit_p95_us': float(np.quantile(self.closed_limit_ages, .95)) if self.closed_limit_ages else None,
            'censored_limit_orders': len(self.live_limits),
            'censored_elapsed_us': sum(self.now_us() - born for born in self.live_limits.values()),
            'maker_fill_matches_with_age': len(self.maker_fill_ages),
            'maker_fill_age_median_us': float(np.median(self.maker_fill_ages)) if self.maker_fill_ages else None,
            'maker_fill_age_p95_us': float(np.quantile(self.maker_fill_ages, .95)) if self.maker_fill_ages else None,
            'maker_fill_age_volume_weighted_us': self.residence['maker_age_lot_us'] / self.residence['maker_age_lots'] if self.residence['maker_age_lots'] else None,
            'maker_missing_origin_lots': self.residence['maker_missing_origin_lots']}
        return {'schema_version': 4,
                'fill_markout_1s': {kind: summaries[kind] for kind in ('limit', 'ioc')},
                'liquidity_markout_1s': {kind: summaries[kind] for kind in ('maker', 'taker')},
                'liquidity_unobserved_lots': max(0, self.filled_lots - self.liquidity_lots),
                'private_minus_public_lots': self.filled_lots - self.liquidity_lots,
                'queue_residence': residence, 'actions': dict(self.actions),
                'by_order_type': {kind: {**dict(counts),
                    'fill_ratio_lots': counts['filled_lots'] / counts['requested_lots']
                    if counts['requested_lots'] else None} for kind, counts in self.by_type.items()},
                'inventory_time_ge_us': dict(self.inventory_us),
                'strategy_stats': self.strategy.stats() if callable(getattr(self.strategy, 'stats', None)) else None,
                'private_statuses': dict(self.statuses), 'requested_lots': self.requested_lots,
                'fill_matches': self.fill_matches, 'filled_lots': self.filled_lots,
                'actions_sha256': self.action_hash.hexdigest(),
                'private_sha256': self.private_hash.hexdigest(),
                'definitions': {
                    'fill_markout_1s': 'side*(last valid market-only public mid at fill_time+1s - actual fill_price), matured strictly after endpoint including all same-timestamp rows; net of spread already, no extra half-tick deduction; EOF incomplete excluded. LIMIT is not a passive-liquidity claim.',
                    'liquidity_markout_1s': 'Actual public Trade maker_owner/taker_owner roles; alternative view of the same fills, do not sum with submission types. EOF private fills lacking another public callback are counted as liquidity-unobserved.',
                    'queue_residence': 'First LIMIT acceptance to terminal private fill/cancel, with live EOF orders censored; modify keeps origin. Maker fill ages use concrete maker ID. Residence at order price, not continuous market touch. Includes actual native EOF drain for lifecycle times; no future market labels.',
                    'by_order_type': 'LIMIT/IOC submission types, not maker/taker liquidity roles; ratio includes rejected requested lots.',
                    'inventory_time_ge_us': 'Exact private-fill inventory duration through engine end, inclusive thresholds; fresh zero account.',
                    'strategy_stats': 'Existing strategy stats at fold end; unavailable when no stats method.',
                    'actions': 'Calls successfully returned by the engine context, including later rejects.',
                    'requested_lots': 'Sum of submit quantities across LIMIT and IOC; modify is not a new request.',
                    'fill_matches': 'Private events with nonzero per-match filled_quantity; not unique order IDs.',
                    'filled_lots': 'Sum of private per-match filled_quantity across LIMIT and IOC.',
                    'digests': 'Ordered concatenation of store.json_bytes records; actions include send time and returned ID.',
                    'unavailable': ['queue_ahead_behind', 'race_fills', 'forecast', 'callback_latency', 'pending_cancel_lots', 'captured_spread']}}
