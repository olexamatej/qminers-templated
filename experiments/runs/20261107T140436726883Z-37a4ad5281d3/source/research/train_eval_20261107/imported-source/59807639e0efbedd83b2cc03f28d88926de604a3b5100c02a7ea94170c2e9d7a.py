# LOCAL MEASUREMENT SNAPSHOT; activation_us=5027441
"""Plan08 standalone IOC candidate. Uncalibrated defaults abstain.

Frozen map cells: (post-latency mid alpha, paired cost, mean spread, count).
All prices/edges are ticks; quantity is lots; timestamps are microseconds.
"""
from simulator.models import OrderRequest, OrderStatus, OrderType, Side
from simulator.strategy import BaseStrategy

def market_top(orders):
    price, quantity = (None, 0)
    for order in orders:
        if order.owner != 'market':
            continue
        if price is None:
            price = order.price
        if order.price == price:
            quantity += order.quantity
    return (price, quantity)

def bucket(score):
    if score < -0.6:
        return 0
    if score < -0.2:
        return 1
    if score < 0.2:
        return 2
    if score < 0.6:
        return 3
    return 4

class CostGatedIOC(BaseStrategy):

    def __init__(self):
        super().__init__()
        self.enabled = False
        self.mapping = ((-0.1803208619935589, 1.3261798735636754, 1.1971492187189376, 50302), (-0.08069474331386413, 1.6545286868065843, 1.695092641757259, 71566), (0.00014077501337362628, 1.7742719585558362, 1.8247538783516184, 106553), (0.08110867163573816, 1.64583479002643, 1.6958704498734425, 71509), (0.18296691183838706, 1.3115317554161572, 1.1986892999579133, 49897))
        self.minimum_labels = 100
        self.minimum_score = 0.6
        self.edge_buffer = 0.25
        self.horizon_us = 250000
        self.cooldown_us = 10000
        self.hard_limit = 90
        self.quote_size = 1
        self.inventory = 0
        self.cash = 0
        self.orders = {}
        self.opened_us = None
        self.next_send_us = 0
        self.stats = {key: 0 for key in ('sends', 'accepted', 'rejected', 'canceled', 'filled_orders', 'fill_matches', 'entry_sends', 'exit_sends')}

    def reserved(self, side):
        return sum((rec['remaining'] for rec in self.orders.values() if rec['side'] == side))

    def capacity(self, side):
        sign = 1 if side == Side.BUY else -1
        return max(0, self.hard_limit - sign * self.inventory - self.reserved(side))

    def submit(self, side, price, quantity, purpose, decision_best=None):
        now = self.now_us()
        if self.orders or now < self.next_send_us or price is None:
            return None
        quantity = min(quantity, self.capacity(side))
        if purpose == 'exit':
            if self.inventory == 0 or (side == Side.BUY) != (self.inventory < 0):
                return None
            quantity = min(quantity, abs(self.inventory))
        elif self.inventory != 0:
            return None
        if quantity <= 0:
            return None
        oid = self.send_order(OrderRequest(side=side, price=price, quantity=quantity, order_type=OrderType.IOC))
        self.orders[oid] = {'side': side, 'remaining': quantity, 'accepted': False, 'sent_us': now, 'purpose': purpose, 'decision_best': price if decision_best is None else decision_best}
        self.next_send_us = now + self.cooldown_us
        self.stats['sends'] += 1
        self.stats[purpose + '_sends'] += 1
        return oid

    def predicted_edge(self, score, spread):
        cell = self.mapping[bucket(score)]
        if cell is None or cell[3] < self.minimum_labels:
            return None
        alpha, paired_cost, train_spread, _ = cell
        return alpha - paired_cost - (spread - train_spread)

    def on_warmup(self, snapshot, trades):
        pass

    def _measurement_active_callback(self, snapshot, trades):
        if self.orders or snapshot.timestamp_us < self.next_send_us:
            return
        bid, bq = market_top(snapshot.bids)
        ask, aq = market_top(snapshot.asks)
        if self.inventory:
            if self.opened_us is not None and snapshot.timestamp_us >= self.opened_us + self.horizon_us:
                side = Side.SELL if self.inventory > 0 else Side.BUY
                price = bid if side == Side.SELL else ask
                if price is not None:
                    self.submit(side, price, abs(self.inventory), 'exit')
            return
        if not self.enabled or bid is None or ask is None or (bid >= ask):
            return
        qi = (bq - aq) / (bq + aq)
        side = Side.BUY if qi > 0 else Side.SELL
        score = abs(qi)
        edge = self.predicted_edge(score, ask - bid)
        if score >= self.minimum_score and edge is not None and (edge > self.edge_buffer):
            self.submit(side, ask if side == Side.BUY else bid, self.quote_size, 'entry')

    def on_private_order_update(self, event):
        rec = self.orders.get(event.order_id)
        if rec is None:
            return
        status = event.status
        if status == OrderStatus.ACCEPTED:
            rec['accepted'] = True
            rec['remaining'] = event.remaining_quantity
            self.stats['accepted'] += 1
        elif status in (OrderStatus.PARTIALLY_FILLED, OrderStatus.FILLED):
            sign = 1 if rec['side'] == Side.BUY else -1
            before = self.inventory
            self.inventory += sign * event.filled_quantity
            self.cash -= sign * event.filled_quantity * event.fill_price
            rec['remaining'] = event.remaining_quantity
            self.stats['fill_matches'] += 1
            if before == 0 and self.inventory != 0:
                self.opened_us = event.timestamp_us
            if self.inventory == 0:
                self.opened_us = None
            if status == OrderStatus.FILLED:
                self.stats['filled_orders'] += 1
                del self.orders[event.order_id]
        elif status in (OrderStatus.CANCELED, OrderStatus.REJECTED):
            self.stats['canceled' if status == OrderStatus.CANCELED else 'rejected'] += 1
            del self.orders[event.order_id]

    def on_order_book_change(self, snapshot, trades):
        if self.now_us() < 5027441:
            return self.on_warmup(snapshot, trades)
        return self._measurement_active_callback(snapshot, trades)

    def send_order(self, order):
        if self.now_us() < 5027441:
            raise RuntimeError('Order attempted during warmup')
        return super().send_order(order)

    def cancel_order(self, order_id):
        if self.now_us() < 5027441:
            raise RuntimeError('Cancel attempted during warmup')
        return super().cancel_order(order_id)

    def modify_order(self, order_id, new_quantity):
        if self.now_us() < 5027441:
            raise RuntimeError('Modify attempted during warmup')
        return super().modify_order(order_id, new_quantity)
