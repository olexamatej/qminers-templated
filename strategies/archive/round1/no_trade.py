"""Local matched zero-execution control; no platform strategy action is taken."""

from simulator.models import OrderBookSnapshot, Trade
from simulator.strategy import BaseStrategy


class NoTradeStrategy(BaseStrategy):
    def on_order_book_change(self, snapshot: OrderBookSnapshot, trades: list[Trade]):
        pass
