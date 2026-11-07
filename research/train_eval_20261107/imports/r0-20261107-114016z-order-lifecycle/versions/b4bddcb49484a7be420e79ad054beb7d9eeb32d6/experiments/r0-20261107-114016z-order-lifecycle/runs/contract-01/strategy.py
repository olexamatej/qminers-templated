"""Technical lifecycle reference; no measured economic edge.

One standalone BaseStrategy subclass. The engine delivers each private match
once, in order, synchronously. Equal timestamp/price/size matches are distinct;
this ledger deliberately does not deduplicate them by their values.
"""
from simulator.models import OrderRequest, OrderStatus, OrderType, Side
from simulator.strategy import BaseStrategy


class LifecycleStrategy(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.hard_cap = 90
        self.max_active_orders = 16
        self.active_orders = {}
        self.inventory = 0
        self.cash = 0
        # Activatable technical policy: one passive slot per side, optional IOC.
        self.passive_enabled = True
        self.ioc_enabled = False
        self.order_quantity = 1
        self.ioc_cooldown_us = 10000
        self.last_ioc_us = -10000

    def reserved(self, side):
        return sum(r['remaining'] for r in self.active_orders.values() if r['side'] == side)

    def capacity_for_new(self, side):
        signed_inventory = self.inventory if side == Side.BUY else -self.inventory
        return max(0, self.hard_cap - signed_inventory - self.reserved(side))

    def max_total_remaining_for_existing(self, order_id):
        rec = self.active_orders.get(order_id)
        if rec is None:
            return 0
        return rec['remaining'] + self.capacity_for_new(rec['side'])

    def send_reserved(self, side, price, quantity, order_type):
        """Clip a new order to room; reserve before any subsequent sizing."""
        if len(self.active_orders) >= self.max_active_orders:
            return None
        quantity = min(quantity, self.capacity_for_new(side))
        if quantity <= 0:
            return None
        request = OrderRequest(side=side, price=price, quantity=quantity, order_type=order_type)
        order_id = self.send_order(request)
        self.active_orders[order_id] = {
            'side': side, 'order_type': order_type, 'price': price,
            'remaining': quantity, 'accepted': False, 'pending_action': None,
            'modify_target': None, 'created_us': self.now_us(),
            'accepted_us': None, 'last_private_us': None, 'action_us': None,
            'queue_ahead': None,
        }
        return order_id

    def cancel_live(self, order_id):
        rec = self.active_orders.get(order_id)
        if (rec is None or not rec['accepted'] or rec['pending_action'] is not None
                or rec['order_type'] != OrderType.LIMIT):
            return False
        self.cancel_order(order_id)
        rec['pending_action'] = 'cancel'
        rec['action_us'] = self.now_us()
        return True

    def reduce_live(self, order_id, new_quantity):
        rec = self.active_orders.get(order_id)
        if (rec is None or not rec['accepted'] or rec['pending_action'] is not None
                or rec['order_type'] != OrderType.LIMIT):
            return False
        if new_quantity <= 0:
            return self.cancel_live(order_id)
        if new_quantity >= rec['remaining']:
            return False
        self.modify_order(order_id, new_quantity)
        rec['pending_action'] = 'modify'
        rec['modify_target'] = new_quantity
        rec['action_us'] = self.now_us()
        # Reserve the old residual until MODIFIED, including during partial fills.
        return True

    def on_private_order_update(self, event):
        rec = self.active_orders.get(event.order_id)
        if rec is None:
            # Late failed cancel after terminal fill must not resurrect the ID.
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
            # A pending modify may now have a target >= residual. Wait for its
            # rejection, preserve the residual, then allow another action.
            if status == OrderStatus.FILLED:
                del self.active_orders[event.order_id]
        elif status == OrderStatus.CANCELED:
            # remaining_quantity is the canceled residual, not live exposure.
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
                # Only one action is allowed per ID; failed action != failed send.
                rec['pending_action'] = None
                rec['modify_target'] = None
                rec['action_us'] = None

    def observe_queue(self, snapshot):
        for rec in self.active_orders.values():
            rec['queue_ahead'] = None
        # Bound the per-order state, and walk the visible feed only once.
        ahead = {}
        for orders in (snapshot.bids, snapshot.asks):
            for order in orders:
                key = (order.side, order.price)
                rec = self.active_orders.get(order.order_id)
                if rec is not None:
                    rec['queue_ahead'] = ahead.get(key, 0)
                ahead[key] = ahead.get(key, 0) + order.quantity

    def on_order_book_change(self, snapshot, trades):
        self.observe_queue(snapshot)
        bids = [o for o in snapshot.bids if o.owner == 'market']
        asks = [o for o in snapshot.asks if o.owner == 'market']
        if not bids or not asks:
            for order_id in list(self.active_orders):
                self.cancel_live(order_id)
            return
        if self.passive_enabled:
            for side, price in ((Side.BUY, bids[0].price), (Side.SELL, asks[0].price)):
                existing = [oid for oid, r in self.active_orders.items()
                            if r['side'] == side and r['order_type'] == OrderType.LIMIT]
                if not existing:
                    self.send_reserved(side, price, self.order_quantity, OrderType.LIMIT)
                else:
                    for order_id in existing:
                        if self.active_orders[order_id]['price'] != price:
                            self.cancel_live(order_id)
        if self.ioc_enabled and self.now_us() - self.last_ioc_us >= self.ioc_cooldown_us:
            if not any(r['order_type'] == OrderType.IOC for r in self.active_orders.values()):
                side = Side.SELL if self.inventory > 0 else Side.BUY
                price = bids[0].price if side == Side.SELL else asks[0].price
                if self.send_reserved(side, price, self.order_quantity, OrderType.IOC) is not None:
                    self.last_ioc_us = self.now_us()
