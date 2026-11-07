"""Plan 06 research snapshot. No measured economic contribution; unvalidated QI gate.

One active/pending LIMIT per side. Flags are frozen into each measured snapshot.
Queue quantities describe the last public observation, never intra-sweep truth.
"""
from simulator.models import OrderRequest, OrderStatus, OrderType, Side
from simulator.strategy import BaseStrategy


def queue_positions(orders, own_ids):
    """Linear scan; same-price market ahead/behind and total (including user) ahead."""
    totals = {}
    for order in orders:
        if order.owner == 'market':
            totals[order.price] = totals.get(order.price, 0) + order.quantity
    market_seen, all_seen, result = {}, {}, {}
    for order in orders:
        price = order.price
        ahead = market_seen.get(price, 0)
        if order.order_id in own_ids and order.owner == 'user':
            result[order.order_id] = {
                'market_ahead': ahead,
                'market_behind': totals.get(price, 0) - ahead,
                'total_ahead': all_seen.get(price, 0),
            }
        if order.owner == 'market':
            market_seen[price] = ahead + order.quantity
        all_seen[price] = all_seen.get(price, 0) + order.quantity
    return result


def market_top(orders):
    """The market-only top within the already truncated public feed."""
    price, quantity = None, 0
    for order in orders:
        if order.owner != 'market':
            continue
        if price is None:
            price = order.price
        if order.price == price:
            quantity += order.quantity
    return price, quantity


class QueueMaker(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.hard_limit = 90
        self.quote_size = 1
        self.persistence = True
        # Price-target hysteresis: abs(target - resting) > 0.5 + h.
        self.price_hysteresis = 1.0
        self.signal_enabled = True
        self.queue_policy = 'gemini'  # blind / deep / gemini
        # Gate hysteresis, distinct from price-target hysteresis above.
        self.gate_hysteresis = True
        self.add_adverse = 0.2
        self.cancel_adverse = 0.6
        self.deep_front_cancel = 0.8
        self.gemini_front_cancel = 0.4
        self.front_fraction = 0.2
        self.use_modify = True
        self.trading_start_us = 0  # freeze window start in a measured snapshot
        self.inventory, self.cash = 0, 0
        self.orders = {}
        self.stats = {name: 0 for name in (
            'sends', 'cancel_requests', 'cancel_confirmations', 'cancel_failures',
            'modify_requests', 'modify_confirmations', 'modify_failures',
            'send_rejections', 'fill_matches',
            'queue_observations', 'unknown_observations')}

    def reserved(self, side):
        return sum(r['remaining'] for r in self.orders.values() if r['side'] == side)

    def capacity(self, side):
        signed_inventory = self.inventory if side == Side.BUY else -self.inventory
        return max(0, self.hard_limit - signed_inventory - self.reserved(side))

    def submit(self, side, price, quantity):
        quantity = min(quantity, self.capacity(side))
        if quantity <= 0:
            return None
        # Also prevent an offline caller from creating multiple same-side quotes.
        if any(r['side'] == side for r in self.orders.values()):
            return None
        oid = self.send_order(OrderRequest(side=side, price=price, quantity=quantity,
                                           order_type=OrderType.LIMIT))
        self.orders[oid] = {
            'side': side, 'price': price, 'remaining': quantity,
            'sent_us': self.now_us(), 'accepted_us': None, 'pending': None,
            'queue': None, 'queue_us': None, 'entry_queue': None,
            'entry_observed_us': None,
        }
        self.stats['sends'] += 1
        return oid

    def observe(self, snapshot):
        positions = queue_positions(snapshot.bids, self.orders)
        positions.update(queue_positions(snapshot.asks, self.orders))
        for oid, rec in self.orders.items():
            rec['queue'] = positions.get(oid) if rec['accepted_us'] is not None else None
            rec['queue_us'] = snapshot.timestamp_us if rec['queue'] is not None else None
            known = rec['queue'] is not None
            self.stats['queue_observations' if known else 'unknown_observations'] += 1
            if known and rec['entry_observed_us'] is None:
                rec['entry_queue'] = rec['queue'].copy()
                rec['entry_observed_us'] = snapshot.timestamp_us

    def is_front(self, rec):
        q = rec['queue']
        if q is None:
            return False
        # Dimensionless share of visible market volume at this price; no raw 25-lot rule.
        depth = q['market_ahead'] + q['market_behind']
        return depth == 0 or q['market_ahead'] / depth <= self.front_fraction

    def toxic(self, rec, adverse):
        if not self.signal_enabled:
            return False
        threshold = self.cancel_adverse if self.gate_hysteresis else self.add_adverse
        if self.is_front(rec):
            if self.queue_policy == 'deep':
                threshold = max(threshold, self.deep_front_cancel)
            elif self.queue_policy == 'gemini':
                threshold = min(threshold, self.gemini_front_cancel)
        # Unknown falls back to blind; never treated as front.
        return adverse > threshold

    def request_cancel(self, oid):
        rec = self.orders[oid]
        if rec['accepted_us'] is not None and rec['pending'] is None:
            self.cancel_order(oid)
            rec['pending'] = 'cancel'
            self.stats['cancel_requests'] += 1

    def reconcile(self, side, target, opposite, desired, adverse=0.0):
        matches = [(oid, rec) for oid, rec in self.orders.items() if rec['side'] == side]
        if matches:
            oid, rec = matches[0]
            if rec['accepted_us'] is None or rec['pending'] is not None:
                return
            sign = 1 if side == Side.BUY else -1
            # Existing quote capacity excludes its own reservation, but includes other lots.
            unsafe = sign * self.inventory + self.reserved(side) > self.hard_limit
            crosses = opposite is not None and sign * (rec['price'] - opposite) >= 0
            stale = target is not None and abs(target - rec['price']) > (
                0.5 + (self.price_hysteresis if self.persistence else 0.0))
            if unsafe or crosses or desired <= 0 or target is None or self.toxic(rec, adverse) or stale:
                self.request_cancel(oid)
            elif 0 < desired < rec['remaining']:
                if self.use_modify:
                    self.modify_order(oid, desired)
                    rec['pending'] = 'modify'
                    self.stats['modify_requests'] += 1
                else:
                    self.request_cancel(oid)
            return
        if target is not None and desired > 0 and (not self.signal_enabled or adverse <= self.add_adverse):
            sign = 1 if side == Side.BUY else -1
            if opposite is None or sign * (target - opposite) < 0:
                self.submit(side, target, desired)

    def on_warmup(self, snapshot, trades):
        """Plan-01 prefix contract: observe causally without sending orders."""
        self.observe(snapshot)

    def on_order_book_change(self, snapshot, trades):
        self.observe(snapshot)
        if snapshot.timestamp_us < self.trading_start_us:
            return
        bid, bq = market_top(snapshot.bids)
        ask, aq = market_top(snapshot.asks)
        # Fail closed when either external side is hidden/empty or crossed.
        valid = bid is not None and ask is not None and bid < ask
        qi = (bq - aq) / (bq + aq) if valid else 0.0
        # Risk/cross checks use the full visible top, including our own orders.
        full_bid = snapshot.bids[0].price if snapshot.bids else None
        full_ask = snapshot.asks[0].price if snapshot.asks else None
        self.reconcile(Side.BUY, bid if valid else None, full_ask,
                       self.quote_size if valid else 0, -qi)
        self.reconcile(Side.SELL, ask if valid else None, full_bid,
                       self.quote_size if valid else 0, qi)

    def on_private_order_update(self, event):
        rec = self.orders.get(event.order_id)
        if rec is None:
            # Late rejected cancel after full fill is terminal noise, never resurrect it.
            if event.status == OrderStatus.REJECTED:
                self.stats['cancel_failures'] += 1
            return
        status = event.status
        if status == OrderStatus.ACCEPTED:
            rec['accepted_us'] = event.timestamp_us
            rec['remaining'] = event.remaining_quantity
        elif status in (OrderStatus.PARTIALLY_FILLED, OrderStatus.FILLED):
            sign = 1 if rec['side'] == Side.BUY else -1
            self.inventory += sign * event.filled_quantity
            self.cash -= sign * event.filled_quantity * event.fill_price
            rec['remaining'] = event.remaining_quantity
            self.stats['fill_matches'] += 1
            if status == OrderStatus.FILLED:
                del self.orders[event.order_id]
        elif status == OrderStatus.CANCELED:
            self.stats['cancel_confirmations'] += 1
            del self.orders[event.order_id]
        elif status == OrderStatus.MODIFIED:
            rec['remaining'] = event.remaining_quantity
            rec['pending'] = None
            self.stats['modify_confirmations'] += 1
        elif status == OrderStatus.REJECTED:
            if rec['accepted_us'] is None:
                self.stats['send_rejections'] += 1
                del self.orders[event.order_id]
            else:
                action = rec['pending']
                if action in ('cancel', 'modify'):
                    self.stats[action + '_failures'] += 1
                # A failed action leaves the residual live. Preserve fill-updated quantity.
                rec['pending'] = None
