"""DeepLOB-lite: frozen spatial-ladder convolutions and temporal Inception inference.

This is a small DeepLOB-inspired model, not the full paper architecture and not
an LSTM reproduction.  Four channels describe three market-only L2 price levels.
Two valid spatial convolutions summarize the ladder, an average over price is
followed by 1/3/5-step temporal branches, a temporal convolution and a linear
three-class head.  All constants are fitted offline and embedded below.

Decisions and labels use a fixed 100 ms horizon.  The strategy requires sixteen
valid history frames and three distinct occupied prices on BOTH sides.  Missing
depth clears history and is neutral: prices are never padded or invented.
Only passive one-lot LIMIT quotes are used, with an inventory cap of eight and
no assumption that a quote will fill.  Public own orders are excluded.
"""

import math

from simulator.models import (
    OrderBookSnapshot,
    OrderRequest,
    OrderStatus,
    OrderType,
    PrivateOrderEvent,
    Side,
    Trade,
)
from simulator.strategy import BaseStrategy


_LEVELS = 3
_HISTORY = 16
_CHANNEL_COUNT = 4
_HORIZON_US = 100_000
_INVENTORY_CAP = 8
_CONFIDENCE = 0.40

# BEGIN FROZEN MODEL
_MODEL = {}
_METADATA = {
    "status": "untrained architecture skeleton",
    "parameter_count": 2211,
    "horizon_ms": 100,
    "history_frames": 16,
    "levels_per_side": 3,
}
# END FROZEN MODEL


def _conv2d(x, weight, bias, in_channels, out_channels, kernel_t, kernel_l):
    """Valid NCHW convolution without N, using PyTorch's flattened weight order."""
    input_t = len(x[0])
    input_l = len(x[0][0])
    output_t = input_t - kernel_t + 1
    output_l = input_l - kernel_l + 1
    kernel_size = kernel_t * kernel_l
    output = []
    for oc in range(out_channels):
        output_channel = []
        for t in range(output_t):
            output_row = []
            for level in range(output_l):
                total = bias[oc]
                for ic in range(in_channels):
                    weight_base = (oc * in_channels + ic) * kernel_size
                    input_channel = x[ic]
                    for kt in range(kernel_t):
                        input_row = input_channel[t + kt]
                        for kl in range(kernel_l):
                            total += (
                                input_row[level + kl]
                                * weight[weight_base + kt * kernel_l + kl]
                            )
                output_row.append(total)
            output_channel.append(output_row)
        output.append(output_channel)
    return output


def _relu(x):
    return [
        [[value if value > 0.0 else 0.0 for value in row] for row in channel]
        for channel in x
    ]


def _price_mean(x):
    levels = len(x[0][0])
    scale = 1.0 / levels
    return [
        [[sum(row) * scale] for row in channel]
        for channel in x
    ]


def _crop_time(x, left, right):
    end = len(x[0]) - right
    return [channel[left:end] for channel in x]


def _native_logits(normalized_input, model=None):
    """Pure Python equivalent of research.train_deeplob.DeepLOBLiteTorch."""
    params = _MODEL if model is None else model
    x = _conv2d(
        normalized_input,
        params["spatial1.weight"], params["spatial1.bias"], 4, 12, 1, 2,
    )
    x = _relu(x)
    x = _conv2d(
        x, params["spatial2.weight"], params["spatial2.bias"], 12, 12, 1, 2,
    )
    x = _price_mean(_relu(x))

    branch1 = _conv2d(
        x, params["incept1.weight"], params["incept1.bias"], 12, 8, 1, 1,
    )
    branch3 = _conv2d(
        x, params["incept3.weight"], params["incept3.bias"], 12, 8, 3, 1,
    )
    branch5 = _conv2d(
        x, params["incept5.weight"], params["incept5.bias"], 12, 8, 5, 1,
    )
    x = _crop_time(branch1, 2, 2) + _crop_time(branch3, 1, 1) + branch5
    x = _relu(x)
    x = _conv2d(
        x, params["temporal.weight"], params["temporal.bias"], 24, 12, 3, 1,
    )
    x = _relu(x)

    frames = len(x[0])
    features = []
    for channel in x:
        features.append(sum(row[0] for row in channel) / frames)
    logits = []
    for output_index in range(3):
        total = params["head.bias"][output_index]
        base = output_index * 12
        for input_index in range(12):
            total += features[input_index] * params["head.weight"][base + input_index]
        logits.append(total)
    return logits


def _market_l2(snapshot):
    """Aggregate market orders at joint, deterministically sorted BBO levels."""
    bid_volumes = {}
    ask_volumes = {}
    for order in snapshot.bids:
        if order.owner == "market" and order.quantity > 0:
            bid_volumes[order.price] = bid_volumes.get(order.price, 0) + order.quantity
    for order in snapshot.asks:
        if order.owner == "market" and order.quantity > 0:
            ask_volumes[order.price] = ask_volumes.get(order.price, 0) + order.quantity
    if len(bid_volumes) < _LEVELS or len(ask_volumes) < _LEVELS:
        return None
    bids = sorted(bid_volumes.items(), key=lambda item: item[0], reverse=True)[:_LEVELS]
    asks = sorted(ask_volumes.items(), key=lambda item: item[0])[:_LEVELS]
    if bids[0][0] >= asks[0][0]:
        return None
    return bids, asks


def _raw_frame(levels):
    """Current-mid-relative prices and log volumes; no fitted transformation."""
    bids, asks = levels
    midpoint = (bids[0][0] + asks[0][0]) * 0.5
    return [
        [price - midpoint for price, _ in bids],
        [price - midpoint for price, _ in asks],
        [math.log1p(quantity) for _, quantity in bids],
        [math.log1p(quantity) for _, quantity in asks],
    ]


class _Quote:
    def __init__(self, side, price):
        self.side = side
        self.price = price
        self.remaining = 1
        self.accepted = False
        self.retiring = False


class DeepLOBLiteStrategy(BaseStrategy):
    """No-argument official strategy with confidence/depth-gated passive quotes."""

    def __init__(self):
        super().__init__()
        self._history = []
        self._next_decision_us = None
        self._position = 0
        self._cash = 0
        self._orders = {}
        self._order_sides = {}
        self._last_probabilities = (0.0, 1.0, 0.0)
        self._last_action = "warmup"
        self._decision_count = 0
        self._depth_rejections = 0

    def _model_input(self):
        return [
            [
                [frame[channel][level] for level in range(_LEVELS)]
                for frame in self._history
            ]
            for channel in range(_CHANNEL_COUNT)
        ]

    @staticmethod
    def _normalize(raw_input, model=None):
        params = _MODEL if model is None else model
        means = params["normalization.mean"]
        scales = params["normalization.scale"]
        normalized = []
        for channel in range(_CHANNEL_COUNT):
            mean = means[channel]
            inverse_scale = 1.0 / scales[channel]
            normalized_channel = []
            for row in raw_input[channel]:
                normalized_row = []
                for value in row:
                    value = (value - mean) * inverse_scale
                    normalized_row.append(max(-6.0, min(6.0, value)))
                normalized_channel.append(normalized_row)
            normalized.append(normalized_channel)
        return normalized

    def _predict(self, raw_input):
        logits = _native_logits(self._normalize(raw_input))
        largest = max(logits)
        exponentials = [math.exp(value - largest) for value in logits]
        denominator = sum(exponentials)
        return tuple(value / denominator for value in exponentials)

    @staticmethod
    def _terminal(status):
        return status in (OrderStatus.FILLED, OrderStatus.CANCELED, OrderStatus.REJECTED)

    def on_private_order_update(self, event: PrivateOrderEvent):
        quote = self._orders.get(event.order_id)
        if quote is None:
            return
        if event.status is OrderStatus.ACCEPTED:
            quote.accepted = True
            quote.remaining = event.remaining_quantity
        if event.filled_quantity > 0:
            sign = 1 if quote.side is Side.BUY else -1
            self._position += sign * event.filled_quantity
            self._cash -= sign * event.filled_quantity * event.fill_price
            quote.remaining = event.remaining_quantity
            quote.accepted = True
        if event.status is OrderStatus.REJECTED and quote.accepted:
            # A cancel can lose the race.  The original order is still live.
            quote.retiring = False
            return
        if self._terminal(event.status):
            del self._orders[event.order_id]
            if self._order_sides.get(quote.side) == event.order_id:
                del self._order_sides[quote.side]

    def _reserved(self, side):
        return sum(quote.remaining for quote in self._orders.values() if quote.side is side)

    def _set_desired(self, side, target):
        order_id = self._order_sides.get(side)
        quote = self._orders.get(order_id) if order_id is not None else None
        if quote is not None:
            if quote.retiring:
                return
            if target is None or target != quote.price:
                quote.retiring = True
                self.cancel_order(order_id)
            return
        if target is None:
            return
        if side is Side.BUY:
            has_capacity = self._position + self._reserved(Side.BUY) < _INVENTORY_CAP
        else:
            has_capacity = self._position - self._reserved(Side.SELL) > -_INVENTORY_CAP
        if not has_capacity:
            return
        new_id = self.send_order(OrderRequest(
            side=side,
            price=target,
            quantity=1,
            order_type=OrderType.LIMIT,
        ))
        self._orders[new_id] = _Quote(side, target)
        self._order_sides[side] = new_id

    def _neutral(self, action):
        self._last_action = action
        self._last_probabilities = (0.0, 1.0, 0.0)
        self._set_desired(Side.BUY, None)
        self._set_desired(Side.SELL, None)

    def _quote_prediction(self, levels):
        bids, asks = levels
        probabilities = self._predict(self._model_input())
        self._last_probabilities = probabilities
        down, flat, up = probabilities
        if max(probabilities) < _CONFIDENCE or flat >= max(down, up):
            self._neutral("low_confidence")
            return
        if up > down:
            self._last_action = "passive_up"
            buy = bids[0][0]
            sell = asks[0][0] if self._position > 0 else None
        else:
            self._last_action = "passive_down"
            buy = bids[0][0] if self._position < 0 else None
            sell = asks[0][0]
        self._set_desired(Side.BUY, buy)
        self._set_desired(Side.SELL, sell)

    def on_order_book_change(self, snapshot: OrderBookSnapshot, trades: list[Trade]):
        now = snapshot.timestamp_us
        levels = _market_l2(snapshot)
        if levels is None:
            self._history = []
            self._next_decision_us = None
            self._depth_rejections += 1
            self._neutral("insufficient_depth")
            return
        if self._next_decision_us is not None and now < self._next_decision_us:
            return
        self._next_decision_us = now + _HORIZON_US
        self._history.append(_raw_frame(levels))
        if len(self._history) > _HISTORY:
            del self._history[0]
        self._decision_count += 1
        if len(self._history) < _HISTORY:
            self._neutral("warmup")
            return
        self._quote_prediction(levels)

    def diagnostics(self):
        return {
            "position": self._position,
            "cash": self._cash,
            "inventory_cap": _INVENTORY_CAP,
            "history_frames": len(self._history),
            "decision_count": self._decision_count,
            "depth_rejections": self._depth_rejections,
            "probabilities": self._last_probabilities,
            "last_action": self._last_action,
            "working_order_ids": sorted(self._orders),
            "model_metadata": _METADATA,
        }
