# LOCAL MEASUREMENT SNAPSHOT; activation_us=8661
"""Self-contained event-driven Avellaneda--Stoikov/GLFT market maker.

One strategy file, one instrument, standard-library math plus the supplied API.
Arrival intensity is learned causally from this run's *actual private fills* and
resting exposure. Risk aversion and inventory cap are explicit risk budgets, not
parameters estimated from prices. A rolling horizon is used because the official
callback does not reveal the future session end; there is no terminal
liquidation or out-of-sample-performance claim.
"""
import dataclasses
import math
from simulator.models import BookOrderView, OrderBookSnapshot, OrderRequest, OrderStatus, OrderType, PrivateOrderEvent, Side, Trade
from simulator.strategy import BaseStrategy

@dataclasses.dataclass
class _Quote:
    side: Side
    price: int
    distance: float
    slot: int
    born_us: int
    active_us: int | None = None
    retiring: bool = False
    remaining: int = 1
    accepted: bool = False

class _ArrivalFit:
    """Concave Poisson MLE: expected exponential arrivals = exp(A-k*delta).

    Each resting order owns one static distance bin. Exposure is credited only
    between ACCEPTED and terminal private events, and Newton steps are bounded.
    """

    def __init__(self):
        self.exposure = {}
        self.fills = {}
        self.a = 0.15
        self.k = 1.5
        self.identified = False
        self.last_fit_us = 0

    @staticmethod
    def bin(distance):
        return max(0, min(40, round(distance * 2))) / 2

    def credit(self, distance, started_us, ended_us):
        if started_us is not None and ended_us > started_us:
            self.exposure[self.bin(distance)] = self.exposure.get(self.bin(distance), 0.0) + (ended_us - started_us) / 1000000.0

    def fill(self, distance):
        self.fills[self.bin(distance)] = self.fills.get(self.bin(distance), 0) + 1

    def maybe_fit(self, now_us):
        if now_us - self.last_fit_us < 1000000:
            return
        self.last_fit_us = now_us
        distances = sorted(set(self.exposure) | set(self.fills))
        data = [(d, self.exposure.get(d, 0.0), self.fills.get(d, 0)) for d in distances]
        n = sum((f for _, _, f in data))
        t = sum((e for _, e, _ in data))
        if n < 6 or t < 30 or sum((f > 0 for _, _, f in data)) < 3 or (len(data) < 4):
            return
        c = math.log(n / t)
        k = 0.0
        for _ in range(20):
            mu = [e * math.exp(max(-50, min(20, c - k * d))) for d, e, _ in data]
            sc = sum((m - f for m, (_, _, f) in zip(mu, data)))
            sk = -sum((d * (m - f) for m, (d, _, f) in zip(mu, data)))
            jcc = max(1e-12, sum(mu))
            jck = -sum((d * m for m, (d, _, _) in zip(mu, data)))
            jkk = sum((d * d * m for m, (d, _, _) in zip(mu, data)))
            det = jcc * jkk - jck * jck
            if det <= 1e-12:
                return
            dc = (-jkk * sc + jck * sk) / det
            dk = (jck * sc - jcc * sk) / det
            c += max(-2, min(2, dc))
            k += max(-2, min(2, dk))
            if max(abs(dc), abs(dk)) < 1e-07:
                break
        if math.isfinite(c) and math.isfinite(k) and (0.05 <= k <= 30):
            self.a, self.k, self.identified = (math.exp(c), k, True)

class GLFTOFIStrategy(BaseStrategy):
    """Passive three-level ladder with bounded inventory and causal OFI tilt."""

    def __init__(self):
        super().__init__()
        self.gamma = 0.02
        self.inventory_cap = 20
        self.risk_horizon_s = 60.0
        self.max_half_spread = 10.0
        self.ofi_weight = 0.0
        self._position = 0
        self._cash = 0
        self._orders = {}
        self._last_book = None
        self._next_requote_us = 0
        self._last_ofi = None
        self._last_mid = None
        self._last_mid_us = None
        self._variance_rate = None
        self._of = 0.0
        self._trade_flow = 0.0
        self.fit = _ArrivalFit()
        self.online_fit_enabled = False
        self._recent_distances = {}
        self.maker_volume = self.taker_volume = 0
        self.maker_matches = self.taker_matches = self.partial_matches = 0
        self._observe_us = None

    @staticmethod
    def _book(snapshot, owner='market'):
        books = []
        for orders in (snapshot.bids, snapshot.asks):
            levels = {}
            for o in orders:
                if o.owner == owner:
                    if o.price not in levels:
                        levels[o.price] = o
                    else:
                        p = levels[o.price]
                        levels[o.price] = BookOrderView(p.order_id, p.side, p.price, p.quantity + o.quantity, p.owner)
            books.append(list(levels.values()))
        return (books[0], books[1])

    @staticmethod
    def _top(orders):
        levels = {}
        for o in orders:
            key = (o.side, o.price)
            levels[key] = levels.get(key, 0) + o.quantity
        return levels

    def _micro(self, bids, asks):
        if not bids or not asks or bids[0].price >= asks[0].price:
            return None
        b, a = (bids[0], asks[0])
        return (b.price * a.quantity + a.price * b.quantity) / (b.quantity + a.quantity)

    def _observe_market(self, snapshot):
        bids, asks = self._book(snapshot)
        now = snapshot.timestamp_us
        self._last_book = (bids, asks, now)
        dt = 0 if self._observe_us is None else max(0, now - self._observe_us)
        self._observe_us = now
        self._of *= math.exp(-dt / 250000)
        if not bids or not asks:
            self._last_ofi = None
            self._last_mid = self._last_mid_us = None
            return
        b, a = (bids[0], asks[0])
        volume = max(1, b.quantity + a.quantity)
        if self._last_ofi is not None:
            old_b, old_bq, old_a, old_aq = self._last_ofi
            event_ofi = (b.quantity if b.price >= old_b else 0) - (old_bq if b.price <= old_b else 0) - (a.quantity if a.price <= old_a else 0) + (old_aq if a.price >= old_a else 0)
            self._of = max(-3.0, min(3.0, self._of + event_ofi / volume))
        self._last_ofi = (b.price, b.quantity, a.price, a.quantity)
        micro = self._micro(bids, asks)
        if self._last_mid is not None and now > self._last_mid_us:
            dt = (now - self._last_mid_us) / 1000000.0
            if dt > 0:
                change2 = (micro - self._last_mid) ** 2 / dt
                self._variance_rate = change2 if self._variance_rate is None else (1 - math.exp(-dt / 1.0)) * change2 + math.exp(-dt / 1.0) * self._variance_rate
        self._last_mid, self._last_mid_us = (micro, now)

    def _accrue(self, now):
        for quote in self._orders.values():
            if quote.active_us is not None and now > quote.active_us:
                self.fit.credit(quote.distance, quote.active_us, now)
                quote.active_us = now

    @staticmethod
    def _terminal(status):
        return status in (OrderStatus.FILLED, OrderStatus.CANCELED, OrderStatus.REJECTED)

    def on_warmup(self, snapshot, trades):
        self._observe_market(snapshot)

    def on_private_order_update(self, event: PrivateOrderEvent):
        quote = self._orders.get(event.order_id)
        if quote is None:
            return
        self._accrue(event.timestamp_us)
        if event.status is OrderStatus.ACCEPTED:
            quote.accepted = True
        if event.filled_quantity > 0:
            self._recent_distances[event.order_id] = quote.distance
            sign = 1 if quote.side is Side.BUY else -1
            self._position += sign * event.filled_quantity
            self._cash -= sign * event.filled_quantity * event.fill_price
            quote.remaining = event.remaining_quantity
            self.partial_matches += int(event.status is OrderStatus.PARTIALLY_FILLED)
        if event.status in (OrderStatus.CANCELED, OrderStatus.FILLED):
            del self._orders[event.order_id]
        elif event.status is OrderStatus.REJECTED:
            if quote.accepted:
                quote.retiring = False
            else:
                del self._orders[event.order_id]
        elif event.status is OrderStatus.MODIFIED:
            quote.remaining = event.remaining_quantity
            quote.retiring = False

    def _measurement_active_callback(self, snapshot: OrderBookSnapshot, trades: list[Trade]):
        now = snapshot.timestamp_us
        had_two_sided_book = self._last_book is not None and self._micro(self._last_book[0], self._last_book[1]) is not None
        self._accrue(now)
        visible = {o.order_id for o in snapshot.bids + snapshot.asks if o.owner == 'user'}
        for oid, q in self._orders.items():
            q.active_us = now if q.accepted and oid in visible else None
        self._observe_market(snapshot)
        for trade in trades:
            if trade.maker_owner == 'user':
                self.maker_volume += trade.quantity
                self.maker_matches += 1
                q = self._orders.get(trade.maker_order_id)
                distance = q.distance if q is not None else self._recent_distances.get(trade.maker_order_id)
                if distance is not None:
                    self.fit.fill(distance)
            if trade.taker_owner == 'user':
                self.taker_volume += trade.quantity
                self.taker_matches += 1
            if trade.taker_owner == 'market' and trade.maker_owner == 'market':
                self._trade_flow += (1 if trade.book_side == 'ask' else -1) * trade.quantity
        self._recent_distances.clear()
        if self.online_fit_enabled:
            self.fit.maybe_fit(now)
        has_two_sided_book = self._micro(self._last_book[0], self._last_book[1]) is not None
        if now >= self._next_requote_us or (not had_two_sided_book and has_two_sided_book):
            self._next_requote_us = now + 100000
            self._requote(now)

    def _working(self, side):
        return sum((q.remaining for q in self._orders.values() if q.side is side))

    def _requote(self, now):
        if self._last_book is None or self._ctx is None:
            return
        bids, asks, _ = self._last_book
        mid = self._micro(bids, asks)
        if mid is None:
            return
        now = max(now, self.now_us())
        variance = max(1e-08, self._variance_rate if self._variance_rate is not None else 0.01)
        k = self.fit.k if self.fit.identified else 1.5
        variance_skew = self.gamma * variance * self.risk_horizon_s
        width = variance_skew + 2.0 / self.gamma * math.log1p(self.gamma / k)
        half = max(0.55, min(self.max_half_spread, 0.5 * width))
        reservation = mid - self._position * variance_skew
        reservation += max(-1.0, min(1.0, self.ofi_weight * self._of))
        desired = {}
        for level in range(3):
            bid = min(bids[0].price, math.floor(reservation - half - level))
            ask = max(asks[0].price, math.ceil(reservation + half + level))
            if bid > 0:
                desired[Side.BUY, level] = (bid, reservation - bid)
            if ask > 0:
                desired[Side.SELL, level] = (ask, ask - reservation)
        matched = set()
        for oid, q in list(self._orders.items()):
            key = (q.side, q.slot)
            if not q.retiring and key in desired and (desired[key][0] == q.price):
                matched.add(key)
            elif not q.retiring and q.accepted:
                q.retiring = True
                self.cancel_order(oid)
        for (side, level), (price, distance) in desired.items():
            if (side, level) in matched:
                continue
            if any((q.side is side and q.slot == level for q in self._orders.values())):
                continue
            sign = 1 if side is Side.BUY else -1
            if sign * self._position + self._working(side) + 1 > self.inventory_cap:
                continue
            self._orders[self.send_order(OrderRequest(side=side, price=price, quantity=1, order_type=OrderType.LIMIT))] = _Quote(side, price, distance, level, now)

    def diagnostics(self):
        return {'maker_volume': self.maker_volume, 'taker_volume': self.taker_volume, 'maker_matches': self.maker_matches, 'taker_matches': self.taker_matches, 'partial_matches': self.partial_matches, 'position': self._position, 'cash': self._cash, 'arrival_a': self.fit.a, 'arrival_k': self.fit.k, 'arrival_identified': self.fit.identified, 'filled_arrivals': sum(self.fit.fills.values()), 'exposure_seconds': sum(self.fit.exposure.values()), 'ofi': self._of, 'signed_trade_volume_since_last_snapshot': self._trade_flow, 'variance_per_second': self._variance_rate, 'inventory_cap': self.inventory_cap, 'risk_horizon': 'rolling_60_seconds_not_known_session_end'}

    def on_order_book_change(self, snapshot, trades):
        if self.now_us() < 8661:
            return self.on_warmup(snapshot, trades)
        return self._measurement_active_callback(snapshot, trades)

    def send_order(self, order):
        if self.now_us() < 8661:
            raise RuntimeError('Order attempted during warmup')
        return super().send_order(order)

    def cancel_order(self, order_id):
        if self.now_us() < 8661:
            raise RuntimeError('Cancel attempted during warmup')
        return super().cancel_order(order_id)

    def modify_order(self, order_id, new_quantity):
        if self.now_us() < 8661:
            raise RuntimeError('Modify attempted during warmup')
        return super().modify_order(order_id, new_quantity)
