# LOCAL MEASUREMENT SNAPSHOT; activation_us=3449948819
"""Bounded causal signals; source is embedded verbatim in standalone strategies."""
import math

def market_top(orders):
    price = None
    quantity = 0
    for order in orders:
        if order.owner != 'market':
            continue
        if price is None:
            price = order.price
        if order.price != price:
            break
        quantity += order.quantity
    return (price, quantity) if price is not None else None

class FlowFeature:

    def __init__(self, mode='ofi', tau_us=250000):
        self.mode = mode
        self.tau_us = tau_us
        self.last_us = None
        self.previous = None
        self.total = 0.0
        self.depth = None
        self.value = 0.0
        self.impulse = 0.0

    def update(self, snapshot, trades):
        now = snapshot.timestamp_us
        dt = 0 if self.last_us is None else max(0, now - self.last_us)
        decay = math.exp(-dt / self.tau_us)
        self.last_us = now
        self.total *= decay
        bid, ask = (market_top(snapshot.bids), market_top(snapshot.asks))
        self.impulse = 0.0
        if self.mode == 'trade':
            for trade in trades:
                if trade.maker_owner == 'market' and trade.taker_owner == 'market':
                    self.impulse += trade.quantity if trade.book_side == 'ask' else -trade.quantity
        if bid is None or ask is None:
            self.previous = None
            self.total += self.impulse
            self.value = 0.0
            return self.value
        b, B = bid
        a, A = ask
        if self.mode == 'ofi' and self.previous is not None:
            b0, B0, a0, A0 = self.previous
            eb = B if b > b0 else -B0 if b < b0 else B - B0
            ea = A0 if a > a0 else -A if a < a0 else A0 - A
            self.impulse = eb + ea
        self.previous = (b, B, a, A)
        mean_depth = (B + A) / 2
        self.depth = mean_depth if self.depth is None else decay * self.depth + (1 - decay) * mean_depth
        self.total += self.impulse
        self.value = max(-10.0, min(10.0, self.total / max(1e-09, self.depth)))
        return self.value
'Alpha-off one-lot maker. Private fills are the only accounting source.'
from simulator.models import OrderRequest, OrderStatus, OrderType, Side
from simulator.strategy import BaseStrategy

class PassiveMaker(BaseStrategy):

    def __init__(self):
        super().__init__()
        self.hard_cap = 90
        self.soft_cap = 25
        self.quantity = 1
        self.inventory = 0
        self.cash = 0
        self.orders = {}
        self.feature = FlowFeature('trade', 250000)
        self.alpha_enabled = False
        self.enter_threshold = 0.05910516803673632
        self.exit_threshold = 0.019842861019152336

    def on_warmup(self, snapshot, trades):
        self.feature.update(snapshot, trades)

    def reserved(self, side):
        return sum((r['remaining'] for r in self.orders.values() if r['side'] == side))

    def capacity(self, side):
        sign = 1 if side == Side.BUY else -1
        return max(0, self.hard_cap - sign * self.inventory - self.reserved(side))

    def _allowed(self, side):
        sign = 1 if side == Side.BUY else -1
        if self.soft_cap and sign * self.inventory >= self.soft_cap:
            return False
        if not self.alpha_enabled:
            return True
        quality = sign * self.feature.value
        existing = any((r['side'] == side for r in self.orders.values()))
        return quality >= (-self.enter_threshold if existing else -self.exit_threshold)

    def _cancel(self, order_id, record):
        if record['accepted'] and (not record['cancel_pending']):
            self.cancel_order(order_id)
            record['cancel_pending'] = True

    def _reconcile(self, side, price):
        existing = [(oid, r) for oid, r in self.orders.items() if r['side'] == side]
        for oid, record in existing:
            if price is None or record['price'] != price:
                self._cancel(oid, record)
        if existing or price is None:
            return
        qty = min(self.quantity, self.capacity(side))
        if qty <= 0:
            return
        oid = self.send_order(OrderRequest(side=side, price=price, quantity=qty, order_type=OrderType.LIMIT))
        self.orders[oid] = dict(side=side, price=price, remaining=qty, accepted=False, cancel_pending=False)

    def _measurement_active_callback(self, snapshot, trades):
        self.feature.update(snapshot, trades)
        bid = ask = None
        bid_qty = ask_qty = 0
        for order in snapshot.bids:
            if order.owner == 'market':
                if bid is None:
                    bid = order.price
                if order.price == bid:
                    bid_qty += order.quantity
        for order in snapshot.asks:
            if order.owner == 'market':
                if ask is None:
                    ask = order.price
                if order.price == ask:
                    ask_qty += order.quantity
        valid = bid is not None and ask is not None and (bid < ask) and (bid_qty > 0) and (ask_qty > 0)
        self._reconcile(Side.BUY, bid if valid and self._allowed(Side.BUY) else None)
        self._reconcile(Side.SELL, ask if valid and self._allowed(Side.SELL) else None)

    def on_private_order_update(self, event):
        record = self.orders.get(event.order_id)
        if record is None:
            return
        if event.status == OrderStatus.ACCEPTED:
            record['accepted'] = True
            record['remaining'] = event.remaining_quantity
        elif event.status in (OrderStatus.PARTIALLY_FILLED, OrderStatus.FILLED):
            sign = 1 if record['side'] == Side.BUY else -1
            self.inventory += sign * event.filled_quantity
            self.cash -= sign * event.filled_quantity * event.fill_price
            record['remaining'] = event.remaining_quantity
            if event.status == OrderStatus.FILLED:
                del self.orders[event.order_id]
        elif event.status == OrderStatus.CANCELED:
            del self.orders[event.order_id]
        elif event.status == OrderStatus.REJECTED:
            if not record['accepted']:
                del self.orders[event.order_id]
            else:
                record['cancel_pending'] = False

    def on_order_book_change(self, snapshot, trades):
        if self.now_us() < 3449948819:
            return self.on_warmup(snapshot, trades)
        return self._measurement_active_callback(snapshot, trades)

    def send_order(self, order):
        if self.now_us() < 3449948819:
            raise RuntimeError('Order attempted during warmup')
        return super().send_order(order)

    def cancel_order(self, order_id):
        if self.now_us() < 3449948819:
            raise RuntimeError('Cancel attempted during warmup')
        return super().cancel_order(order_id)

    def modify_order(self, order_id, new_quantity):
        if self.now_us() < 3449948819:
            raise RuntimeError('Modify attempted during warmup')
        return super().modify_order(order_id, new_quantity)
