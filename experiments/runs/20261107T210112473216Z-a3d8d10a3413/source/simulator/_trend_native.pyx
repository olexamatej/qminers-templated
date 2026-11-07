# cython: language_level=3
"""Native stock trend callbacks without importing the polynomial/NumPy kernel."""
from simulator._models_native cimport LiveOrder


cdef class TrendCallbacks:
    """The stock trend callback, including its existing private-order behavior."""
    cdef object strategy
    cdef dict namespace, side_sign

    def __init__(self, strategy, namespace):
        self.strategy = strategy
        self.namespace = namespace
        self.side_sign = {'ask': 1, 'bid': -1}

    @property
    def market_only(self):
        return False

    cdef object _total(self, object trades):
        cdef object total=0, trade
        for trade in trades:
            total += trade.quantity * self.side_sign[trade.book_side]
        return total

    cdef void _send(self, object side, object price):
        self.strategy._current_order_side = side
        self.strategy.send_order(self.namespace['OrderRequest'](
            side=side, price=price, quantity=1, order_type=self.namespace['OrderType'].IOC))
        self.strategy._order_in_flight = True

    def on_order_book_change(self, snapshot, trades):
        if self.strategy._order_in_flight:
            return
        cdef object total = self._total(trades)
        cdef object side, quotes
        if total == 0:
            return
        elif total > 0:
            quotes = snapshot.asks
            if not quotes:
                return
            side = self.namespace['Side'].BUY
        else:
            quotes = snapshot.bids
            if not quotes:
                return
            side = self.namespace['Side'].SELL
        if self.strategy._current_order_side == side:
            return
        self._send(side, quotes[0].price)

    def on_top(self, timestamp, bid, ask, trades):
        if self.strategy._order_in_flight:
            return
        cdef object total = self._total(trades)
        cdef object side, best, price
        if total == 0:
            return
        elif total > 0:
            best = ask
            if best is None:
                return
            side = self.namespace['Side'].BUY
        else:
            best = bid
            if best is None:
                return
            side = self.namespace['Side'].SELL
        if self.strategy._current_order_side == side:
            return
        price = (<LiveOrder>best).price if type(best) is LiveOrder else best.price
        self._send(side, price)
