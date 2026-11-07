"""Copy of alpha-mm-combos strategy_r2.py adding pull_action="shrink": the threatened side's
resting orders are reduced via modify (queue priority kept) instead of canceled.

Revision-2 copy of strategy.py adding pull_mode controls (signal/flip/random); otherwise identical.

Market maker with a causal 1 s mid prediction: skew, side pull, ladder and taker exit flags.

Standalone submission-shaped file. Base logic = InventoryMarketMaker (C001). The feature
class below is copied verbatim from experiments/r1-20261107-125300z-ridge-mid-signal/features.py
and the ridge coefficients are frozen literals from that experiment's fit block (train 0-80 min).
All mechanisms default off, so the default instance reproduces C001.
"""

from math import ceil, exp, floor

from simulator.models import OrderRequest, OrderStatus, OrderType, Side
from simulator.strategy import BaseStrategy

FEATURES = ('qi1', 'qi3', 'spread', 'micro', 'ofi', 'flow', 'dev1', 'dev5')
HALF_LIFE_US = 1_000_000.0
DEPTH_TAU_US = 10_000_000.0
LN2 = 0.6931471805599453


def _levels(orders, count):
    """Aggregate market-owned orders (best first) into up to `count` (price, qty) levels."""
    levels = []
    for order in orders:
        if order.owner != 'market':
            continue
        if levels and levels[-1][0] == order.price:
            levels[-1][1] += order.quantity
        elif len(levels) == count:
            break
        else:
            levels.append([order.price, order.quantity])
    return levels


class FeatureState:
    def __init__(self):
        self.ts = None
        self.bid = self.ask = None
        self.bq = self.aq = 0
        self.qi3 = 0.0
        self.mid = None
        self.ofi = 0.0
        self.flow = 0.0
        self.depth = None
        self.ema1 = self.ema5 = None

    def ready(self):
        return self.mid is not None and self.depth

    def _decay(self, dt):
        if dt <= 0:
            return
        k = exp(-LN2 * dt / HALF_LIFE_US)
        self.ofi *= k
        self.flow *= k
        self.depth += (1.0 - exp(-dt / DEPTH_TAU_US)) * ((self.bq + self.aq) / 2 - self.depth)
        self.ema1 += (1.0 - exp(-dt / 1_000_000.0)) * (self.mid - self.ema1)
        self.ema5 += (1.0 - exp(-dt / 5_000_000.0)) * (self.mid - self.ema5)

    def update(self, ts, snapshot, trades):
        """Advance to ts (holding the previous state over the gap), then apply the new snapshot."""
        if self.ts is not None and self.mid is not None:
            self._decay(ts - self.ts)
        self.ts = ts
        bids = _levels(snapshot.bids, 3)
        asks = _levels(snapshot.asks, 3)
        for trade in trades:
            if trade.taker_owner == 'market' and trade.maker_owner == 'market':
                self.flow += trade.quantity if trade.book_side == 'ask' else -trade.quantity
        if not bids or not asks or bids[0][0] >= asks[0][0]:
            return
        bid, bq, ask, aq = bids[0][0], bids[0][1], asks[0][0], asks[0][1]
        if self.bid is not None:
            e = 0
            if bid >= self.bid:
                e += bq
            if bid <= self.bid:
                e -= self.bq
            if ask <= self.ask:
                e -= aq
            if ask >= self.ask:
                e += self.aq
            self.ofi += e
        self.bid, self.bq, self.ask, self.aq = bid, bq, ask, aq
        sb = sum(level[1] for level in bids)
        sa = sum(level[1] for level in asks)
        self.qi3 = (sb - sa) / (sb + sa)
        self.mid = (bid + ask) / 2
        if self.depth is None:
            self.depth = (bq + aq) / 2
            self.ema1 = self.ema5 = self.mid

    def vector(self, ts=None):
        """Features as of ts (>= last update), decaying flows without mutating state."""
        dt = 0 if ts is None else ts - self.ts
        k = exp(-LN2 * dt / HALF_LIFE_US) if dt > 0 else 1.0
        e1 = self.ema1 + (1.0 - exp(-dt / 1_000_000.0)) * (self.mid - self.ema1) if dt > 0 else self.ema1
        e5 = self.ema5 + (1.0 - exp(-dt / 5_000_000.0)) * (self.mid - self.ema5) if dt > 0 else self.ema5
        qi1 = (self.bq - self.aq) / (self.bq + self.aq)
        spread = self.ask - self.bid
        return (qi1, self.qi3, spread, qi1 * spread / 2, self.ofi * k / self.depth,
                self.flow * k / self.depth, self.mid - e1, self.mid - e5)


# pred_1s = INTERCEPT + sum(COEF[i] * feature[i]), ticks; fit report 1.0s raw_coef/raw_intercept.
COEF = (0.4393935079606794, -0.09460760712430394, -0.015467537264492653, -0.2904744846206972,
        0.013081278227047851, 0.5376059535625198, -0.1881125960495362, -0.06841528865896834)
INTERCEPT = 0.03535219813792514


class AlphaMarketMaker(BaseStrategy):
    """Flags: skew_k (fair += k*pred), pull_theta (drop the side pred points against),
    ladder_levels/ladder_lot (quotes at p, p-1, ... per side), exit_inventory (IOC unwind
    when |inventory| >= threshold and pred against the position by >= spread)."""

    def __init__(self, lot_size=200, max_orders=3, edge=0.5, improve=1, max_position=100,
                 skew_k=0.0, pull_theta=0.0, ladder_levels=1, ladder_lot=50, exit_inventory=0,
                 pull_mode="signal", seed=1, pull_action="cancel", shrink_frac=0.0):
        super().__init__()
        self.lot_size = lot_size
        self.max_orders = max_orders
        self.edge = edge
        self.improve = improve
        self.max_position = max_position
        self.skew_k = skew_k
        self.pull_theta = pull_theta
        self.ladder_levels = ladder_levels
        self.ladder_lot = ladder_lot
        self.exit_inventory = exit_inventory
        # signal: pull the side pred points against; flip: pull the other side;
        # random: pull a coin-flip side per episode with |pred| > pull_theta (timing control).
        self.pull_mode = pull_mode
        # cancel: drop pulled orders; shrink: modify them down to max(1, floor(remaining * shrink_frac)).
        self.pull_action = pull_action
        self.shrink_frac = shrink_frac
        self.rng = seed
        self.episode_sign = 0
        self.features = FeatureState()
        self.inventory = 0
        # order_id -> [side, price, remaining, cancel_sent, is_ioc, accepted, modify_pending]
        self.orders = {}

    def _cancel(self, order_id, order):
        if not order[3] and not order[4]:
            self.cancel_order(order_id)
            order[3] = True

    def on_order_book_change(self, snapshot, trades):
        ts = snapshot.timestamp_us
        self.features.update(ts, snapshot, trades)
        bid = next((o.price for o in snapshot.bids if o.owner == 'market'), None)
        ask = next((o.price for o in snapshot.asks if o.owner == 'market'), None)
        if bid is None or ask is None or bid >= ask or not self.features.ready():
            for order_id, order in self.orders.items():
                self._cancel(order_id, order)
            return
        x = self.features.vector(ts)
        pred = INTERCEPT + sum(c * v for c, v in zip(COEF, x))
        fair = (bid + ask) / 2 + self.skew_k * pred
        prices = {Side.BUY: min(bid + self.improve, floor(fair - self.edge), ask - 1),
                  Side.SELL: max(ask - self.improve, ceil(fair + self.edge), bid + 1)}
        spread = ask - bid
        exit_side = None
        if self.exit_inventory and abs(self.inventory) >= self.exit_inventory:
            if self.inventory > 0 and pred <= -spread:
                exit_side = Side.SELL
            elif self.inventory < 0 and pred >= spread:
                exit_side = Side.BUY
        # +1: pull the ask (pred up), -1: pull the bid, 0: none.
        pull_sign = 0
        if self.pull_theta and abs(pred) > self.pull_theta:
            pull_sign = 1 if pred > 0 else -1
            if self.pull_mode == "flip":
                pull_sign = -pull_sign
            elif self.pull_mode == "random":
                if not self.episode_sign:
                    self.rng = (self.rng * 1103515245 + 12345) % 2147483648
                    self.episode_sign = 1 if self.rng >> 16 & 1 else -1
                pull_sign = self.episode_sign
        else:
            self.episode_sign = 0
        for side in (Side.BUY, Side.SELL):
            sign = 1 if side == Side.BUY else -1
            existing = [(key, order) for key, order in self.orders.items() if order[0] == side]
            capacity = self.max_position - sign * self.inventory - sum(order[2] for _, order in existing)
            pulled = pull_sign == -sign
            if side == exit_side:
                # Clear passive orders on the unwind side so their reservation frees room for the IOC.
                for order_id, order in existing:
                    self._cancel(order_id, order)
                if not any(order[3] or order[4] for _, order in existing):
                    touch = bid if side == Side.SELL else ask
                    quantity = min(abs(self.inventory), capacity)
                    if quantity > 0:
                        order_id = self.send_order(OrderRequest(side=side, price=touch,
                            quantity=quantity, order_type=OrderType.IOC))
                        self.orders[order_id] = [side, touch, quantity, False, True, False, False]
                continue
            if pulled and self.pull_action == 'shrink':
                for order_id, order in existing:
                    if sign * self.inventory >= self.max_position:
                        self._cancel(order_id, order)
                    elif not (order[3] or order[4] or order[6]):
                        keep = max(1, int(order[2] * self.shrink_frac))
                        if keep < order[2]:
                            # Reservation keeps the old size until MODIFIED confirms the reduction.
                            self.modify_order(order_id, keep)
                            order[6] = True
                continue
            targets = [] if pulled else [prices[side] - sign * level for level in range(self.ladder_levels)]
            for order_id, order in existing:
                if (order[1] not in targets or sign * self.inventory >= self.max_position):
                    self._cancel(order_id, order)
            if any(order[3] or order[4] for _, order in existing) or len(existing) >= self.max_orders:
                continue
            for price in targets:
                if capacity <= 0 or price <= 0:
                    break
                if self.ladder_levels == 1:
                    quantity = min(self.lot_size, capacity)
                else:
                    resting = sum(order[2] for _, order in existing if order[1] == price)
                    quantity = min(self.ladder_lot - resting, capacity)
                    if quantity <= 0:
                        continue
                order_id = self.send_order(OrderRequest(side=side, price=price,
                    quantity=quantity, order_type=OrderType.LIMIT))
                self.orders[order_id] = [side, price, quantity, False, False, False, False]
                capacity -= quantity

    def on_private_order_update(self, event):
        order = self.orders.get(event.order_id)
        if order is None:
            return
        if event.status == OrderStatus.ACCEPTED:
            order[5] = True
        elif event.status == OrderStatus.MODIFIED:
            order[2] = event.remaining_quantity
            order[6] = False
        elif event.status == OrderStatus.REJECTED and order[5]:
            # A rejected modify leaves the accepted order live with its current remaining size.
            order[2] = event.remaining_quantity
            order[6] = False
            return
        if event.status in (OrderStatus.PARTIALLY_FILLED, OrderStatus.FILLED):
            self.inventory += event.filled_quantity * (1 if order[0] == Side.BUY else -1)
            order[2] = event.remaining_quantity
        if event.status in (OrderStatus.FILLED, OrderStatus.CANCELED, OrderStatus.REJECTED):
            self.orders.pop(event.order_id)
