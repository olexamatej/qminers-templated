from simulator.strategy import BaseStrategy
from simulator.models import OrderRequest, Side, OrderType
class Probe(BaseStrategy):
    def __init__(self):
        super().__init__()
        raise RuntimeError('intentional failure')
        self.warmed = 0
    def on_warmup(self, snapshot, trades):
        self.warmed += 1
    def on_order_book_change(self, snapshot, trades):
        if not self.sent and snapshot.asks:
            self.sent = True
            self.send_order(OrderRequest(side=Side.BUY, price=10001, quantity=30, order_type=OrderType.IOC))
    def on_private_order_update(self, event):
        pass
