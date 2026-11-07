"""Local no-trade control with explicit causal warmup contract."""
from simulator.strategy import BaseStrategy


class NoTrade(BaseStrategy):
    def on_warmup(self, snapshot, trades):
        pass

    def on_order_book_change(self, snapshot, trades):
        pass

    def on_private_order_update(self, event):
        pass
