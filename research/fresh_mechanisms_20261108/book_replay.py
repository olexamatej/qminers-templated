"""Minimal FIFO book replay of a tape CSV (offline diagnostics only, never used live).

replay(path, t_end) yields per row: (index, t_us, op, oid, side, vol, price, lifespan, fills, rem, b, pb, pa)
fills: (maker_oid, qty, price); rem: unfilled qty; b: Book after the row; pb/pa: best bid/ask before the row.
"""
import heapq
from collections import deque


class Book:
    def __init__(self):
        self.lv = ({}, {})          # 0 bids, 1 asks: price -> deque[[oid, qty]]
        self.h = ([], [])           # bids: -price heap; asks: price heap
        self.where = {}             # oid -> (side, price, entry list)

    def best(self, s):
        h = self.h[s]
        lv = self.lv[s]
        while h:
            p = -h[0] if s == 0 else h[0]
            q = lv.get(p)
            if q:
                return p
            heapq.heappop(h)
            lv.pop(p, None)
        return 0

    def depth(self, s, p):
        q = self.lv[s].get(p)
        return sum(e[1] for e in q) if q else 0

    def add(self, s, oid, p, qty):
        lv = self.lv[s]
        q = lv.get(p)
        if q is None:
            q = lv[p] = deque()
            heapq.heappush(self.h[s], -p if s == 0 else p)
        e = [oid, qty]
        q.append(e)
        self.where[oid] = (s, p, e)

    def cancel(self, oid):
        w = self.where.pop(oid, None)
        if w is None:
            return
        s, p, e = w
        e[1] = 0
        q = self.lv[s].get(p)
        if q is not None:
            while q and q[0][1] == 0:
                q.popleft()
            if not q:
                del self.lv[s][p]

    def take(self, s, p, qty):
        """Aggressor on side s (0 buy, 1 sell) with limit p; returns fills [(oid, q, price)]."""
        o = 1 - s
        fills = []
        while qty > 0:
            bp = self.best(o)
            if not bp or (s == 0 and bp > p) or (s == 1 and bp < p):
                break
            q = self.lv[o][bp]
            while q and qty > 0:
                e = q[0]
                if e[1] == 0:
                    q.popleft()
                    continue
                f = min(qty, e[1])
                e[1] -= f
                qty -= f
                fills.append((e[0], f, bp))
                if e[1] == 0:
                    q.popleft()
                    self.where.pop(e[0], None)
            if not q:
                del self.lv[o][bp]
        return fills, qty


def replay(path, t_end_s=3600.0):
    b = Book()
    with open(path) as fh:
        next(fh)
        for i, line in enumerate(fh):
            t, op, oid, side, vol, price, life = line.rstrip('\n').split(',')
            ts = float(t)
            if ts >= t_end_s:
                break
            tus = int(round(ts * 1e6))
            if op == 'Insert':
                s = 0 if side == 'B' else 1
                p = int(price)
                v = int(vol)
                pb, pa = b.best(0), b.best(1)
                fills, rem = b.take(s, p, v)
                if rem and life == 'G':
                    b.add(s, oid, p, rem)
                yield i, tus, 'I', oid, s, v, p, life, fills, rem, b, pb, pa
            else:
                b.cancel(oid)
                yield i, tus, 'C', oid, -1, 0, 0, '', None, 0, b, 0, 0
