"""Streaming short-history trade predictor. No orders are submitted.

Call update(timestamp_us, public_trades); after two seconds it returns probabilities
for aggressive activity in (now+5ms, now+105ms]. All market takers are an anonymous
bot proxy. Unfilled IOC requests are invisible and are not prediction targets.
"""
from array import array
from collections import deque
from math import exp, log1p

from simulator.strategy import BaseStrategy


class TradeHistoryPredictor(BaseStrategy):
    MODEL_KIND = 'logistic'
    MODEL_ARTIFACT = None
    COLLECT = False
    RECORD_PREDICTIONS = True
    SAMPLE_US = 10000
    LOOKBACK_US = 2000000
    DELAY_US = 5000
    HORIZON_US = 100000
    FEATURE_NAMES = (
        'last_sign', 'log_age_ms', 'recent_count',
        *tuple(name + '_' + str(width) for width in (20000, 100000, 500000, 2000000)
               for name in ('buy_count', 'sell_count', 'log_buy_volume', 'log_sell_volume')),
        *tuple(name + '_' + str(lag) for lag in range(8)
               for name in ('sign', 'log_size', 'log_gap_ms', 'price_change')),
    )

    def __init__(self, MODEL_KIND='logistic'):
        super().__init__()
        if MODEL_KIND not in ('constant', 'markov', 'logistic', 'tree'):
            raise ValueError('Unknown model kind')
        self.MODEL_KIND = MODEL_KIND
        self.window = deque()
        self.recent = deque(maxlen=9)
        self.started_us = None
        self.last_us = None
        self.bucket = None
        self.latest = None
        self.sample_times = array('q')
        self.information_starts = array('q')
        self.feature_rows = array('d')
        self.probability_rows = array('d')
        self.trade_events = array('d')

    def update(self, now, trades):
        if self.last_us is not None and now < self.last_us:
            raise ValueError('Trade callbacks must be chronological')
        self.last_us = now
        if self.started_us is None:
            self.started_us = now
        grouped = {}
        for trade in trades:
            if trade.taker_owner != 'market':
                continue
            if trade.timestamp_us > now or trade.timestamp_us < self.started_us:
                raise ValueError('Trade timestamp outside observed callback history')
            sign = 1 if trade.book_side == 'ask' else -1
            key = trade.taker_order_id
            if key not in grouped:
                grouped[key] = [trade.timestamp_us, sign, 0, 0.]
            row = grouped[key]
            if row[0] != trade.timestamp_us or row[1] != sign:
                raise ValueError('One taker has inconsistent time or side')
            row[2] += trade.quantity
            row[3] += trade.price * trade.quantity
        for timestamp, sign, quantity, value in grouped.values():
            event = (timestamp, sign, quantity, value / quantity)
            self.window.append(event)
            self.recent.append(event)
            if self.COLLECT or self.RECORD_PREDICTIONS:
                self.trade_events.extend(event)
        while self.window and self.window[0][0] <= now - self.LOOKBACK_US:
            self.window.popleft()
        if now - self.started_us < self.LOOKBACK_US or now // self.SAMPLE_US == self.bucket:
            return self.latest
        self.bucket = now // self.SAMPLE_US
        x = self.features(now)
        information_start = max(self.started_us, now - self.LOOKBACK_US)
        if self.recent:
            information_start = min(information_start, self.recent[0][0])
        if self.COLLECT:
            self.sample_times.append(now)
            self.information_starts.append(information_start)
            self.feature_rows.extend(x)
        if self.MODEL_ARTIFACT is not None:
            p = self.predict_proba(x)
            self.latest = {'timestamp_us': now, 'p_buy': p[1] + p[3],
                           'p_sell': p[2] + p[3], 'p_any': 1. - p[0], 'classes': p}
            if self.RECORD_PREDICTIONS and not self.COLLECT:
                self.sample_times.append(now)
                self.information_starts.append(information_start)
                self.probability_rows.extend(p)
        return self.latest

    def features(self, now):
        recent = list(self.recent)
        last = recent[-1] if recent else None
        x = [last[1] if last else 0,
             log1p((now - last[0]) / 1000.) if last else log1p((now - self.started_us) / 1000.),
             min(8, len(recent))]
        for width in (20000, 100000, 500000, 2000000):
            bc = sc = bv = sv = 0
            for timestamp, sign, quantity, _ in self.window:
                if timestamp > now - width:
                    if sign > 0:
                        bc += 1
                        bv += quantity
                    else:
                        sc += 1
                        sv += quantity
            x.extend((bc, sc, log1p(bv), log1p(sv)))
        for lag in range(8):
            index = len(recent) - 1 - lag
            if index < 0:
                x.extend((0, 0., 0., 0.))
            else:
                timestamp, sign, quantity, price = recent[index]
                previous = recent[index - 1] if index > 0 else None
                x.extend((sign, log1p(quantity),
                          log1p((timestamp - previous[0]) / 1000.) if previous else 0.,
                          price - previous[3] if previous else 0.))
        return x

    def predict_proba(self, x):
        model = self.MODEL_ARTIFACT
        if model['kind'] == 'constant':
            return list(model['probabilities'])
        if model['kind'] == 'markov':
            return list(model['probabilities'][int(x[0]) + 1])
        if model['kind'] == 'logistic':
            scores = [intercept + sum(c * value for c, value in zip(coef, x))
                      for intercept, coef in zip(model['intercept'], model['coef'])]
            peak = max(scores)
            weights = [exp(score - peak) for score in scores]
            total = sum(weights)
            return [value / total for value in weights]
        node = 0
        while model['left'][node] != -1:
            node = (model['left'][node] if x[model['feature'][node]] <= model['threshold'][node]
                    else model['right'][node])
        return list(model['probabilities'][node])

    def on_order_book_change(self, snapshot, trades):
        self.update(self.now_us(), trades)

    def on_private_order_update(self, event):
        pass
