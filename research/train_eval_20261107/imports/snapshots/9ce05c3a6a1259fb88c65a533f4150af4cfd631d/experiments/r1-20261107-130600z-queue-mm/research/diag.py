"""Fill-markout diagnostics for any strategy class (research only, not a submission).

``make_diag(cls)`` returns a subclass that records every own fill with
* decision-time features from the last public callback before the fill
  (the state in which the strategy last chose to keep the order), and
* the in-replay market-only midpoint at fixed later horizons (the last public
  callback at or before t+h, so nothing after the horizon is used).
"""
from __future__ import annotations

HORIZONS_US = (100_000, 1_000_000, 5_000_000, 30_000_000)
FEATURES = ('spread', 'qi', 'own_lvl_q', 'opp_lvl_q', 'ahead', 'behind', 'lvl2_q', 'flow05',
            'dt_mid', 'inv', 'is_touch')


def make_diag(cls):
    class Diag(cls):
        def __init__(self):
            super().__init__()
            self.fill_log = []   # [t, sign, price, qty, kind, mid, *features, *markout mids]
            self._open = []
            self._mid = 0.0
            self._feat = {}      # order id -> feature tuple at last callback
            self._flow = []      # (t, signed market-taker qty)
            self._last_mid_change = 0

        def on_order_book_change(self, snapshot, trades):
            t = snapshot.timestamp_us
            nf = len(FEATURES)
            if self._open:
                still = []
                for i in self._open:
                    rec = self.fill_log[i]
                    done = True
                    for j, h in enumerate(HORIZONS_US):
                        k = 6 + nf + j
                        if rec[k] is None:
                            if t >= rec[0] + h:
                                rec[k] = self._mid
                            else:
                                done = False
                    if not done:
                        still.append(i)
                self._open = still
            for tr in trades:
                if tr.taker_owner == 'market':
                    self._flow.append((t, tr.quantity if tr.book_side == 'ask' else -tr.quantity))
            while self._flow and self._flow[0][0] < t - 500_000:
                self._flow.pop(0)
            bids, asks = snapshot.bids, snapshot.asks
            b = next((o.price for o in bids if o.owner == 'market'), 0)
            a = next((o.price for o in asks if o.owner == 'market'), 0)
            if b and a:
                mid = (a + b) / 2
                if mid != self._mid:
                    self._last_mid_change = t
                self._mid = mid
                bq = sum(o.quantity for o in bids if o.owner == 'market' and o.price == b)
                aq = sum(o.quantity for o in asks if o.owner == 'market' and o.price == a)
                b2 = sum(o.quantity for o in bids if o.owner == 'market' and o.price == b - 1)
                a2 = sum(o.quantity for o in asks if o.owner == 'market' and o.price == a + 1)
                qi = (bq - aq) / (bq + aq)
                flow = sum(f for _, f in self._flow)
                feats = {}
                for side_list, sign, own_q, opp_q, l2 in ((bids, 1, bq, aq, b2), (asks, -1, aq, bq, a2)):
                    ahead = {}
                    acc = {}
                    for o in side_list:
                        if o.owner == 'user':
                            ahead[o.order_id] = acc.get(o.price, 0)
                        else:
                            acc[o.price] = acc.get(o.price, 0) + o.quantity
                    for oid, q_ahead in ahead.items():
                        rec = self.orders.get(oid)
                        if rec is None:
                            continue
                        lvl = acc.get(rec[1], 0)
                        touch = b if sign > 0 else a
                        feats[oid] = (a - b, sign * qi, own_q, opp_q, q_ahead, lvl - q_ahead, l2,
                                      sign * flow, (t - self._last_mid_change) / 1e6,
                                      sign * self.inv, int(rec[1] == touch))
                self._feat = feats
            super().on_order_book_change(snapshot, trades)

        def on_private_order_update(self, event):
            o = self.orders.get(event.order_id)
            if o is not None and event.filled_quantity:
                f = self._feat.get(event.order_id)
                if f is None:
                    f = (None,) * len(FEATURES)
                self.fill_log.append([event.timestamp_us, o[0], event.fill_price, event.filled_quantity,
                                      o[4], self._mid, *f] + [None] * len(HORIZONS_US))
                self._open.append(len(self.fill_log) - 1)
            super().on_private_order_update(event)

    Diag.__name__ = 'Diag' + cls.__name__
    return Diag
