"""Maximum PnL a perfect-foresight strategy earns on a tape, measured by the real simulator.

The exact global optimum over every possible strategy is not computable: our
orders change the shared book, its FIFO queues and every later match. This tool
builds the best perfect-foresight strategy it can and runs it through the actual
`ExchangeSimulator` with the competition settings. The reported PnL is the
engine's own result, so it is achievable by construction.

1. Replay the tape market-only with the engine's matching rules and collect every
   opportunity a strategy has:
   * taker slots: book depth at every activation window (callback + 5 ms) that is
     reachable from a callback, wherever the touch prices change;
   * maker fills: for every market taker, the volume that reaches a resting order
     of ours at each price we could rest at. These prices are each level the taker
     consumed (behind that level's FIFO frontier, so earlier takers never reach
     the order), its own limit for an unfilled remainder, and one tick inside the
     spread.
2. Backward DP over inventory -L..L in exact integer ticks. The terminal value is
   the simulator's sweep markout of the final book.
3. A closed-loop oracle strategy runs inside the simulator. Every decision
   maximises the value function at the actual (not planned) inventory. Each maker
   order is sent as late as its planned fill allows, trimmed with `modify` 5 ms
   before its taker and cancelled afterwards. A guard IOC pulls any overshoot back
   inside +-L.
4. Our fills displace market queue volume, so some planned fills fall short. Each
   iteration caps those opportunities at what actually filled, then re-plans and
   reruns. The best simulator PnL is the answer.

Usage:
    uv run python max_gain.py data/archive/round1_ARCHIVED_DO_NOT_USE.csv --output /tmp/max_gain.json
"""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import shutil
import tempfile
import time
from bisect import bisect_right
from collections import defaultdict, deque
from pathlib import Path

import numpy as np

from simulator.models import OrderRequest, OrderStatus, OrderType, Side
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy

CONFIG = dict(order_accept_delay_ms=5, public_depth=20, max_position=100,
              max_potential_position=1000, position_breach_penalty_per_second=10000)
LATENCY_US = CONFIG['order_accept_delay_ms'] * 1000
HEADER = ['Time', 'Operation', 'OrderId', 'Side', 'Volume', 'Price', 'Lifespan']
NEG = -(1 << 60)
TAKER, MAKER = 0, 1


# --------------------------------------------------------------------------- tape

def replay_tape(path: Path, depth_lots: int = 2000, max_levels: int = 12, dense_windows=()) -> dict:
    """Market-only replay with the engine's price-time matching; returns DP opportunities.

    `taker_slots`: (event i, callback c, bids, asks). The book before event i is
    hit by an order sent at the callback after event c (T[c] + 5 ms lands in
    (T[i-1], T[i]]). Depth is a list of (price, qty), best first.

    `maker_opps`: (taker event k, our side +1 buy / -1 sell, alts). Each alt is
    (price, R, ready_us, callback, beyond, fifo). An order of ours activated at
    `ready_us` (sent at `callback`) is reached by R lots of taker k and by no
    earlier taker. `beyond` is the part of R arriving from deeper levels or the
    unfilled remainder; `fifo` lists (insert_us, qty) of the market orders behind
    us that taker k consumed at that level, oldest first.
    """
    with open(path, newline='', encoding='utf-8') as stream:
        reader = csv.reader(stream)
        header = next(reader)
        if header != HEADER:
            raise ValueError(f'Unexpected CSV header {header}')
        rows = list(reader)
    n = len(rows)
    T = np.fromiter((int(round(float(r[0]) * 1_000_000)) for r in rows), np.int64, n)
    if np.any(np.diff(T) < 0):
        raise ValueError('Tape time decreases')
    prices = [int(r[5]) for r in rows if r[1] == 'Insert']
    P0 = min(prices) - 1
    NP = max(prices) - P0 + 2
    queues = {1: [deque() for _ in range(NP)], -1: [deque() for _ in range(NP)]}  # 1 bids, -1 asks
    qty = {1: np.zeros(NP, np.int64), -1: np.zeros(NP, np.int64)}
    frontier = {1: np.full(NP, -1, np.int64), -1: np.full(NP, -1, np.int64)}
    orders: dict[str, list] = {}
    best_bid = np.full(n, -1, np.int64)
    best_ask = np.full(n, -1, np.int64)
    last_trade = None

    def best(side):
        nz = np.flatnonzero(qty[side])
        if len(nz) == 0:
            return -1
        return int(nz[-1]) if side == 1 else int(nz[0])

    def depth(side):
        out, cum = [], 0
        levels = np.flatnonzero(qty[side])
        if side == 1:
            levels = levels[::-1]
        for lv in levels[:max_levels]:
            q = int(qty[side][lv])
            out.append((int(lv) + P0, q))
            cum += q
            if cum >= depth_lots:
                break
        return out

    dense = np.zeros(n, dtype=bool)
    for lo, hi in dense_windows:
        dense[np.searchsorted(T, lo):np.searchsorted(T, hi, side="right")] = True
    last_slot_us = -10**18
    group_start = np.r_[True, T[1:] != T[:-1]]
    taker_slots, maker_opps = [], []
    last_prices = None
    bb = ba = -1
    for i, row in enumerate(rows):
        t = int(T[i])
        if group_start[i] and i > 0 and bb >= 0 and ba >= 0 and ((bb, ba) != last_prices or (dense[i] and t - last_slot_us >= LATENCY_US)):
            c = bisect_right(T, t - LATENCY_US) - 1
            if c >= 0 and T[c] > T[i - 1] - LATENCY_US:
                taker_slots.append((i, c, depth(1), depth(-1)))
                last_prices = (bb, ba)
                last_slot_us = t
        if row[1] == 'Insert':
            oid, side, v, p = row[2], (1 if row[3] == 'B' else -1), int(row[4]), int(row[5]) - P0
            if row[3] not in 'AB' or row[6] not in ('G', 'F') or v <= 0:
                raise ValueError(f'Bad insert on CSV row {i + 2}')
            ioc = row[6] == 'F'
            opp = -side
            touched = []  # (level, [(insert_us, qty)], exhausted)
            while v > 0:
                lv = best(opp)
                if lv < 0 or (side == 1 and lv > p) or (side == -1 and lv < p):
                    break
                q = queues[opp][lv]
                cons = []
                while v > 0 and q:
                    o = q[0]
                    m = min(v, o[2])
                    o[2] -= m
                    v -= m
                    qty[opp][lv] -= m
                    cons.append((o[4], m))
                    last_trade = lv + P0
                    if o[2] == 0:
                        q.popleft()
                        del orders[o[3]]
                touched.append((lv, cons, len(q) == 0))
            if touched:
                alts = _maker_alternatives(rows, T, i, t, opp, p, v, touched, frontier, best_bid, best_ask, P0)
                if alts:
                    maker_opps.append((i, opp, alts))
                for lv, cons, exhausted in touched:
                    frontier[opp][lv] = t if exhausted else cons[-1][0]
                if v > 0:  # the remainder reached every empty level up to its limit
                    lo, hi = (touched[-1][0] + 1, p) if opp == -1 else (p, touched[-1][0] - 1)
                    frontier[opp][lo:hi + 1] = t
            if v > 0 and not ioc:
                if oid in orders:
                    raise ValueError(f'Order id {oid} inserted while still resting')
                o = [side, p, v, oid, t]
                orders[oid] = o
                queues[side][p].append(o)
                qty[side][p] += v
        elif row[1] == 'Cancel':
            o = orders.pop(row[2], None)
            if o is not None:
                queues[o[0]][o[1]].remove(o)
                qty[o[0]][o[1]] -= o[2]
        else:
            raise ValueError(f'Unsupported operation on CSV row {i + 2}')
        b, a = best(1), best(-1)
        bb = b + P0 if b >= 0 else -1
        ba = a + P0 if a >= 0 else -1
        best_bid[i], best_ask[i] = bb, ba
    return dict(T=T, taker_slots=taker_slots, maker_opps=maker_opps, best_bid=best_bid, best_ask=best_ask,
                final=dict(bids=depth(1), asks=depth(-1), last_trade=last_trade))


def _maker_alternatives(rows, T, i, t, opp, limit, remainder, touched, frontier, best_bid, best_ask, P0):
    n = len(T)
    alts = []
    level_volume = [sum(m for _, m in cons) for _, cons, _ in touched]
    # (a) each consumed level: activate just after that level's frontier order was inserted
    for li, (lv, cons, _) in enumerate(touched):
        fr = int(frontier[opp][lv])
        c = bisect_right(T, fr - LATENCY_US) if fr >= 0 else 0
        if c >= n:
            continue
        ready = int(T[c]) + LATENCY_US
        if ready > t:
            continue
        beyond = sum(level_volume[li + 1:]) + remainder
        fifo = [(it, m) for it, m in cons if it >= ready]
        R = sum(m for _, m in fifo) + beyond
        j = int(np.searchsorted(T, ready, 'left')) - 1
        price = lv + P0
        if R <= 0 or (j >= 0 and not _rests(opp, price, best_bid[j], best_ask[j])):
            continue
        alts.append((price, R, ready, c, beyond, fifo))
    # (b) prices with no queue at all, entered at the last possible callback
    c = bisect_right(T, t - LATENCY_US) - 1
    if c < 0:
        return alts
    ready = int(T[c]) + LATENCY_US
    j = int(np.searchsorted(T, ready, 'left')) - 1
    if j < 0:
        return alts
    cands = []
    inside = touched[0][0] + P0 + (-1 if opp == -1 else 1)
    if best_bid[j] >= 0 and best_ask[j] >= 0 and best_bid[j] < inside < best_ask[j]:
        cands.append((inside, sum(level_volume) + remainder))
    if remainder > 0 and limit != touched[-1][0] and _rests(opp, limit + P0, best_bid[j], best_ask[j]):
        cands.append((limit + P0, remainder))
    for price, R in cands:
        # nothing else may reach or join ahead at an empty price between activation and the taker
        clash = False
        for e in range(j + 1, i):
            r = rows[e]
            if r[1] != 'Insert':
                continue
            pr = int(r[5])
            if (opp == -1 and r[3] == 'B' and pr >= price) or (opp == 1 and r[3] == 'A' and pr <= price) \
                    or (opp == -1 and r[3] == 'A' and pr <= price) or (opp == 1 and r[3] == 'B' and pr >= price):
                clash = True
                break
        if not clash:
            alts.append((price, R, ready, c, R, []))
    return alts


def _rests(our_side, price, bid, ask):
    """Whether our limit order at `price` would rest instead of crossing."""
    return bid < price if our_side == -1 else (ask < 0 or ask > price)


# --------------------------------------------------------------------------- DP

def _wmax_back(G, V):
    """out[i] = max(G[max(0, i - V) .. i])."""
    V = min(V, len(G) - 1)
    out = G.copy()
    span = 1
    while span * 2 <= V + 1:
        out[span:] = np.maximum(out[span:], out[:-span])
        span *= 2
    r = V + 1 - span
    if r > 0:
        res = out.copy()
        res[r:] = np.maximum(out[r:], out[:-r])
        return res
    return out


def _wmax_fwd(G, V):
    """out[i] = max(G[i .. i + V])."""
    return _wmax_back(G[::-1], V)[::-1].copy()


def build_ops(tape, caps=None):
    """Time-ordered DP operations; a slot before event i sorts before a taker at event i."""
    caps = caps or {}
    ops = [(2 * i, TAKER, (c, bids, asks)) for i, c, bids, asks in tape['taker_slots']]
    ops += [(2 * k + 1, MAKER, (side, alts, k)) for k, side, alts in tape['maker_opps']]
    ops.sort(key=lambda op: op[0])
    for j, (key, kind, data) in enumerate(ops):
        if kind == MAKER and any((j, a) in caps for a in range(len(data[1]))):
            side, alts, k = data
            alts = [(p, min(R, caps.get((j, a), R)), *rest) for a, (p, R, *rest) in enumerate(alts)]
            ops[j] = (key, kind, (side, alts, k))
    return ops


def terminal_values(final, L):
    """Simulator markout of inventory -L..L against the final market book."""
    out = np.zeros(2 * L + 1, np.int64)
    for idx, inv in enumerate(range(-L, L + 1)):
        if inv == 0:
            continue
        rem, value, last = abs(inv), 0, final['last_trade']
        for p, q in (final['bids'] if inv > 0 else final['asks']):
            f = min(rem, q)
            value += f * p
            last = p
            rem -= f
            if rem == 0:
                break
        value += rem * last
        out[idx] = value if inv > 0 else -value
    return out


def backward(ops, final, L):
    """store[j][I + L] = best cash-to-go before op j holding I (exact integers).

    Buying q at p maps V(I) to max V(I + q) - p q, a sliding-window max of V - pI.
    Book levels compose in any order because cheaper lots are always used first.
    A maker op uses exactly one of its alternatives, since resting at a shallower
    level starves the deeper ones.
    """
    I = np.arange(-L, L + 1, dtype=np.int64)
    V = terminal_values(final, L)
    store = np.empty((len(ops) + 1, 2 * L + 1), np.int64)
    store[len(ops)] = V
    for j in range(len(ops) - 1, -1, -1):
        _, kind, data = ops[j]
        if kind == TAKER:
            _, bids, asks = data
            buy = V
            for p, q in asks:
                buy = np.maximum(buy, _wmax_fwd(buy - p * I, q) + p * I)
            sell = V
            for p, q in bids:
                sell = np.maximum(sell, _wmax_back(sell - p * I, q) + p * I)
            V = np.maximum(buy, sell)
        else:
            side, alts, _ = data
            W = V
            for p, R, *_ in alts:
                window = _wmax_fwd if side == 1 else _wmax_back
                W = np.maximum(W, window(V - p * I, R) + p * I)
            V = W
        store[j] = V
    return store


def best_take(Vn, inv, bids, asks, L):
    """(signed qty, limit price) maximising cash + Vn walking the given depth."""
    base = max(-L, min(L, inv))
    best_v, best = Vn[base + L], (0, None)
    for sign, levels in ((1, asks), (-1, bids)):
        q = cash = 0
        for p, avail in levels:
            take = min(avail, (L - base if sign == 1 else L + base) - q)
            if take <= 0:
                break
            qs = np.arange(q + 1, q + take + 1)
            vals = Vn[base + sign * qs + L] - sign * (cash + p * (qs - q))
            m = int(np.argmax(vals))
            if vals[m] > best_v:
                best_v, best = vals[m], (sign * int(qs[m]), p)
            q += take
            cash += p * take
    if inv > L and best[0] > L - inv:      # outside the band: at least return to it
        best = (L - inv, None)
    if inv < -L and best[0] < -L - inv:
        best = (-L - inv, None)
    return best


def best_make(Vn, inv, side, price, cap, L):
    if not -L <= inv <= L:
        return 0
    xmax = min(cap, L - inv if side == 1 else L + inv)
    if xmax <= 0:
        return 0
    xs = np.arange(0, xmax + 1)
    vals = Vn[inv + side * xs + L] - side * price * xs
    return int(xs[int(np.argmax(vals))])


def forward_plan(ops, store, L):
    """Open-loop optimal path: per op the signed taker qty or (maker qty, alternative)."""
    inv = 0
    qty = np.zeros(len(ops), np.int64)
    alt = np.zeros(len(ops), np.int64)
    for j, (_, kind, data) in enumerate(ops):
        Vn = store[j + 1]
        if kind == TAKER:
            q, _ = best_take(Vn, inv, data[1], data[2], L)
            qty[j] = q
            inv += q
        else:
            side, alts, _ = data
            best_v = Vn[inv + L]
            for a, (p, R, *_) in enumerate(alts):
                x = best_make(Vn, inv, side, p, R, L)
                v = Vn[inv + side * x + L] - side * p * x
                if x and v > best_v:
                    best_v, qty[j], alt[j] = v, x, a
            inv += side * int(qty[j])
    return qty, alt


# --------------------------------------------------------------------------- oracle

class Oracle(BaseStrategy):
    """Closed-loop perfect-foresight strategy driven by the DP value function."""

    def __init__(self, ops, store, T, L, plan_qty, plan_alt):
        super().__init__()
        self.ops, self.store, self.L = ops, store, L
        self.send_at = defaultdict(list)
        self.adjust_at = defaultdict(list)
        self.cancel_at = defaultdict(list)
        self.cap, self.price = {}, {}
        self.trimmable = set()
        self.plan = plan_qty.copy()
        self.fenwick = np.zeros(len(ops) + 1, np.int64)  # unsent planned inventory change by op index
        for j, (_, kind, data) in enumerate(ops):
            if kind == TAKER:
                self.send_at[data[0]].append(j)
            elif self.plan[j]:
                side, alts, k = data
                p, R, ready, c, beyond, fifo = alts[plan_alt[j]]
                self.price[j] = p
                # send as late as the planned fill allows: shorter rest, fewer stray fills
                tau = int(T[k])
                if beyond < self.plan[j]:
                    acc = beyond
                    for it, m in reversed(fifo):
                        acc += m
                        if acc >= self.plan[j]:
                            tau = it
                            break
                c_late = bisect_right(T, tau - LATENCY_US) - 1
                cap = R
                if c_late > c:
                    c = c_late
                    cap = min(R, beyond + sum(m for it, m in fifo if it >= int(T[c]) + LATENCY_US))
                self.cap[j] = cap
                self.send_at[c].append(j)
                a = bisect_right(T, int(T[k]) - LATENCY_US) - 1
                if a > c:
                    self.adjust_at[a].append(j)
                    self.trimmable.add(j)
            if self.plan[j]:
                self._fw_add(j, self._signed(j, self.plan[j]))
        self.idx = -1
        self.inv = 0
        self.orders: dict[str, dict] = {}
        self.by_op: dict[int, str] = {}
        self.outcome: dict[int, tuple[int, int]] = {}
        self.stats = defaultdict(int)
        self.last_bid = self.last_ask = None

    def _signed(self, j, x):
        return int(x) if self.ops[j][1] == TAKER else int(x) * self.ops[j][2][0]

    def _fw_add(self, j, v):
        i = j + 1
        while i < len(self.fenwick):
            self.fenwick[i] += v
            i += i & -i

    def _fw_prefix(self, j):
        s, i = 0, j
        while i > 0:
            s += self.fenwick[i]
            i -= i & -i
        return int(s)

    def _consume_plan(self, j):
        if self.plan[j]:
            self._fw_add(j, -self._signed(j, self.plan[j]))
            self.plan[j] = 0

    def _predict(self, key, j, exclude=None):
        """Inventory expected just before op j: actual + resting/in-flight + still-unsent plan."""
        s = self.inv
        for oid, o in self.orders.items():
            if oid != exclude and o['key'] < key:
                s += o['sign'] * o['rem']
        return s + self._fw_prefix(j)

    def _track(self, oid, **fields):
        self.orders[oid] = dict(filled=0, canceling=False, adjusted=False, **fields)

    def on_order_book_change(self, snapshot, trades):
        self.idx += 1
        i = self.idx
        if snapshot.bids:
            self.last_bid = snapshot.bids[0].price
        if snapshot.asks:
            self.last_ask = snapshot.asks[0].price
        for oid in self.cancel_at.pop(i, ()):
            o = self.orders.get(oid)
            if o is not None and o['rem'] > 0 and not o['canceling']:
                self.cancel_order(oid)
                o['canceling'] = True
        for j in self.adjust_at.pop(i, ()):
            oid = self.by_op.get(j)
            o = self.orders.get(oid)
            if o is None or o['canceling'] or o['rem'] <= 0:
                continue
            side = self.ops[j][2][0]
            want = best_make(self.store[j + 1], self._predict(o['key'], j, exclude=oid), side,
                             self.price[j], o['rem'], self.L)
            if want == 0:
                self.cancel_order(oid)
                o['canceling'] = o['adjusted'] = True
            elif want < o['rem']:
                self.modify_order(oid, want)
        for j in self.send_at.pop(i, ()):
            key, kind, data = self.ops[j]
            if kind == TAKER:
                self._consume_plan(j)
                q, limit = best_take(self.store[j + 1], self._predict(key, j), data[1], data[2], self.L)
                if q == 0:
                    continue
                if limit is None:
                    limit = 1 if q < 0 else 10 ** 9
                oid = self.send_order(OrderRequest(side=Side.BUY if q > 0 else Side.SELL, price=limit,
                                                   quantity=abs(q), order_type=OrderType.IOC))
                self._track(oid, kind='take', key=key, sign=1 if q > 0 else -1, rem=abs(q))
            else:
                side, alts, k = data
                self._consume_plan(j)
                if j in self.trimmable:  # oversize now, trim to the exact need 5 ms before the taker
                    x = min(self.cap[j], 2 * self.L)
                else:
                    x = best_make(self.store[j + 1], self._predict(key, j), side, self.price[j], self.cap[j], self.L)
                if x <= 0:
                    continue
                oid = self.send_order(OrderRequest(side=Side.BUY if side == 1 else Side.SELL, price=self.price[j],
                                                   quantity=x, order_type=OrderType.LIMIT))
                self._track(oid, kind='make', key=key, sign=side, rem=x, k=k, j=j)
                self.by_op[j] = oid
                self.cancel_at[k].append(oid)

    def _guard(self):
        pending = sum(o['sign'] * o['rem'] for o in self.orders.values() if o['kind'] == 'guard')
        x = self.inv + pending
        if abs(x) <= self.L:
            return
        q = x - self.L if x > 0 else x + self.L
        side, price = (Side.SELL, (self.last_bid or 1) - 10) if q > 0 else (Side.BUY, (self.last_ask or 10 ** 9) + 10)
        oid = self.send_order(OrderRequest(side=side, price=max(1, price), quantity=abs(q), order_type=OrderType.IOC))
        self._track(oid, kind='guard', key=-1, sign=-1 if q > 0 else 1, rem=abs(q))
        self.stats['guard_lots'] += abs(q)

    def on_private_order_update(self, e):
        o = self.orders.get(e.order_id)
        if o is None:
            return
        st = e.status
        if st in (OrderStatus.PARTIALLY_FILLED, OrderStatus.FILLED):
            self.inv += o['sign'] * e.filled_quantity
            o['filled'] += e.filled_quantity
            o['rem'] = e.remaining_quantity
            self.stats[o['kind'] + '_lots'] += e.filled_quantity
            self._guard()
        elif st == OrderStatus.MODIFIED:
            o['rem'] = e.remaining_quantity
        elif st == OrderStatus.REJECTED:
            if e.message is not None:   # cancel of an order that already finished
                return
            if e.remaining_quantity > 0:  # modify rejected; order still rests
                o['rem'] = e.remaining_quantity
                return
            self.stats['rejected_' + o['kind']] += 1
            self.orders.pop(e.order_id)
            return
        if st in (OrderStatus.FILLED, OrderStatus.CANCELED):
            done = self.orders.pop(e.order_id)
            if done['kind'] == 'make' and not done['adjusted']:
                size = done['filled'] + (done['rem'] if st == OrderStatus.CANCELED else 0)
                self.outcome[done['j']] = (size, done['filled'])


# --------------------------------------------------------------------------- driver

def sha256(path: Path) -> str:
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def solve(csv_path: Path, iterations: int, L: int, caps=None, log=print):
    started = time.monotonic()
    tape = replay_tape(csv_path)
    log(f'tape: {len(tape["T"]):,} events, {len(tape["taker_slots"]):,} taker slots, '
        f'{len(tape["maker_opps"]):,} maker opportunities ({time.monotonic() - started:.0f}s)')
    caps = dict(caps or {})
    history, best = [], None
    for it in range(iterations):
        t0 = time.monotonic()
        ops = build_ops(tape, caps)
        store = backward(ops, tape['final'], L)
        plan_qty, plan_alt = forward_plan(ops, store, L)
        oracle = Oracle(ops, store, tape['T'], L, plan_qty, plan_alt)
        sim = ExchangeSimulator(oracle, SimulationConfig(**CONFIG))
        result = sim.run(csv_path)
        shortfall = 0
        for j, (size, filled) in oracle.outcome.items():
            if filled < size:
                key = (j, int(plan_alt[j]))
                caps[key] = min(caps.get(key, size), filled)
                shortfall += size - filled
        row = dict(iteration=it, planning_value=int(store[0][L]), simulator_pnl=result.pnl,
                   breach_penalty=result.breach_penalty, maker_shortfall_lots=shortfall,
                   capped_opportunities=len(caps), seconds=round(time.monotonic() - t0, 1),
                   fills=dict(oracle.stats))
        history.append(row)
        log(f'iteration {it}: planning value {row["planning_value"]:,}  simulator PnL {result.pnl:,.0f}  '
            f'penalty {result.breach_penalty:,.0f}  maker shortfall {shortfall:,} lots')
        if best is None or result.pnl > best['result']['pnl']:
            curve = sim.pnl_curve(result.pnl)
            best = dict(iteration=it, result=result.model_dump(mode='json'), planning_value=row['planning_value'],
                        pnl_at={str(s): _pnl_at(curve, s * 1_000_000) for s in (7200, 9600)},
                        capped_opportunities=len(caps))
        del store
    return best, history, time.monotonic() - started


def _pnl_at(curve, t_us):
    """Last sampled PnL at or before t_us (samples are 1 s apart)."""
    value = None
    for ts, pnl in curve:
        if ts > t_us:
            break
        value = pnl
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('data', type=Path, help='tape CSV or CSV.gz')
    parser.add_argument('--iterations', type=int, default=8, help='plan/replay rounds (default 8)')
    parser.add_argument('--band', type=int, default=100, help='inventory band the oracle keeps (default 100)')
    parser.add_argument('--output', type=Path, help='write the full JSON result here (refuses to overwrite)')
    args = parser.parse_args()
    if args.iterations < 1 or args.band < 1:
        parser.error('--iterations and --band must be positive')
    if args.output and args.output.exists():
        parser.error(f'{args.output} exists')
    engine = ExchangeSimulator.__module__
    if engine != 'simulator._engine_native':
        print(f'warning: running on {engine}; build the native engine for speed', flush=True)
    with tempfile.TemporaryDirectory(prefix='max-gain-') as tmp:
        data = args.data
        if data.suffix == '.gz':
            data = Path(tmp) / 'tape.csv'
            with gzip.open(args.data, 'rb') as src, data.open('wb') as dst:
                shutil.copyfileobj(src, dst)
        csv_hash = sha256(data)
        best, history, elapsed = solve(data, args.iterations, args.band, log=lambda m: print(m, flush=True))
    r = best['result']
    print()
    print(f'Maximum gain found: {r["pnl"]:,.2f}  (simulator PnL, iteration {best["iteration"]})')
    print(f'  cash {r["cash"]:,.0f}, final inventory {r["inventory"]}, penalty {r["breach_penalty"]:,.2f}, '
          f'{r["fills"]:,} filled orders, {r["traded_volume"]:,} lots')
    print(f'  planning-model value of that plan: {best["planning_value"]:,}')
    print(f'  PnL at 7200 s: {best["pnl_at"]["7200"]:,.0f}   at 9600 s: {best["pnl_at"]["9600"]:,.0f}')
    print(f'  {elapsed:.0f}s on {engine}')
    if args.output:
        payload = dict(max_gain=r['pnl'], best=best, iterations=history, settings=CONFIG, band=args.band,
                       csv_sha256=csv_hash, script_sha256=sha256(Path(__file__)), engine=engine,
                       elapsed_seconds=round(elapsed, 1))
        with args.output.open('x') as stream:
            json.dump(payload, stream, indent=1)
            stream.write('\n')


if __name__ == '__main__':
    main()
