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
        context = strategy._ctx
        submit, cancel, modify = context.submit_order, context.cancel_order, context.modify_order
        private = strategy.on_private_order_update

        def record(kind, payload):
            self.actions[kind] += 1
            self.action_hash.update(json_bytes([context.now_us(), kind, payload]))

        def on_submit(order):
            identifier = submit(order)
            record('submit', [identifier, order.model_dump(mode='json')])
            self.requested_lots += order.quantity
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
            if event.filled_quantity:
                self.fill_matches += 1
                self.filled_lots += event.filled_quantity
            return private(event)

        context.submit_order, context.cancel_order, context.modify_order = on_submit, on_cancel, on_modify
        strategy.on_private_order_update = on_private

    def result(self):
        return {'schema_version': 1, 'actions': dict(self.actions),
                'private_statuses': dict(self.statuses), 'requested_lots': self.requested_lots,
                'fill_matches': self.fill_matches, 'filled_lots': self.filled_lots,
                'actions_sha256': self.action_hash.hexdigest(),
                'private_sha256': self.private_hash.hexdigest(),
                'definitions': {
                    'actions': 'Calls successfully returned by the engine context, including later rejects.',
                    'requested_lots': 'Sum of submit quantities across LIMIT and IOC; modify is not a new request.',
                    'fill_matches': 'Private events with nonzero per-match filled_quantity; not unique order IDs.',
                    'filled_lots': 'Sum of private per-match filled_quantity across LIMIT and IOC.',
                    'digests': 'Ordered concatenation of store.json_bytes records; actions include send time and returned ID.',
                    'unavailable': ['markout', 'queue', 'race_fills', 'forecast', 'callback_latency', 'ioc_fill_rate']}}
