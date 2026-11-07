# LOCAL MEASUREMENT SNAPSHOT; activation_us=8661
"""Provisional inventory price maker; no economic promotion or EOF knowledge."""
import math
from simulator.models import OrderRequest, OrderStatus, OrderType, Side
from simulator.strategy import BaseStrategy

class QASMaker(BaseStrategy):

    def __init__(self):
        super().__init__()
        self.hard_cap = 90
        self.soft_limit = 25
        self.order_quantity = 1
        self.max_active_orders = 2
        self.active_orders = {}
        self.inventory = 0
        self.cash = 0
        self.risk_ioc_enabled = False
        self.volatility_widening = False
        self.queue_toxicity = False
        self.speculative_ioc = False
        self.skew_k1 = 0.025
        self.skew_k2 = 0.12
        self.hysteresis = 0.3
        self.alpha_weight = 0.65
        self.last_signal = 0.0

    def reserved(self, side):
        return sum((r['remaining'] for r in self.active_orders.values() if r['side'] == side))

    def capacity_for_new(self, side):
        signed_inventory = self.inventory if side == Side.BUY else -self.inventory
        return max(0, self.hard_cap - signed_inventory - self.reserved(side))

    def max_total_remaining_for_existing(self, order_id):
        rec = self.active_orders.get(order_id)
        if rec is None:
            return 0
        sign = 1 if rec['side'] == Side.BUY else -1
        return max(0, self.hard_cap - sign * self.inventory - self.reserved(rec['side']) + rec['remaining'])

    def send_reserved(self, side, price, quantity, order_type):
        """Clip a new order to room; reserve before any subsequent sizing."""
        if len(self.active_orders) >= self.max_active_orders:
            return None
        if not 0 < self.hard_cap <= 100:
            raise ValueError('hard_cap must be in (0,100]')
        if not 0 < self.soft_limit < self.hard_cap:
            raise ValueError('require soft < hard_cap')
        if self.risk_ioc_enabled and (not self.soft_limit < self.panic_limit < self.hard_cap):
            raise ValueError('IOC requires soft < panic < hard_cap')
        quantity = int(min(quantity, self.capacity_for_new(side)))
        if quantity <= 0:
            return None
        request = OrderRequest(side=side, price=price, quantity=quantity, order_type=order_type)
        order_id = self.send_order(request)
        self.active_orders[order_id] = {'side': side, 'order_type': order_type, 'price': price, 'remaining': quantity, 'accepted': False, 'pending_action': None, 'modify_target': None, 'created_us': self.now_us(), 'accepted_us': None, 'last_private_us': None, 'action_us': None, 'queue_ahead': None}
        return order_id

    def cancel_live(self, order_id):
        rec = self.active_orders.get(order_id)
        if rec is None or not rec['accepted'] or rec['pending_action'] is not None or (rec['order_type'] != OrderType.LIMIT):
            return False
        self.cancel_order(order_id)
        rec['pending_action'] = 'cancel'
        rec['action_us'] = self.now_us()
        return True

    def reduce_live(self, order_id, new_quantity):
        rec = self.active_orders.get(order_id)
        if rec is None or not rec['accepted'] or rec['pending_action'] is not None or (rec['order_type'] != OrderType.LIMIT):
            return False
        if new_quantity <= 0:
            return self.cancel_live(order_id)
        if new_quantity >= rec['remaining']:
            return False
        self.modify_order(order_id, new_quantity)
        rec['pending_action'] = 'modify'
        rec['modify_target'] = new_quantity
        rec['action_us'] = self.now_us()
        return True

    def on_private_order_update(self, event):
        rec = self.active_orders.get(event.order_id)
        if rec is None:
            return
        rec['last_private_us'] = event.timestamp_us
        status = event.status
        if status == OrderStatus.ACCEPTED:
            rec['accepted'] = True
            rec['accepted_us'] = event.timestamp_us
            rec['remaining'] = event.remaining_quantity
        elif status in (OrderStatus.PARTIALLY_FILLED, OrderStatus.FILLED):
            sign = 1 if rec['side'] == Side.BUY else -1
            self.inventory += sign * event.filled_quantity
            self.cash -= sign * event.filled_quantity * event.fill_price
            rec['remaining'] = event.remaining_quantity
            if status == OrderStatus.FILLED:
                del self.active_orders[event.order_id]
        elif status == OrderStatus.CANCELED:
            del self.active_orders[event.order_id]
        elif status == OrderStatus.MODIFIED:
            rec['remaining'] = event.remaining_quantity
            rec['pending_action'] = None
            rec['modify_target'] = None
            rec['action_us'] = None
        elif status == OrderStatus.REJECTED:
            if not rec['accepted']:
                del self.active_orders[event.order_id]
            else:
                rec['pending_action'] = None
                rec['modify_target'] = None
                rec['action_us'] = None

    def observe_queue(self, snapshot):
        for rec in self.active_orders.values():
            rec['queue_ahead'] = None
        ahead = {}
        for orders in (snapshot.bids, snapshot.asks):
            for order in orders:
                key = (order.side, order.price)
                rec = self.active_orders.get(order.order_id)
                if rec is not None:
                    rec['queue_ahead'] = ahead.get(key, 0)
                ahead[key] = ahead.get(key, 0) + order.quantity

    def on_warmup(self, snapshot, trades):
        pass

    def alpha(self, snapshot, trades, bid, ask, bq, aq):
        return max(-2.5, min(2.5, self.alpha_weight * (ask - bid) * (bq - aq) / (bq + aq) / 2))

    def _measurement_active_callback(self, snapshot, trades):
        if self.volatility_widening or self.queue_toxicity or self.risk_ioc_enabled or self.speculative_ioc:
            raise ValueError('Optional mechanisms require separate experiments; disabled here')
        self.observe_queue(snapshot)
        bids = [o for o in snapshot.bids if o.owner == 'market']
        asks = [o for o in snapshot.asks if o.owner == 'market']
        if not bids or not asks or bids[0].price >= asks[0].price:
            for oid in list(self.active_orders):
                self.cancel_live(oid)
            return
        bid, ask = (bids[0].price, asks[0].price)
        bq = sum((o.quantity for o in bids if o.price == bid))
        aq = sum((o.quantity for o in asks if o.price == ask))
        self.last_signal = self.alpha(snapshot, trades, bid, ask, bq, aq)
        magnitude = abs(self.inventory)
        skew = self.skew_k1 * min(magnitude, self.soft_limit)
        skew += self.skew_k2 * max(0, magnitude - self.soft_limit)
        shift = self.last_signal - (skew if self.inventory >= 0 else -skew)
        for side, raw in ((Side.BUY, bid + shift), (Side.SELL, ask + shift)):
            records = [(oid, r) for oid, r in self.active_orders.items() if r['side'] == side]
            target = max(1, min(ask - 1, math.floor(raw))) if side == Side.BUY else max(bid + 1, math.ceil(raw))
            if not records:
                self.send_reserved(side, target, self.order_quantity, OrderType.LIMIT)
            for oid, rec in records:
                passive = rec['price'] < ask if side == Side.BUY else rec['price'] > bid
                keep = abs(raw - rec['price']) <= 1 + self.hysteresis
                desired = min(self.order_quantity, self.max_total_remaining_for_existing(oid))
                if not passive or not keep or desired <= 0:
                    self.cancel_live(oid)
                elif desired < rec['remaining']:
                    self.reduce_live(oid, desired)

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
