"""Causal market-only features, embedded verbatim in runtime exports."""
import math


class Features:
    def __init__(self, levels=1):
        self.levels = levels
        self.previous = None
        self.last_us = None
        self.ofi = 0.0
        self.flow = 0.0
        self.value = [0.0] * (3 + 6*(levels-1))

    def update(self, snapshot, trades):
        books = []
        for orders in (snapshot.bids, snapshot.asks):
            book = {}
            for order in orders:
                if order.owner == 'market':
                    book[order.price] = book.get(order.price, 0) + order.quantity
            books.append(book)
        bids, asks = books
        now = snapshot.timestamp_us
        dt = 0 if self.last_us is None else now-self.last_us
        if dt < 0:
            raise ValueError('Nonchronological snapshot')
        decay = math.exp(-dt/250000)
        self.last_us = now
        self.ofi *= decay
        self.flow *= decay
        self.flow += sum((1 if t.book_side == 'ask' else -1)*t.quantity for t in trades
                         if t.maker_owner == 'market' and t.taker_owner == 'market')
        if not bids or not asks or max(bids) >= min(asks):
            self.previous = None
            self.ofi = 0.0
            self.flow = 0.0
            self.value = [0.0] * (3+6*(self.levels-1))
            return None
        b, a = max(bids), min(asks)
        B, A = bids[b], asks[a]
        if self.previous is not None:
            pb, pa = self.previous
            b0, a0 = max(pb), min(pa)
            self.ofi += (B if b > b0 else -pb[b0] if b < b0 else B-pb[b0])
            self.ofi += (pa[a0] if a > a0 else -A if a < a0 else pa[a0]-A)
        depth = max(1, (B+A)/2)
        value = [(B-A)/(B+A), self.ofi/depth, self.flow/depth]
        # Occupied-price rank, price-aligned increments only on common visibility.
        # Missing/new/cutoff prices reset: disappearance is never an inferred cancel.
        for index, book in enumerate(books):
            ranked = sorted(book, reverse=index == 0)
            old = None if self.previous is None else self.previous[index]
            for rank in range(1, self.levels):
                p = ranked[rank] if len(ranked) > rank else None
                valid = p is not None and old is not None and p in old
                delta = (book[p]-old[p])*(1 if index == 0 else -1) if valid else 0
                offset = abs(p-ranked[0]) if p is not None else 0
                value.extend([delta/depth, float(valid), offset])
        self.previous = (bids, asks)
        self.value = value
        return value

"""Provisional inventory price maker; no economic promotion or EOF knowledge."""
import math
from simulator.models import OrderRequest, OrderStatus, OrderType, Side
from simulator.strategy import BaseStrategy


class QASMaker(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.hard_cap = 90
        self.soft_limit = 25
        self.order_quantity = 1
        self.max_active_orders = 2
        self.active_orders = {}
        self.inventory = 0
        self.cash = 0
        self.risk_ioc_enabled = False
        self.volatility_widening = False
        self.queue_toxicity = False
        self.speculative_ioc = False
        self.skew_k1 = .025
        self.skew_k2 = .120
        self.hysteresis = .30
        self.alpha_weight = 0.0
        self.last_signal = 0.0
        self.features = Features(3)

    def reserved(self, side):
        return sum(r['remaining'] for r in self.active_orders.values() if r['side'] == side)

    def capacity_for_new(self, side):
        signed_inventory = self.inventory if side == Side.BUY else -self.inventory
        return max(0, self.hard_cap - signed_inventory - self.reserved(side))

    def max_total_remaining_for_existing(self, order_id):
        rec = self.active_orders.get(order_id)
        if rec is None:
            return 0
        sign = 1 if rec['side'] == Side.BUY else -1
        return max(0, self.hard_cap - sign * self.inventory - self.reserved(rec['side']) + rec['remaining'])

    def send_reserved(self, side, price, quantity, order_type):
        """Clip a new order to room; reserve before any subsequent sizing."""
        if len(self.active_orders) >= self.max_active_orders:
            return None
        if not 0 < self.hard_cap <= 100:
            raise ValueError('hard_cap must be in (0,100]')
        if not 0 < self.soft_limit < self.hard_cap:
            raise ValueError('require soft < hard_cap')
        if self.risk_ioc_enabled and not self.soft_limit < self.panic_limit < self.hard_cap:
            raise ValueError('IOC requires soft < panic < hard_cap')
        quantity = int(min(quantity, self.capacity_for_new(side)))
        if quantity <= 0:
            return None
        request = OrderRequest(side=side, price=price, quantity=quantity, order_type=order_type)
        order_id = self.send_order(request)
        self.active_orders[order_id] = {
            'side': side, 'order_type': order_type, 'price': price,
            'remaining': quantity, 'accepted': False, 'pending_action': None,
            'modify_target': None, 'created_us': self.now_us(),
            'accepted_us': None, 'last_private_us': None, 'action_us': None,
            'queue_ahead': None,
        }
        return order_id

    def cancel_live(self, order_id):
        rec = self.active_orders.get(order_id)
        if (rec is None or not rec['accepted'] or rec['pending_action'] is not None
                or rec['order_type'] != OrderType.LIMIT):
            return False
        self.cancel_order(order_id)
        rec['pending_action'] = 'cancel'
        rec['action_us'] = self.now_us()
        return True

    def reduce_live(self, order_id, new_quantity):
        rec = self.active_orders.get(order_id)
        if (rec is None or not rec['accepted'] or rec['pending_action'] is not None
                or rec['order_type'] != OrderType.LIMIT):
            return False
        if new_quantity <= 0:
            return self.cancel_live(order_id)
        if new_quantity >= rec['remaining']:
            return False
        self.modify_order(order_id, new_quantity)
        rec['pending_action'] = 'modify'
        rec['modify_target'] = new_quantity
        rec['action_us'] = self.now_us()
        # Reserve the old residual until MODIFIED, including during partial fills.
        return True

    def on_private_order_update(self, event):
        rec = self.active_orders.get(event.order_id)
        if rec is None:
            # Late failed cancel after terminal fill must not resurrect the ID.
            return
        rec['last_private_us'] = event.timestamp_us
        status = event.status
        if status == OrderStatus.ACCEPTED:
            rec['accepted'] = True
            rec['accepted_us'] = event.timestamp_us
            rec['remaining'] = event.remaining_quantity
        elif status in (OrderStatus.PARTIALLY_FILLED, OrderStatus.FILLED):
            sign = 1 if rec['side'] == Side.BUY else -1
            self.inventory += sign * event.filled_quantity
            self.cash -= sign * event.filled_quantity * event.fill_price
            rec['remaining'] = event.remaining_quantity
            # A pending modify may now have a target >= residual. Wait for its
            # rejection, preserve the residual, then allow another action.
            if status == OrderStatus.FILLED:
                del self.active_orders[event.order_id]
        elif status == OrderStatus.CANCELED:
            # remaining_quantity is the canceled residual, not live exposure.
            del self.active_orders[event.order_id]
        elif status == OrderStatus.MODIFIED:
            rec['remaining'] = event.remaining_quantity
            rec['pending_action'] = None
            rec['modify_target'] = None
            rec['action_us'] = None
        elif status == OrderStatus.REJECTED:
            if not rec['accepted']:
                del self.active_orders[event.order_id]
            else:
                # Only one action is allowed per ID; failed action != failed send.
                rec['pending_action'] = None
                rec['modify_target'] = None
                rec['action_us'] = None

    def on_warmup(self, snapshot, trades):
        self.features.update(snapshot, trades)

    def alpha(self, snapshot, trades, bid, ask, bq, aq):
        value = self.features.update(snapshot, trades)
        if value is None:
            return 0.0
        prediction = 0.00014598763879632309 + sum(c*(v-m)/s for c,v,m,s in zip(
            (0.04692970814219576, 0.0030383200169489034, 0.00226045881505165, -0.0003703201325042551, 0.0009306725409235634, -0.0015584824542273568, -0.0003076567553159153, 0.0006855635923315604, 0.0007613110214641609, -0.00018863010411098282, -0.0031912538178501372, 0.004735087481762887, -0.0001596704197171781, -0.0019389106274813619, 4.261720731742694e-05), value, (-0.001304692362061531, -0.001821425921456782, -0.010494245109246073, 0.0003689986972505704, 0.9972617984733977, 0.9984316644241289, -0.0009004366271710639, 0.8522836946543767, 1.7323317625089596, -0.00039902271362526935, 0.9970236598216868, 0.9981660180073689, 0.001006466139012542, 0.8454971360486904, 1.7192592866214806), (0.6335630802563446, 6.78645644071735, 3.9436587450281895, 0.3513628613210934, 0.05225613628193214, 0.06123076439222001, 0.1461576556030455, 0.35481854303762395, 0.7375714776764637, 0.3966300719038571, 0.054474595708047205, 0.06206485531736064, 0.1693605569084777, 0.3614301163167351, 0.750846433066103)))
        return max(-2.5, min(2.5, prediction))

    def on_order_book_change(self, snapshot, trades):
        if (self.volatility_widening or self.queue_toxicity or self.risk_ioc_enabled
                or self.speculative_ioc):
            raise ValueError('Optional mechanisms require separate experiments; disabled here')
        bids = [o for o in snapshot.bids if o.owner == 'market']
        asks = [o for o in snapshot.asks if o.owner == 'market']
        if not bids or not asks or bids[0].price >= asks[0].price:
            self.features.update(snapshot, trades)
            for oid in list(self.active_orders):
                self.cancel_live(oid)
            return
        bid, ask = bids[0].price, asks[0].price
        bq = sum(o.quantity for o in bids if o.price == bid)
        aq = sum(o.quantity for o in asks if o.price == ask)
        self.last_signal = self.alpha(snapshot, trades, bid, ask, bq, aq)
        magnitude = abs(self.inventory)
        skew = self.skew_k1*min(magnitude, self.soft_limit)
        skew += self.skew_k2*max(0, magnitude-self.soft_limit)
        shift = self.last_signal - (skew if self.inventory >= 0 else -skew)
        for side, raw in ((Side.BUY, bid+shift), (Side.SELL, ask+shift)):
            records = [(oid, r) for oid, r in self.active_orders.items() if r['side'] == side]
            target = (max(1, min(ask-1, math.floor(raw))) if side == Side.BUY
                      else max(bid+1, math.ceil(raw)))
            if not records:
                self.send_reserved(side, target, self.order_quantity, OrderType.LIMIT)
            for oid, rec in records:
                # Hysteresis is relative to the continuous target; passivity overrides keep.
                passive = rec['price'] < ask if side == Side.BUY else rec['price'] > bid
                keep = abs(raw-rec['price']) <= 1+self.hysteresis
                desired = min(self.order_quantity, self.max_total_remaining_for_existing(oid))
                if not passive or not keep or desired <= 0:
                    self.cancel_live(oid)
                elif desired < rec['remaining']:
                    self.reduce_live(oid, desired)
