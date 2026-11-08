"""No-alpha, market-touch passive ladder with confirmed-capacity accounting."""
from simulator.models import OrderRequest, OrderType, OrderStatus, Side
from simulator.strategy import BaseStrategy


class PassiveLadder(BaseStrategy):
    def __init__(self, TOUCH_FRACTION=.5, GAP=2, DRIVER="inventory", STRENGTH=0.):
        super().__init__()
        if TOUCH_FRACTION not in (1.0, .75, .5, .25) or GAP not in (1, 2):
            raise ValueError('Unregistered ladder configuration')
        self.fraction, self.gap = TOUCH_FRACTION, GAP
        self.driver, self.strength = DRIVER, STRENGTH
        self.inventory = 0
        self.orders = {}

    def on_order_book_change(self, snapshot, trades):
        bids = [o.price for o in snapshot.bids if o.owner == 'market']
        asks = [o.price for o in snapshot.asks if o.owner == 'market']
        if not bids or not asks:
            for oid, order in self.orders.items():
                if not order[4]:
                    self.cancel_order(oid)
                    order[4] = True
            return
        bq = sum(o.quantity for o in snapshot.bids if o.owner == 'market' and o.price == max(bids))
        aq = sum(o.quantity for o in snapshot.asks if o.owner == 'market' and o.price == min(asks))
        signal = (bq - aq) / max(1, bq + aq) if self.driver == 'forecast' else -self.inventory / 100.
        for sign, touch in ((1, max(bids)), (-1, min(asks))):
            capacity = max(0, 100 - sign * self.inventory)
            fraction = min(1., max(0., self.fraction + self.strength * sign * signal))
            sizes = (int(capacity * fraction), capacity - int(capacity * fraction))
            prices = (touch, touch - sign * self.gap)
            for oid, order in self.orders.items():
                side, slot, price, remaining, canceling = order
                if side == sign and not canceling and (price != prices[slot] or remaining > sizes[slot]):
                    self.cancel_order(oid)
                    order[4] = True
            # Pending new and pending cancel quantities both retain their reservation.
            room = capacity - sum(o[3] for o in self.orders.values() if o[0] == sign)
            for slot in (0, 1):
                occupied = any(o[0] == sign and o[1] == slot for o in self.orders.values())
                qty = min(sizes[slot], room)
                if occupied or qty <= 0 or prices[slot] <= 0:
                    continue
                oid = self.send_order(OrderRequest(side=Side.BUY if sign > 0 else Side.SELL,
                    price=prices[slot], quantity=qty, order_type=OrderType.LIMIT))
                self.orders[oid] = [sign, slot, prices[slot], qty, False]
                room -= qty

    def on_private_order_update(self, event):
        order = self.orders.get(event.order_id)
        if order is None:
            return
        if event.status in (OrderStatus.PARTIALLY_FILLED, OrderStatus.FILLED):
            filled = order[3] - event.remaining_quantity
            self.inventory += order[0] * filled
            order[3] = event.remaining_quantity
        if event.status in (OrderStatus.FILLED, OrderStatus.CANCELED, OrderStatus.REJECTED):
            del self.orders[event.order_id]
