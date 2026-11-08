"""Causal single-feature windows and fixed lifecycle/action responses."""
from collections import deque
from math import floor


class FeatureState:
    def __init__(self, feature='flow', window_us=100000, enter=.7, exit=.2,
                 max_active_us=500000, min_volume=20, response=1, reverse=0, delay_us=0):
        self.feature, self.window_us, self.enter, self.exit = feature, window_us, enter, exit
        self.max_active_us, self.min_volume = max_active_us, min_volume
        self.response, self.reverse, self.delay_us = response, reverse, delay_us
        self.active = [False, False]
        self.deadline, self.ready = [0, 0], [0, 0]
        self.last = None
        self.changes = []
        self.entries = self.active_us = self.cap_calls = self.pull_calls = self.improve_calls = 0
        self.reset_history()

    def reset_history(self):
        self.window, self.delayed = deque(), deque()
        self.sums = [0, 0, 0, 0, 0.0]
        self.origin = self.quote = None
        self.bid_since = self.ask_since = 0
        self.lag_mid = 0.0

    def step(self, now, bid, ask, B, A, bid_depth, ask_depth, volume, signed):
        gap = self.last is not None and now - self.last > 1000000
        if self.last is not None and any(self.active):
            self.active_us += now - self.last
        self.last = now
        valid = bool(bid and ask)
        self.changes = []
        if not valid or gap:
            self.reset_history()
        value, eligible = 0.0, False
        if valid:
            mid = (bid + ask) * .5
            ofi = touch = 0
            if self.origin is None:
                self.origin = self.bid_since = self.ask_since = now
                self.lag_mid = mid
            if self.quote is not None:
                b0, a0, B0, A0 = self.quote
                ofi = (bid >= b0) * B - (bid <= b0) * B0 - (ask <= a0) * A + (ask >= a0) * A0
                touch = int(bid != b0 or ask != a0)
                if bid != b0:
                    self.bid_since = now
                if ask != a0:
                    self.ask_since = now
            self.quote = (bid, ask, B, A)
            raw = 0.0
            if self.feature == 'touch':
                raw = (B - A) / (B + A)
            elif self.feature == 'depth':
                raw = (bid_depth - ask_depth) / (bid_depth + ask_depth)
            elif self.feature == 'microprice':
                raw = (ask * B + bid * A) / (B + A) - mid
            elif self.feature == 'age':
                ba, aa = now - self.bid_since, now - self.ask_since
                raw = (aa - ba) / (aa + ba + 1000)
            elif self.feature == 'spread':
                raw = ask - bid
            values = (volume, signed, ofi, touch, raw)
            self.window.append((now, values, mid))
            for i, x in enumerate(values):
                self.sums[i] += x
            while self.window and self.window[0][0] <= now - self.window_us:
                _, old, self.lag_mid = self.window.popleft()
                for i, x in enumerate(old):
                    self.sums[i] -= x
            total = self.sums[0]
            if self.feature == 'flow':
                value = self.sums[1] / total if total else 0.0
            elif self.feature == 'ofi':
                value = self.sums[2] / (B + A)
            elif self.feature == 'momentum':
                value = mid - self.lag_mid
            elif self.feature == 'burst':
                value = self.sums[3]
            else:
                value = self.sums[4] / len(self.window)
            eligible = not gap and now - self.origin >= self.window_us + self.delay_us
            if self.delay_us:
                self.delayed.append((now, value, total))
                cut = now - self.delay_us
                while len(self.delayed) > 1 and self.delayed[1][0] <= cut:
                    self.delayed.popleft()
                if self.delayed[0][0] <= cut:
                    _, value, total = self.delayed[0]
                else:
                    eligible = False
            eligible = eligible and total >= self.min_volume
        if self.reverse:
            value = -value
        self.value = value
        for i, direction in enumerate((1, -1)):
            x = value if self.feature in ('burst', 'spread') else direction * value
            if self.active[i]:
                reason = ('invalid_book' if not valid else 'gap' if gap else
                          'timeout' if now >= self.deadline[i] else 'recovered' if x <= self.exit else None)
                if reason:
                    self.active[i] = False
                    self.ready[i] = now + 20000
                    self.changes.append((i, False, reason))
                continue
            if eligible and now >= self.ready[i] and x >= self.enter:
                self.active[i] = True
                self.deadline[i] = now + self.max_active_us
                self.changes.append((i, True, 'entry'))
                if self.feature not in ('burst', 'spread') or i == 0:
                    self.entries += 1
        return self.active

    def threatened(self, sign):
        return self.active[0 if sign < 0 else 1]

    def target(self, sign, target, inventory, bid, ask):
        if not target or not self.threatened(sign):
            return target
        if self.feature == 'spread':
            moved = min(ask - 1, target + self.response) if sign > 0 else max(bid + 1, target - self.response)
            self.improve_calls += int(moved != target)
            return moved
        if self.response == 2 and sign * inventory >= 0:
            self.pull_calls += 1
            return 0
        return target

    def opening_cap(self, sign, inventory, other_exposure, cap):
        if self.feature == 'spread' or not self.threatened(sign):
            return cap
        reducing = max(0, -sign * inventory - other_exposure)
        allowed = reducing + (floor(max(0, cap - reducing) * .5) if self.response == 0 else 0)
        changed = min(cap, allowed)
        self.cap_calls += int(changed < cap)
        return changed

    def stats(self):
        return {'pattern_entries': self.entries, 'pattern_active_us_observed': self.active_us,
                'pattern_cap_changes': self.cap_calls, 'pattern_pure_open_pull_calls': self.pull_calls,
                'pattern_quote_improve_calls': self.improve_calls}
