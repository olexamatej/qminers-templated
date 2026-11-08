"""Technical lifecycle reference; no measured economic edge.

One standalone BaseStrategy subclass. The engine delivers each private match
once, in order, synchronously. Equal timestamp/price/size matches are distinct;
this ledger deliberately does not deduplicate them by their values.
"""
from simulator.models import OrderRequest, OrderStatus, OrderType, Side
from simulator.strategy import BaseStrategy


class InventoryMaker(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.hard_cap = 90
        self.max_active_orders = 16
        self.active_orders = {}
        self.inventory = 0
        self.cash = 0
        # Activatable technical policy: one passive slot per side, optional IOC.
        self.passive_enabled = True
        self.ioc_enabled = False  # Legacy technical IOC policy is never used.
        self.participation_enabled = False
        self.price_skew_enabled = False
        self.risk_ioc_enabled = False
        self.soft_limit = 50
        self.panic_limit = 75
        self.pending_skew_weight = 0.5
        self.skew_k1 = 0.01
        self.skew_k2 = 0.04
        self.ioc_quantity = 2
        self.ioc_max_spread = 4
        self.ioc_max_depth_ticks = 1
        self.ioc_max_cost_ticks = 2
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
        if not 0 < self.hard_cap <= 100:
            raise ValueError('hard_cap must be in (0,100]')
        if not 0 < self.soft_limit < self.hard_cap:
            raise ValueError('require soft < hard_cap')
        if self.risk_ioc_enabled and not self.soft_limit < self.panic_limit < self.hard_cap:
            raise ValueError('IOC requires soft < panic < hard_cap')
        quantity = int(min(quantity, self.capacity_for_new(side)))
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

    def on_warmup(self, snapshot, trades):
        # Validation harness reconstructs the prefix without trading.
        pass

    def quote_quantity(self, side, existing_id=None):
        signed = self.inventory if side == Side.BUY else -self.inventory
        desired = self.order_quantity
        if self.participation_enabled:
            desired = min(desired, max(0, self.soft_limit - signed))
        if self.risk_ioc_enabled and signed + self.reserved(side) >= self.panic_limit:
            desired = 0
        room = (self.capacity_for_new(side) if existing_id is None
                else self.max_total_remaining_for_existing(existing_id))
        return max(0, min(desired, room))

    def quote_prices(self, bid, ask):
        if not self.price_skew_enabled:
            return bid, ask
        # Pending exposure affects skew only, never the hard guards.
        effective = self.inventory + self.pending_skew_weight * (
            self.reserved(Side.BUY) - self.reserved(Side.SELL))
        magnitude = abs(effective)
        shift = self.skew_k1 * min(magnitude, self.soft_limit)
        shift += self.skew_k2 * max(0, magnitude - self.soft_limit)
        shift = round(shift) * (1 if effective >= 0 else -1)
        # Symmetric shift, clipped to strictly passive positive integer prices.
        return max(1, min(ask - 1, bid - shift)), max(bid + 1, ask - shift)

    def risk_valve(self, bids, asks):
        if not self.risk_ioc_enabled:
            return
        side = Side.SELL if self.inventory > 0 else Side.BUY
        adding = Side.BUY if self.inventory > 0 else Side.SELL
        if abs(self.inventory) + self.reserved(adding) < self.panic_limit:
            return
        # Cancels do not release capacity until private confirmation.
        for oid, rec in list(self.active_orders.items()):
            if rec['side'] == adding:
                self.cancel_live(oid)
        if not bids or not asks:
            return  # No forced flatten; hard reservations still apply.
        if any(r['order_type'] == OrderType.IOC for r in self.active_orders.values()):
            return  # An in-flight IOC blocks both directions, regardless of cooldown.
        if self.now_us() - self.last_ioc_us < self.ioc_cooldown_us:
            return
        spread = asks[0].price - bids[0].price
        if spread <= 0 or spread > self.ioc_max_spread:
            return
        quantity = min(self.ioc_quantity, self.capacity_for_new(side),
                       max(0, abs(self.inventory) - self.soft_limit - self.reserved(side)))
        if quantity <= 0:
            return
        levels = bids if side == Side.SELL else asks
        best = levels[0].price
        remaining, cost, limit = quantity, 0.0, best
        for order in levels:
            deviation = abs(order.price - best)
            if deviation > self.ioc_max_depth_ticks:
                break
            taken = min(remaining, order.quantity)
            cost += taken * (spread / 2 + deviation)
            remaining -= taken
            limit = order.price
            if remaining == 0:
                break
        # Insufficient visible depth or excessive estimated midpoint concession:
        # skip; no price-unbounded emergency order and no penalty guarantee.
        if remaining or cost / quantity > self.ioc_max_cost_ticks:
            return
        if self.send_reserved(side, limit, quantity, OrderType.IOC) is not None:
            self.last_ioc_us = self.now_us()

    def on_order_book_change(self, snapshot, trades):
        bids = [o for o in snapshot.bids if o.owner == 'market']
        asks = [o for o in snapshot.asks if o.owner == 'market']
        self.risk_valve(bids, asks)  # Reserve IOC before passive decisions.
        if not bids or not asks or bids[0].price >= asks[0].price:
            for oid in list(self.active_orders):
                self.cancel_live(oid)
            return
        if not self.passive_enabled:
            return
        buy_price, sell_price = self.quote_prices(bids[0].price, asks[0].price)
        for side, price in ((Side.BUY, buy_price), (Side.SELL, sell_price)):
            existing = [oid for oid, r in self.active_orders.items()
                        if r['side'] == side and r['order_type'] == OrderType.LIMIT]
            if not existing:
                self.send_reserved(side, price, self.quote_quantity(side), OrderType.LIMIT)
            for oid in existing:
                rec = self.active_orders[oid]
                desired = self.quote_quantity(side, oid)
                if rec['price'] != price or desired == 0:
                    self.cancel_live(oid)
                elif desired < rec['remaining']:
                    self.reduce_live(oid, desired)
