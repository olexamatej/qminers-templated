"""No-trade control and causal train-distribution collection."""
from simulator.strategy import BaseStrategy
ACTIVE_START_US = 5027441
class NoTrade(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.inventory=0
        self.cash=0
        self.orders={}
    def on_order_book_change(self,snapshot,trades):
        pass
    def on_private_order_update(self,event):
        pass
