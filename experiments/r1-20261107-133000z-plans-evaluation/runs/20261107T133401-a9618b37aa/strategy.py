# LOCAL MEASUREMENT SNAPSHOT; activation_us=8661
"""Alpha-off one-lot maker. Private fills are the only accounting source."""
from simulator.models import OrderRequest, OrderStatus, OrderType, Side
from simulator.strategy import BaseStrategy
ACTIVE_START_US = 0
QI_ENABLED = True
TAU_OFF = -0.45779334500875657
TAU_ADD = -0.12849162011173185

class QIMaker(BaseStrategy):

    def __init__(self):
        super().__init__()
        self.hard_cap = 90
        self.soft_cap = 25
        self.quantity = 1
        self.inventory = 0
        self.cash = 0
        self.orders = {}

    def on_warmup(self, snapshot, trades):
        pass

    def reserved(self, side):
        return sum((r['remaining'] for r in self.orders.values() if r['side'] == side))

    def capacity(self, side):
        sign = 1 if side == Side.BUY else -1
        return max(0, self.hard_cap - sign * self.inventory - self.reserved(side))

    def _allowed(self, side):
        sign = 1 if side == Side.BUY else -1
        return not self.soft_cap or sign * self.inventory < self.soft_cap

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
        if snapshot.timestamp_us < ACTIVE_START_US:
            return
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
        qi = (bid_qty - ask_qty) / (bid_qty + ask_qty) if valid else None
        for side, price, sign in ((Side.BUY, bid, 1), (Side.SELL, ask, -1)):
            target = price if valid and self._allowed(side) else None
            if target is not None and QI_ENABLED:
                quality = sign * qi
                existing = any((r['side'] == side for r in self.orders.values()))
                if quality < TAU_OFF or (not existing and quality < TAU_ADD):
                    target = None
            self._reconcile(side, target)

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
        if self.now_us() < 8661:
            return self.on_warmup(snapshot, trades)
        return self._measurement_active_callback(snapshot, trades)

    def send_order(self, order):
        if self.now_us() < 8661:
            raise RuntimeError('Order attempted during warmup')
        return super().send_order(order)

    def cancel_order(self, order_id):
        if self.now_us() < 8661:
            raise RuntimeError('Cancel attempted during warmup')
        return super().cancel_order(order_id)

    def modify_order(self, order_id, new_quantity):
        if self.now_us() < 8661:
            raise RuntimeError('Modify attempted during warmup')
        return super().modify_order(order_id, new_quantity)
