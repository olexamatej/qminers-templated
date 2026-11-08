"""Diagnostic probe, not a candidate: a dumb symmetric maker whose only knob is WHERE it quotes relative to the
market-only touch. Used to see which latent tape orders fill each placement. MODE: join | penny | back1."""
from __future__ import annotations
from simulator.models import OrderBookSnapshot, OrderRequest, OrderStatus, OrderType, PrivateOrderEvent, Side, Trade
from simulator.strategy import BaseStrategy

MODE = 'penny'
SIZE = 5
MAX_INV = 80


class ProbeMM(BaseStrategy):
    def __init__(self) -> None:
        super().__init__()
        self.inv = 0
        self.live = {}       # oid -> [side, price, remaining]
        self.cancelling = set()

    def _mine(self, side):
        return [o for o, v in self.live.items() if v[0] == side and o not in self.cancelling]

    def on_order_book_change(self, snapshot: OrderBookSnapshot, trades: list[Trade]) -> None:
        mbb = next((o.price for o in snapshot.bids if o.owner == 'market'), None)
        mba = next((o.price for o in snapshot.asks if o.owner == 'market'), None)
        if mbb is None or mba is None:
            return
        spread = mba - mbb
        bid, ask = mbb, mba
        if MODE == 'penny' and spread >= 2:
            if spread >= 3:
                bid, ask = mbb + 1, mba - 1
            elif self.inv > 0:
                ask = mba - 1
            else:
                bid = mbb + 1
        elif MODE == 'back1':
            bid, ask = mbb - 1, mba + 1
        pend_buy = sum(self.live[o][2] for o in self._mine(Side.BUY))
        pend_sell = sum(self.live[o][2] for o in self._mine(Side.SELL))
        for side, px, room in ((Side.BUY, bid, self.inv + pend_buy + SIZE <= MAX_INV),
                               (Side.SELL, ask, -(self.inv - pend_sell - SIZE) <= MAX_INV)):
            mine = self._mine(side)
            keep = False
            for o in mine:
                if self.live[o][1] == px and not keep:
                    keep = True
                else:
                    self.cancel_order(o)
                    self.cancelling.add(o)
            if not keep and room:
                oid = self.send_order(OrderRequest(side=side, price=px, quantity=SIZE, order_type=OrderType.LIMIT))
                self.live[oid] = [side, px, SIZE]

    def on_private_order_update(self, event: PrivateOrderEvent) -> None:
        v = self.live.get(event.order_id)
        if v is None:
            return
        if event.status in (OrderStatus.FILLED, OrderStatus.PARTIALLY_FILLED):
            q = event.filled_quantity
            self.inv += q if v[0] == Side.BUY else -q
            v[2] -= q
        if event.status in (OrderStatus.FILLED, OrderStatus.CANCELED, OrderStatus.REJECTED) or v[2] <= 0:
            self.live.pop(event.order_id, None)
            self.cancelling.discard(event.order_id)
