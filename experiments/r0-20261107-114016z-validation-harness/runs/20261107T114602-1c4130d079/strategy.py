# LOCAL MEASUREMENT SNAPSHOT; activation_us=10000
from simulator.strategy import BaseStrategy
from simulator.models import OrderRequest, Side, OrderType

class Probe(BaseStrategy):

    def __init__(self):
        super().__init__()
        raise RuntimeError('intentional failure')
        self.warmed = 0

    def on_warmup(self, snapshot, trades):
        self.warmed += 1

    def _measurement_active_callback(self, snapshot, trades):
        if not self.sent and snapshot.asks:
            self.sent = True
            self.send_order(OrderRequest(side=Side.BUY, price=10001, quantity=30, order_type=OrderType.IOC))

    def on_private_order_update(self, event):
        pass

    def on_order_book_change(self, snapshot, trades):
        if self.now_us() < 10000:
            return self.on_warmup(snapshot, trades)
        return self._measurement_active_callback(snapshot, trades)

    def send_order(self, order):
        if self.now_us() < 10000:
            raise RuntimeError('Order attempted during warmup')
        return super().send_order(order)

    def cancel_order(self, order_id):
        if self.now_us() < 10000:
            raise RuntimeError('Cancel attempted during warmup')
        return super().cancel_order(order_id)

    def modify_order(self, order_id, new_quantity):
        if self.now_us() < 10000:
            raise RuntimeError('Modify attempted during warmup')
        return super().modify_order(order_id, new_quantity)
