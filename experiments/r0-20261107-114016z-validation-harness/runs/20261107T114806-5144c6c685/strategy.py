# LOCAL MEASUREMENT SNAPSHOT; activation_us=3449948819
"""Local no-trade control with explicit causal warmup contract."""
from simulator.strategy import BaseStrategy

class NoTrade(BaseStrategy):

    def on_warmup(self, snapshot, trades):
        pass

    def _measurement_active_callback(self, snapshot, trades):
        pass

    def on_private_order_update(self, event):
        pass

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
