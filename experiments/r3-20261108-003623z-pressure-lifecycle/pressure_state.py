"""Bounded online port of the two shipped pressure rules; parity checked against the toolbox."""
from collections import deque


class PressureState:
    def __init__(self, mode=1):
        self.mode = mode
        self.window = deque()
        self.volume = self.signed = 0
        self.origin = self.last = None
        self.active = [False, False]
        self.deadline = [0, 0]
        self.ready = [0, 0]
        self.changes = []

    def step(self, now, valid, volume, signed):
        gap = self.last is not None and now - self.last > 1_000_000
        self.last = now
        self.changes = []
        if not valid or gap:
            self.window.clear()
            self.volume = self.signed = 0
            self.origin = None
        if valid:
            if self.origin is None:
                self.origin = now
            self.window.append((now, volume, signed))
            self.volume += volume
            self.signed += signed
            while self.window and self.window[0][0] <= now - 100_000:
                _, v, s = self.window.popleft()
                self.volume -= v
                self.signed -= s
        ratio = self.signed / self.volume if self.volume else 0.0
        eligible = valid and not gap and now - self.origin >= 100_000 and self.volume >= 20
        if self.mode == 2:
            self.active = [bool(eligible and ratio >= 0.7), bool(eligible and ratio <= -0.7)]
            return self.active
        for i, direction in enumerate((1, -1)):
            x = direction * ratio
            if self.active[i]:
                reason = ('invalid_book' if not valid else 'gap' if gap else
                          'timeout' if now >= self.deadline[i] else 'recovered' if x <= 0.2 else None)
                if reason:
                    self.active[i] = False
                    self.ready[i] = now + 20_000
                    self.changes.append((i, False, reason))
                continue
            if eligible and now >= self.ready[i] and x >= 0.7:
                self.active[i] = True
                self.deadline[i] = now + 500_000
                self.changes.append((i, True, 'entry'))
        return self.active

    def opening_cap(self, sign, inventory, other_exposure, cap):
        i = 0 if sign < 0 else 1
        if self.mode == 3:
            i = 1 - i
        if self.active[i]:
            return min(cap, max(0, -sign * inventory - other_exposure))
        return cap
