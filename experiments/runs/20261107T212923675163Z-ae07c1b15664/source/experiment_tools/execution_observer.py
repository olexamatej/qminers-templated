"""Optional evaluator-side execution counts and ordered digests; no trading policy."""
from collections import Counter
import hashlib

from .store import json_bytes


class ExecutionObserver:
    def __init__(self, strategy):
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
                if event.filled_quantity:
                    self.by_type[kind]['fill_matches'] += 1
                    self.by_type[kind]['filled_lots'] += event.filled_quantity
                    self.inventory += sign * event.filled_quantity
                if event.status.value in ('filled', 'canceled'):
                    del self.orders[event.order_id]
                elif event.status.value == 'rejected' and not event.remaining_quantity:
                    del self.orders[event.order_id]
            if event.filled_quantity:
                self.fill_matches += 1
                self.filled_lots += event.filled_quantity
            return private(event)

        context.submit_order, context.cancel_order, context.modify_order = on_submit, on_cancel, on_modify
        strategy.on_private_order_update = on_private

    def accrue(self, now):
        for threshold in (80, 90, 100):
            if abs(self.inventory) >= threshold:
                self.inventory_us[str(threshold)] += now - self.last_us
        self.last_us = now

    def result(self):
        self.accrue(self.now_us())
        return {'schema_version': 2, 'actions': dict(self.actions),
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
                    'by_order_type': 'LIMIT/IOC submission types, not maker/taker liquidity roles; ratio includes rejected requested lots.',
                    'inventory_time_ge_us': 'Exact private-fill inventory duration through engine end, inclusive thresholds; fresh zero account.',
                    'strategy_stats': 'Existing strategy stats at fold end; unavailable when no stats method.',
                    'actions': 'Calls successfully returned by the engine context, including later rejects.',
                    'requested_lots': 'Sum of submit quantities across LIMIT and IOC; modify is not a new request.',
                    'fill_matches': 'Private events with nonzero per-match filled_quantity; not unique order IDs.',
                    'filled_lots': 'Sum of private per-match filled_quantity across LIMIT and IOC.',
                    'digests': 'Ordered concatenation of store.json_bytes records; actions include send time and returned ID.',
                    'unavailable': ['markout', 'queue', 'race_fills', 'forecast', 'callback_latency', 'pending_cancel_lots', 'captured_spread']}}
