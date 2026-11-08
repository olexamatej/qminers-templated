"""Round 4 synthesis: OPF and two-window FV with guarded surgical jump rides.

Fixed parameters selected through full-public-TRAIN ablations, combinations and
Bayesian search. Runtime decisions use only observed market events and fills.
Measured replay and parameter sensitivity: results/synthesis-round4.json.
"""

from math import ceil, floor, log1p, sqrt, tanh

from simulator.models import OrderRequest, OrderStatus, OrderType, Side
from simulator.strategy import BaseStrategy

_BUY = Side.BUY
_SELL = Side.SELL
_LIMIT = OrderType.LIMIT
_IOC = OrderType.IOC
_PART = OrderStatus.PARTIALLY_FILLED
_FILLED = OrderStatus.FILLED
_ACCEPTED = OrderStatus.ACCEPTED
_CANCELED = OrderStatus.CANCELED
_REJECTED = OrderStatus.REJECTED
# order kinds >= 8 are not passive quotes
_TAKE = 8
_UNWIND = 9
_RIDE = 12

# OPF windows: insert/cancel channels, taker flow, mid momentum (microseconds)
_OWIN = (50_000, 200_000, 1_000_000)
_TWIN = (50_000, 200_000, 1_000_000, 5_000_000)
_MWIN = (100_000, 1_000_000, 5_000_000, 20_000_000)
_NCH = 15   # 0-7 new orders by distance bucket, 8 clamps, 9-12 cancels by distance, 13-14 size-weighted joins


def _bucket(dist):
    """OPF channel of a new order `dist` ticks behind its own touch (negative = improving)."""
    if dist < 0:
        return 0
    if dist <= 3:
        return dist + 1
    if dist <= 5:
        return 5
    if dist <= 7:
        return 6
    return 7


class Round4Synthesis(BaseStrategy):
    """Baseline market maker driven by an order-placement fair-value forecast, plus full-size jump rides."""

    WIDE_SPREAD = 2
    WIDE_TH = 1.2
    WIDE_BUDGET = 2.0
    WIDE_OPF = 1.0
    WIDE_GATED = True
    WIDE_CAL = True
    WIDE_MODE = 0
    WIDE_REDUCE = False
    WIDE_FV = False
    WIDE_QTY = 100
    WIDE_COOL = 200000
    WIDE_TSL = 0
    WIDE_CONFIRM_US = 10000
    wide_direction = 0
    wide_since = 0

    MAX_POS = 100
    ORDER_SIZE = 200
    MAX_ORDERS = 5
    EDGE2 = 1.05              # spread >= 2 edge
    EDGE_INC = 0.0           # spread-1 edge on the side that increases |inventory|
    EDGE_RED = 0.0            # spread-1 edge on the side that reduces |inventory|
    MAX_IMPROVE = 1
    MAX_DEPTH = 2
    UNWIND_SLIP = 1
    FAIR_K = 0.5              # fair += FAIR_K * pred at spread 1 ...
    FAIR_K_S2 = 0.2           # ... and FAIR_K_S2 * pred at spread >= 2
    PULL_TH = 0.6             # pred beyond +-PULL_TH: do not quote the side about to be picked off
    ENTRY_U = -0.4            # fair shift on the reducing side while our best order there is off the touch
    ENTRY_ZLO = -0.6
    ENTRY_ZHI = -0.2

    # forecast blend: pred = W_BASE * baseline forecast + W_NEW * OPF / NP_SCALE
    W_BASE = 0.6
    W_NEW = 0.4
    NP_SCALE = 3.137          # OPF is in ticks of 1 s move; the baseline forecast runs ~1/3.1 of that

    # takes: IOC at the touch toward the forecast (spread 1 only)
    TAKE_TH = 0.8
    CT_FV = 0.25              # calm-state takes also count a quarter of the FV signal (gated takes count all of it)
    TAKE_MAX = 200
    TAKE_COOLDOWN_US = 200_000
    TSL_MIN_US = 70_000      # no take within this long after a mid change
    OPPQ_LO = 10              # no take when the taken touch has fewer market lots
    # online tail calibration of the take threshold
    CAL_LO = 0.6
    CAL_GAP_US = 100_000
    CAL_H_US = 1_000_000
    CAL_N = 300
    CAL_PRIOR_N = 300
    K_REF = 0.9
    CAL_RMIN = 0.3

    # volatility gate: realised mid variance over VG_WIN_US above VG_TH -> no quotes, reduce-only,
    # takes on VT_TH / VT_COOL_US with the FV signal added
    VG_WIN_US = 5_000_000
    VG_TH = 1.5
    VT_TH = 0.5
    VT_COOL_US = 5_000

    # jump rider (see _ride)
    RIDE_LOOKBACK_US = 100_000
    RIDE_MAX_EVENTS = 22
    RIDE_MIN_SPREAD = 3
    RIDE_MIN_MOVE = 2
    RIDE_TARGET = 1000
    RIDE_SLIP = 4
    RIDE_CONFIRM = 6
    RIDE_TIMEOUT_US = 20_000
    RIDE_EXIT_SLIP = 4
    RIDE_COOLDOWN_US = 300_000

    # baseline 1 s forecast (fitted on Round 1); feature order in _features
    COEF = (-0.4969608196657444, -0.027917168554150287, -0.09084097578997984, -0.11517430299487381,
            0.43562153012697463, 0.027968895359879217, -0.03477709884534332, -0.026156633141905822,
            0.013292012059221764, -0.004085914299221711, 0.023077924356528747, 0.010240556737941466,
            0.626835054663015, 0.41328340384310325, -0.04115717650323185, 0.006036818504825168,
            -0.009208442191697553, 0.02886173131199633, 0.5136937536321259, 0.03605437259061423,
            0.014984617138151858, 0.07217377186639358, -0.07558992574138662, 0.01439093740018231,
            0.006655522161163602)
    INTERCEPT = 0.03422616134086689
    TRIM_EV = 50_000
    TRIM_MID = 20_000
    # baseline R3 residual (fitted on a Round 3 prefix) and FV new-order-offset signal
    R3_WEIGHT = 0.5
    R3_COEF = (0.026902958334410483, 0.0, -0.03511508340124892, 0.04445107497682926, 0.12197569436626421,
               0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
    FV_WEIGHT = 0.5
    FV_COEF = (0.4193079484219739, 0.34333490820019996, 0.24374383622663864, 0.36231412149540165)

    # OPF coefficients (Round 4 fit, ladder steps excluded; spread 1 and spread >= 2). Layout:
    # channels 0-8 x 3 windows, taker flow x 4, mid momentum x 4, touch imbalance, channels 9-14 x 3, intercept.
    OPF_S1 = (0.226133, 0.233747, 0.0814333, 0.0679372, 0.0267239, 0.0104475, -0.0145315, 0.0055584, 0.0106625,
              -0.0247469, -0.0287104, 0.0205932, -0.0884234, -0.0150391, -0.0170876, -0.323324, -0.205391, 0.010214,
              -0.279662, -0.301892, -0.045673, -0.739876, -0.578584, 0.0243774, 0.326494, 0.154526, 0.0151519,
              1.14511, 0.198144, -0.478299, -0.0457059, -0.0768542, 0.0543418, 0.0259141, -0.0153656, 0.142237,
              -0.0142187, 0.000211261, -0.00846143, -0.0515583, -0.00719743, -0.00757283, -0.0672148, -0.0316676,
              -0.00148518, -0.0246447, -0.051557, -6.36342e-05, -0.00325399, -0.00481839, -0.00037111, -0.0588246,
              -0.0198104, 0.00406586, 0.00280358)
    OPF_S2 = (0.0546403, 0.252483, -0.0309028, 0.135663, 0.0823263, 0.000929458, -0.0497841, 0.0169365, 0.0172232,
              -0.152877, -0.00194006, 0.0233181, -0.254418, 0.0131903, 0.0168623, -0.247243, -0.147237, -0.000675488,
              -0.170969, -0.176458, -0.000227071, -1.40436, -0.0837409, -0.0534926, 0.0127654, -0.00724165,
              -0.0202765, 2.8325, -0.618612, -1.17685, -0.426167, -0.110994, 0.0879264, 0.0336838, -0.0157412,
              -0.0820912, -0.0959787, 0.00700783, -0.0102626, -0.0807353, 0.0297973, -0.00946298, -0.0752006,
              -0.0305742, -0.0039837, -0.005964, -0.0584204, -0.0030795, -0.0155611, -0.0229951, 0.0115249,
              -0.00100044, 0.00423482, 0.0358909, 0.130057)

    def __init__(self):
        super().__init__()
        # shared scan of visible market orders: id -> (sign, price, qty)
        self.prev_orders = {}
        self.max_id = -1
        # FV
        self.fv_mid = 0.0
        self.fv_b = self.fv_a = 0
        self.fv_t, self.fv_s, self.fv_r = [], [], []
        self.fv_ptr = [0, 0]
        self.fv_sums = [[0.0, 0.0], [0.0, 0.0]]
        self.fv_counts = [[0, 0], [0, 0]]
        self.fv_typ = [-1.07, 1.04]
        self.fv_pending = []
        self.fv_pi = 0
        self.fv_recent = {}
        self.fv_signal = 0.0
        # R3
        self.r3_b = self.r3_a = 0
        self.r3_last_insert = {}
        self.r3_events = []
        self.r3_ep = [0, 0, 0]
        self.r3_sums = [[0.0] * 4 for _ in range(3)]
        self.r3_mt = []
        self.r3_mv = []
        self.r3_mp = [0, 0, 0]
        self.r3_rv = []
        self.r3_ri = 0
        self.r3_var = 0.0
        self.r3_signal = 0.0
        # OPF
        self.o_b = self.o_a = 0
        self.o_last = {}
        self.o_ev = []
        self.o_ep = [0, 0, 0]
        self.o_add = 0
        self.o_sum = [[0.0] * _NCH for _ in _OWIN]
        self.o_tk = []
        self.o_tp = [0, 0, 0, 0]
        self.o_tsum = [0.0, 0.0, 0.0, 0.0]
        self.o_mt = []
        self.o_mv = []
        self.o_mp = [0, 0, 0, 0]
        self.o_mid = 0.0
        self.opf = 0.0
        # trading state
        self.inv = 0
        # order id -> [sign, price, remaining, state, kind]; state 0 sent, 1 resting, 2 cancel sent
        self.orders = {}
        self.b1 = 0
        self.a1 = 0
        self.bq1 = 0
        self.aq1 = 0
        self.unwind_id = None
        self.last_take_us = -10 ** 18
        self.lim = (100, 100)
        self.ride = 0
        self.ride_t = -10 ** 12
        self.ride_ref = 0
        self.ride_conf = 0
        self.ride_hist = []
        # baseline forecast state: trade-flow events (sentinel first), mid changes
        self.ev_t = [-1]
        self.ev_f = [0]
        self.ev_v = [0]
        self.cf = 0
        self.cv = 0
        self.fw = (100_000, 300_000, 1_000_000, 3_000_000, 10_000_000)
        self.fp = [1, 1, 1, 1, 1]
        self.m_t = []
        self.m_v = []
        self.mw = (100_000, 300_000, 1_000_000, 10_000_000, 60_000_000)
        self.mp = [0, 0, 0, 0, 0]
        self.last_mid = 0.0
        self.last_chg_us = 0
        self.last_dir = 0.0
        # take-threshold calibration
        self.cal_q = []
        self.cal_i = 0
        self.cal_last = -10 ** 18
        self.cal_sxy = self.CAL_PRIOR_N * self.K_REF * 0.5625
        self.cal_sxx = self.CAL_PRIOR_N * 0.5625
        self.cal_r = 1.0
        # volatility gate
        self.vol = 0.0
        self.vg_q = []
        self.vg_i = 0
        self.vg_sum = 0.0
        self.vg_mid = 0.0
        self.vg_on = False
        self.vg_trig = False

    # ------------------------------------------------------------------ signals
    def _scan(self, snapshot, trades):
        """One pass over the visible market orders feeding the R3, FV and OPF signals."""
        now = snapshot.timestamp_us
        current = {}
        new = []
        b = a = bq = aq = 0
        mx = self.max_id
        for sign, book in ((1, snapshot.bids), (-1, snapshot.asks)):
            for o in book:
                if o.owner != 'market':
                    continue
                if sign > 0:
                    if not b:
                        b = o.price
                    if o.price == b:
                        bq += o.quantity
                else:
                    if not a:
                        a = o.price
                    if o.price == a:
                        aq += o.quantity
                k = int(o.order_id)
                current[k] = (sign, o.price, o.quantity)
                if k > mx:
                    new.append((k, sign, o.price, o.quantity))
        self.bq1 = bq
        self.aq1 = aq
        new.sort()
        if new:
            self.max_id = new[-1][0]
        flow = 0
        filled = {}
        for t in trades:
            if t.taker_owner == 'market':
                flow += t.quantity if t.book_side == 'ask' else -t.quantity
                if t.maker_owner == 'market':
                    k = int(t.maker_order_id)
                    filled[k] = filled.get(k, 0) + t.quantity
        prev = self.prev_orders
        self._r3_update(now, current, new, b, a, flow, filled, prev)
        self._fv_update(now, new, b, a)
        self._opf_update(now, current, new, b, a, bq, aq, flow, trades, prev)
        self.prev_orders = current

    def _r3_update(self, now, current, new, b, a, flow, filled, prev):
        deep = ladder = cancel = 0.0
        for k, sign, price, quantity in new:
            if not self.r3_b or not self.r3_a or quantity >= 1000:
                continue
            dist = self.r3_b - price if sign > 0 else price - self.r3_a
            if dist >= 8:
                deep -= sign * min(20.0, dist)
            if 2 <= dist <= 7:
                prior = self.r3_last_insert.get(sign)
                if prior is not None and now - prior[0] == 2000:
                    ladder += sign
                self.r3_last_insert[sign] = (now, price)
        for k, (sign, price, quantity) in prev.items():
            if quantity >= 1000:
                continue
            remain = current[k][2] if k in current else 0
            removed = max(0, quantity - remain - filled.get(k, 0))
            # orders crossing the 20-tick visibility boundary are not cancels
            if removed and b and a and (price >= b - 19 if sign > 0 else price <= a + 19):
                cancel -= sign * min(100, removed)
        self.r3_b, self.r3_a = b, a
        if deep or ladder or cancel or flow:
            self.r3_events.append((now, deep, ladder, cancel, flow))
            for sums in self.r3_sums:
                for j, value in enumerate((deep, ladder, cancel, flow)):
                    sums[j] += value
        for w, window in enumerate((100000, 500000, 1000000)):
            i = self.r3_ep[w]
            while i < len(self.r3_events) and self.r3_events[i][0] <= now - window:
                e = self.r3_events[i]
                for j in range(4):
                    self.r3_sums[w][j] -= e[j + 1]
                i += 1
            self.r3_ep[w] = i
        cut = self.r3_ep[2]
        if cut > 2000:
            del self.r3_events[:cut]
            self.r3_ep = [i - cut for i in self.r3_ep]
        if not b or not a or a <= b:
            return
        mid = (b + a) * 0.5
        if not self.r3_mt or mid != self.r3_mv[-1]:
            if self.r3_mt:
                d = mid - self.r3_mv[-1]
                self.r3_rv.append((now, d * d))
                self.r3_var += d * d
            self.r3_mt.append(now)
            self.r3_mv.append(mid)
        i = self.r3_ri
        while i < len(self.r3_rv) and self.r3_rv[i][0] <= now - 10000000:
            self.r3_var -= self.r3_rv[i][1]
            i += 1
        self.r3_ri = i
        if i > 2000:
            del self.r3_rv[:i]
            self.r3_ri = 0
        mom = []
        for w, window in enumerate((1000000, 5000000, 10000000)):
            i = self.r3_mp[w]
            while i + 1 < len(self.r3_mt) and self.r3_mt[i + 1] <= now - window:
                i += 1
            self.r3_mp[w] = i
            mom.append(max(-30.0, min(30.0, mid - self.r3_mv[i])))
        cut = self.r3_mp[2]
        if cut > 2000:
            del self.r3_mt[:cut]
            del self.r3_mv[:cut]
            self.r3_mp = [i - cut for i in self.r3_mp]
        hot = min(2.0, sqrt(max(0.0, self.r3_var) / 10.0) / 3.0)
        s = self.r3_sums
        x = mom + [max(-30.0, min(30.0, s[w][0])) for w in range(3)] + \
            [tanh(s[w][1] / 3.0) for w in (0, 1)] + \
            [tanh(s[w][2] / 1000.0) for w in (0, 2)] + \
            [tanh(s[2][3] / 1000.0)] + [v * hot for v in mom] + \
            [max(-30.0, min(30.0, s[w][0])) * hot for w in range(3)]
        self.r3_signal = max(-6.0, min(6.0, sum(c * v for c, v in zip(self.R3_COEF, x)))) * self.R3_WEIGHT

    def _fv_insert(self, now, sign, offset):
        self.fv_t.append(now)
        self.fv_s.append(sign)
        self.fv_r.append(offset)
        j = 0 if sign > 0 else 1
        for sums, counts in zip(self.fv_sums, self.fv_counts):
            sums[j] += offset
            counts[j] += 1
        self.fv_typ[j] += 0.0002 * (offset - self.fv_typ[j])

    def _fv_update(self, now, new, top_b, top_a):
        """Mean offset of new market orders from the mid (ladders and >= 1000-lot orders filtered out)."""
        for k, sign, price, quantity in new:
            if not self.fv_mid:
                continue
            r = max(-10.0, min(10.0, price - self.fv_mid))
            dist = self.fv_b - price if sign > 0 else price - self.fv_a
            item = [now, sign, r, quantity >= 1000]
            if 2 <= dist <= 7:
                prior = self.fv_recent.get((sign, now - 2000))
                if prior is not None:
                    prior[3] = True
                    item[3] = True
                self.fv_recent[(sign, now)] = item
            self.fv_pending.append(item)
        i = self.fv_pi
        while i < len(self.fv_pending) and self.fv_pending[i][0] < now - 2000:
            t, sign, r, blocked = self.fv_pending[i]
            if not blocked:
                self._fv_insert(t, sign, r)
            self.fv_recent.pop((sign, t), None)
            i += 1
        self.fv_pi = i
        if i > 1000:
            del self.fv_pending[:i]
            self.fv_pi = 0
        if top_b and top_a and top_a > top_b:
            self.fv_mid = (top_b + top_a) * 0.5
            self.fv_b, self.fv_a = top_b, top_a
        n = len(self.fv_t)
        for w, window in enumerate((100000, 500000)):
            i = self.fv_ptr[w]
            while i < n and self.fv_t[i] <= now - window:
                j = 0 if self.fv_s[i] > 0 else 1
                self.fv_sums[w][j] -= self.fv_r[i]
                self.fv_counts[w][j] -= 1
                i += 1
            self.fv_ptr[w] = i
        cut = self.fv_ptr[1]
        if cut > 5000:
            del self.fv_t[:cut]
            del self.fv_s[:cut]
            del self.fv_r[:cut]
            self.fv_ptr[0] -= cut
            self.fv_ptr[1] = 0
        x = []
        for sums, counts in zip(self.fv_sums, self.fv_counts):
            for j in (0, 1):
                x.append(sums[j] / counts[j] - self.fv_typ[j] if counts[j] else 0.0)
        value = sum(c * v for c, v in zip(self.FV_COEF, x))
        self.fv_signal = max(-6.0, min(6.0, value)) * self.FV_WEIGHT

    def _opf_update(self, now, current, new, b, a, bq, aq, flow, trades, prev):
        """Order-placement forecast of the 1 s mid change (ticks); see the module docstring."""
        pb, pa = self.o_b, self.o_a
        ev = self.o_ev
        if new:
            if pb and pa:
                last = self.o_last
                for k, sign, p, q in new:
                    # ladder refill step (same side, 2 ms after the previous insert, one tick further out):
                    # touch-relative depth replenishment, not fair-value information
                    pr = last.get(sign)
                    last[sign] = (now, p)
                    if pr is not None and now - pr[0] == 2000 and p == pr[1] - sign:
                        continue
                    dist = pb - p if sign > 0 else p - pa
                    ev.append((now, _bucket(dist), sign))
                    if dist < 0:
                        ev.append((now, 14, sign * log1p(q)))
                        if (p == pa - 1 and p - pb >= 2) if sign > 0 else (p == pb + 1 and pa - p >= 2):
                            ev.append((now, 8, sign))
                    elif dist == 0:
                        ev.append((now, 13, sign * log1p(q)))
        elif not trades and pb and pa and len(current) < len(prev):
            # a pure cancel event: the visible market order that vanished
            for k in prev.keys() - current.keys():
                sign, p, _ = prev[k]
                dist = pb - p if sign > 0 else p - pa
                if 0 <= dist <= 7:
                    ev.append((now, 9 if dist == 0 else (10 if dist == 1 else (11 if dist <= 3 else 12)), sign))
        if b:
            self.o_b = b
        if a:
            self.o_a = a
        # box-window sums: add the new channel events, expire old ones
        n = len(ev)
        sums = self.o_sum
        for i in range(self.o_add, n):
            _, ch, v = ev[i]
            sums[0][ch] += v
            sums[1][ch] += v
            sums[2][ch] += v
        ep = self.o_ep
        for w in range(3):
            cut = now - _OWIN[w]
            s = sums[w]
            i = ep[w]
            while i < n and ev[i][0] <= cut:
                s[ev[i][1]] -= ev[i][2]
                i += 1
            ep[w] = i
        if ep[2] > 5000:
            c = ep[2]
            del ev[:c]
            for w in range(3):
                ep[w] -= c
            n -= c
        self.o_add = n
        # taker flow
        tq = self.o_tk
        ts = self.o_tsum
        if flow:
            tq.append((now, flow))
            for j in range(4):
                ts[j] += flow
        tp = self.o_tp
        m = len(tq)
        for j in range(4):
            cut = now - _TWIN[j]
            i = tp[j]
            while i < m and tq[i][0] <= cut:
                ts[j] -= tq[i][1]
                i += 1
            tp[j] = i
        if tp[3] > 5000:
            c = tp[3]
            del tq[:c]
            for j in range(4):
                tp[j] -= c
        # mid momentum
        if b and a and a > b:
            mid = (a + b) * 0.5
            if not self.o_mt or mid != self.o_mv[-1]:
                self.o_mt.append(now)
                self.o_mv.append(mid)
            self.o_mid = mid
        mt = self.o_mt
        if not mt:
            self.opf = 0.0
            return
        mv = self.o_mv
        mp = self.o_mp
        m = len(mt)
        mid = self.o_mid
        dm = [0.0, 0.0, 0.0, 0.0]
        for j in range(4):
            cut = now - _MWIN[j]
            i = mp[j]
            while i + 1 < m and mt[i + 1] <= cut:
                i += 1
            mp[j] = i
            x = mid - mv[i]
            dm[j] = 30.0 if x > 30.0 else (-30.0 if x < -30.0 else x)
        if mp[3] > 5000:
            c = mp[3]
            del mt[:c]
            del mv[:c]
            for j in range(4):
                mp[j] -= c
        if not b or not a or a <= b:
            self.opf = 0.0
            return
        cf = self.OPF_S1 if a - b == 1 else self.OPF_S2
        s0, s1, s2 = sums
        p = cf[54]
        k = 0
        for ch in range(9):
            p += cf[k] * s0[ch] + cf[k + 1] * s1[ch] + cf[k + 2] * s2[ch]
            k += 3
        p += cf[27] * tanh(ts[0] / 500.0) + cf[28] * tanh(ts[1] / 500.0) + cf[29] * tanh(ts[2] / 500.0) \
            + cf[30] * tanh(ts[3] / 500.0)
        p += cf[31] * dm[0] + cf[32] * dm[1] + cf[33] * dm[2] + cf[34] * dm[3]
        p += cf[35] * (bq - aq) / (bq + aq if bq + aq > 0 else 1)
        k = 36
        for ch in range(9, 15):
            p += cf[k] * s0[ch] + cf[k + 1] * s1[ch] + cf[k + 2] * s2[ch]
            k += 3
        self.opf = p

    def _features(self, now, b1, a1, bq, aq, bq2, aq2, nb, na, trades):
        """Baseline 1 s forecast (25 features) blended with OPF; also tracks mid changes for the take gates."""
        f = 0
        v = 0
        for t in trades:
            if t.taker_owner == 'market':
                v += t.quantity
                f += t.quantity if t.book_side == 'ask' else -t.quantity
        ev_t = self.ev_t
        ev_f = self.ev_f
        if v:
            self.cf += f
            self.cv += v
            ev_t.append(now)
            ev_f.append(self.cf)
            self.ev_v.append(self.cv)
        fp = self.fp
        n = len(ev_t)
        fsum = [0, 0, 0, 0, 0]
        for k in range(5):
            cut = now - self.fw[k]
            i = fp[k]
            while i < n and ev_t[i] <= cut:
                i += 1
            fp[k] = i
            fsum[k] = self.cf - ev_f[i - 1]
        vol1s = self.cv - self.ev_v[fp[2] - 1]
        if fp[0] > self.TRIM_EV:          # trim consumed history; the sentinel keeps the value before it
            cut = fp[4] - 1
            del ev_t[1:cut]
            del ev_f[1:cut]
            del self.ev_v[1:cut]
            ev_f[0] = ev_f[1] if len(ev_f) > 1 else self.cf
            self.ev_v[0] = self.ev_v[1] if len(self.ev_v) > 1 else self.cv
            for k in range(5):
                fp[k] -= cut - 1
        mid = (a1 + b1) * 0.5
        m_t = self.m_t
        m_v = self.m_v
        if mid != self.last_mid or not m_t:
            if m_t:
                self.last_dir = 1.0 if mid > self.last_mid else -1.0
            self.last_chg_us = now
            m_t.append(now)
            m_v.append(mid)
            self.last_mid = mid
        mp = self.mp
        n = len(m_t)
        lags = [0.0, 0.0, 0.0, 0.0, 0.0]
        for k in range(5):
            cut = now - self.mw[k]
            i = mp[k]
            while i + 1 < n and m_t[i + 1] <= cut:
                i += 1
            mp[k] = i
            lags[k] = mid - m_v[i]
        if mp[0] > self.TRIM_MID:
            cut = mp[4]
            del m_t[:cut]
            del m_v[:cut]
            for k in range(5):
                mp[k] -= cut
        spread = a1 - b1
        qi = (bq - aq) / (bq + aq)
        qi2 = (bq2 - aq2) / (bq2 + aq2 + 1)
        qid = (bq + bq2 - aq - aq2) / (bq + bq2 + aq + aq2)
        ni = (nb - na) / (nb + na)
        sq = 1.0 if qi > 0 else (-1.0 if qi < 0 else 0.0)
        half = sq if spread % 2 == 1 else 0.0
        f1s = tanh(fsum[2] / 1000.0)
        tsl = log1p((now - self.last_chg_us) / 1000.0)
        x = (qi, qi * qi * qi, qi if spread > 1 else 0.0, qi2, tanh(fsum[0] / 300.0), f1s,
             tanh(fsum[4] / 3000.0), lags[2], lags[3], lags[4], half,
             qid, ni, tanh(fsum[1] / 500.0), tanh(fsum[3] / 2000.0), log1p(vol1s), tsl,
             self.last_dir, self.last_dir / (1.0 + tsl), qi * f1s, 1.0 if spread > 1 else 0.0,
             log1p(bq), log1p(aq), lags[0], lags[1])
        p = self.INTERCEPT
        for c, xi in zip(self.COEF, x):
            if c:
                p += c * xi
        # blend (the R3 residual is added back by the caller, so it keeps weight W_BASE)
        return self.W_BASE * p + self.W_NEW * self.opf / self.NP_SCALE - (1.0 - self.W_BASE) * self.r3_signal, qi

    # ------------------------------------------------------------------ public
    def on_order_book_change(self, snapshot, trades):
        now = snapshot.timestamp_us
        self._scan(snapshot, trades)
        b1 = bq = bq2 = nb = na = 0
        for o in snapshot.bids:
            if o.owner == 'market':
                if b1 == 0:
                    b1 = o.price
                if o.price == b1:
                    bq += o.quantity
                    nb += 1
                elif o.price == b1 - 1:
                    bq2 += o.quantity
                else:
                    break
        a1 = aq = aq2 = 0
        for o in snapshot.asks:
            if o.owner == 'market':
                if a1 == 0:
                    a1 = o.price
                if o.price == a1:
                    aq += o.quantity
                    na += 1
                elif o.price == a1 + 1:
                    aq2 += o.quantity
                else:
                    break
        if b1 == 0 or a1 == 0 or a1 <= b1:
            self._cancel_all()
            return

        pred, qi = self._features(now, b1, a1, bq, aq, bq2, aq2, nb, na, trades)
        pred += self.r3_signal
        spread = a1 - b1
        mid = (a1 + b1) * 0.5
        self._calib(now, mid, spread, pred)
        self._vol(now, mid)
        if self._ride(now, b1, a1):
            return
        # fair value: mid + queue-imbalance adjustment + forecast skew
        if spread == 1:
            adj = 0.096 * qi + 0.296 * qi * qi * qi
        else:
            adj = 0.521 * qi - 0.222 * qi * qi * qi
            if spread > 2:
                adj *= spread * 0.5
        fair = mid + 1.0 * adj
        pred += self.fv_signal
        fair += (self.FAIR_K if spread == 1 else self.FAIR_K_S2) * pred
        if spread == 1:
            eb = self.EDGE_RED if self.inv < 0 else self.EDGE_INC
            es = self.EDGE_RED if self.inv > 0 else self.EDGE_INC
        else:
            eb = es = self.EDGE2
        ub = us = 0.0
        if spread == 1:
            if self.inv < 0 and self.ENTRY_ZLO <= pred < self.ENTRY_ZHI and self._best(1) != b1:
                ub = self.ENTRY_U
            elif self.inv > 0 and self.ENTRY_ZLO <= -pred < self.ENTRY_ZHI and self._best(-1) != a1:
                us = self.ENTRY_U
        buy = min(a1 - 1, b1 + self.MAX_IMPROVE, floor(fair + ub - eb))
        if buy < b1 - self.MAX_DEPTH:
            buy = 0
        sell = max(b1 + 1, a1 - self.MAX_IMPROVE, ceil(fair - us + es))
        if sell > a1 + self.MAX_DEPTH:
            sell = 0
        if pred < -self.PULL_TH:
            buy = 0
        elif pred > self.PULL_TH:
            sell = 0
        lb = ls = self.MAX_POS
        gated = self.vg_trig
        if gated:
            if not self.vg_on:
                self.vg_on = True
                self._cancel_all()  # re-quote under the gated limit
            lb = ls = 0             # reduce-only, and no passive quotes at all
            buy = sell = 0
        else:
            self.vg_on = False
        self.lim = (lb, ls)
        self.b1 = b1
        self.a1 = a1
        if self.inv > self.MAX_POS or -self.inv > self.MAX_POS:
            self._unwind()
        t_pred = pred - self.fv_signal
        if gated:
            t_th, t_cool, t_tsl, t_cal = self.VT_TH, self.VT_COOL_US, 0, 1.0
            t_pred += self.fv_signal
        else:
            t_th, t_cool, t_tsl, t_cal = self.TAKE_TH, self.TAKE_COOLDOWN_US, self.TSL_MIN_US, self.cal_r
            t_pred += self.CT_FV * self.fv_signal
        if self.unwind_id is None and now - self.last_take_us >= t_cool and spread == 1 \
                and now - self.last_chg_us >= t_tsl and t_cal >= self.CAL_RMIN:
            th = t_th / t_cal
            if t_pred > th + 0.0 and aq >= self.OPPQ_LO:
                self._take(1, a1, now)
            elif t_pred < -th - 0.0 and bq >= self.OPPQ_LO:
                self._take(-1, b1, now)
        wide_sign = self._wide_take_sign(spread, t_pred, gated)
        if (self.unwind_id is None and spread >= 2
                and now - self.last_take_us >= self.WIDE_COOL
                and now - self.last_chg_us >= self.WIDE_TSL):
            if wide_sign and (aq if wide_sign > 0 else bq) >= self.OPPQ_LO:
                wide_qty = self.WIDE_QTY
                if self.WIDE_REDUCE:
                    wide_qty = min(wide_qty, -wide_sign * self.inv)
                self._take(wide_sign, a1 if wide_sign > 0 else b1, now,
                           wide_qty)
        self._side(1, buy, b1)
        self._side(-1, sell, a1)

    def _vol(self, now, mid):
        """Causal realised variance of market-mid changes over VG_WIN_US; sets the gate trigger."""
        q = self.vg_q
        if self.vg_mid:
            d = mid - self.vg_mid
            if d:
                q.append((now, d * d))
                self.vg_sum += d * d
        self.vg_mid = mid
        cut = now - self.VG_WIN_US
        i = self.vg_i
        n = len(q)
        while i < n and q[i][0] <= cut:
            self.vg_sum -= q[i][1]
            i += 1
        if i > 5000:
            del q[:i]
            i = 0
        self.vg_i = i
        v = self.vg_sum * 1_000_000 / self.VG_WIN_US
        self.vol = sqrt(v) if v > 0 else 0.0
        self.vg_trig = self.vol > self.VG_TH

    def _calib(self, now, mid, spread, pred):
        """Online slope of the realised 1 s move (in the predicted direction) on |pred| in the forecast tail."""
        q = self.cal_q
        i = self.cal_i
        n = len(q)
        if i < n and q[i][0] <= now:
            lam = 1.0 - 1.0 / self.CAL_N
            sxy = self.cal_sxy
            sxx = self.cal_sxx
            while i < n and q[i][0] <= now:
                e = q[i]
                x = e[3]
                sxy = lam * sxy + x * e[1] * (mid - e[2])
                sxx = lam * sxx + x * x
                i += 1
            self.cal_sxy = sxy
            self.cal_sxx = sxx
            r = sxy / sxx / self.K_REF
            self.cal_r = 1.0 if r > 1.0 else r
            if i > 5000:
                del q[:i]
                i = 0
            self.cal_i = i
        if spread == 1 and now - self.cal_last >= self.CAL_GAP_US:
            ap = pred if pred > 0 else -pred
            if ap > self.CAL_LO:
                q.append((now + self.CAL_H_US, 1 if pred > 0 else -1, mid, ap))
                self.cal_last = now

    # ------------------------------------------------------------------ orders
    def _best(self, sign):
        """Best price among our live passive quotes on `sign`'s side, or None."""
        bp = None
        for o in self.orders.values():
            if o[0] != sign or o[3] == 2 or o[4] >= 8:
                continue
            if bp is None or sign * (o[1] - bp) > 0:
                bp = o[1]
        return bp

    def _wide_take_sign(self, spread, signal, gated):
        sign = self._wide_raw_sign(spread, signal, gated)
        if self.WIDE_CONFIRM_US:
            if sign != self.wide_direction:
                self.wide_direction = sign
                self.wide_since = self.now_us()
            if not sign or self.now_us() - self.wide_since < self.WIDE_CONFIRM_US:
                return 0
        return sign

    def _wide_raw_sign(self, spread, signal, gated):
        if spread < 2 or spread > self.WIDE_SPREAD or (gated and not self.WIDE_GATED):
            return 0
        if self.WIDE_CAL and self.cal_r < self.CAL_RMIN:
            return 0
        if self.WIDE_MODE == 1:
            signal = self.opf / self.NP_SCALE
        sign = 1 if signal > 0 else -1
        if self.WIDE_REDUCE and sign * self.inv >= 0:
            return 0
        if sign * self.opf < self.WIDE_OPF:
            return 0
        if self.WIDE_FV and sign * self.fv_signal <= 0:
            return 0
        threshold = max(self.WIDE_TH, (spread * 0.5 + self.WIDE_BUDGET) / self.NP_SCALE)
        if abs(signal) <= threshold:
            return 0
        return sign

    def _take(self, sign, price, now, size=None):
        """IOC toward the forecast; cancels same-side quotes and sizes the IOC so worst case stays in the band."""
        for o in self.orders.values():
            if o[0] == sign and o[4] == _TAKE:
                return
        expo = 0
        for oid, o in self.orders.items():
            if o[0] != sign:
                continue
            if o[4] >= 8:
                expo += o[2]
            elif o[3] != 2:
                self.cancel_order(oid)
                o[3] = 2
        qty = min(self.TAKE_MAX if size is None else size, self.MAX_POS - sign * self.inv - expo)
        if qty < 1:
            return
        oid = self.send_order(OrderRequest(side=_BUY if sign > 0 else _SELL, price=price,
                                           quantity=qty, order_type=_IOC))
        self.orders[oid] = [sign, price, qty, 0, _TAKE]
        self.last_take_us = now

    def _side(self, sign, target, touch):
        """Keep one price level of passive quotes at `target` (0 = none) within the per-side limit."""
        active = 0
        expo = 0
        lim = self.lim[0] if sign > 0 else self.lim[1]
        over = sign * self.inv >= lim
        for oid, o in self.orders.items():
            if o[0] != sign:
                continue
            if o[4] >= 8:
                expo += o[2]
                continue
            if o[3] == 2:
                continue
            if target and o[1] == target and not over:
                active += 1
                expo += o[2]
                continue
            self.cancel_order(oid)
            o[3] = 2
        if not target or active >= self.MAX_ORDERS:
            return
        cap = lim - sign * self.inv - expo
        qty = self.ORDER_SIZE if self.ORDER_SIZE < cap else cap
        if qty < 1:
            return
        oid = self.send_order(OrderRequest(side=_BUY if sign > 0 else _SELL, price=target,
                                           quantity=qty, order_type=_LIMIT))
        self.orders[oid] = [sign, target, qty, 0, sign * (target - touch)]

    def _guard(self, sign):
        """After a fill, cancel the newest same-side quotes until the worst case fits the band."""
        room = self.MAX_POS - sign * self.inv
        live = []
        expo = 0
        for oid, o in self.orders.items():
            if o[0] != sign or o[3] == 2 or o[4] == _UNWIND:
                continue
            expo += o[2]
            if o[4] < 8:
                live.append((oid, o))
        while expo > room and live:
            oid, o = live.pop()
            self.cancel_order(oid)
            o[3] = 2
            expo -= o[2]

    def _cancel_all(self):
        for oid, o in self.orders.items():
            if o[3] != 2 and o[4] < 8:
                self.cancel_order(oid)
                o[3] = 2

    # ---------------------------------------------------------------- jump ride
    # Quiet-market precursor of a fair-value jump: the spread was >= RIDE_MIN_SPREAD in the last
    # RIDE_LOOKBACK_US, the tape was quiet (<= RIDE_MAX_EVENTS callbacks), and one side just moved
    # >= RIDE_MIN_MOVE ticks to close the spread to 1 tick. New limit orders are clamped at the opposite
    # touch while the stale side is still live, 20-60 ms before it is cancelled. We cancel our quotes,
    # buy/sell up to RIDE_TARGET lots of the stale side, then hand the book back once the jump is
    # confirmed or the trigger times out, unwinding to MAX_POS with guarded IOCs.
    def _ride_ioc(self, sign, price, qty):
        if qty < 1 or price <= 0:
            return
        oid = self.send_order(OrderRequest(side=_BUY if sign > 0 else _SELL, price=price,
                                           quantity=qty, order_type=_IOC))
        self.orders[oid] = [sign, price, qty, 0, _RIDE]

    def _ride(self, now, b1, a1):
        """Run the jump rider; True while it owns the book and normal quoting must be skipped."""
        h = self.ride_hist
        h.append((now, b1, a1))
        lim = now - self.RIDE_LOOKBACK_US
        k = 0
        while h[k][0] < lim:
            k += 1
        if k:
            del h[:k]
        if self.ride == 0:
            if (a1 - b1 != 1 or len(h) < 2 or len(h) > self.RIDE_MAX_EVENTS + 1
                    or (self.bq1 + self.aq1) >= 400 or now - self.ride_t < self.RIDE_COOLDOWN_US):
                return False
            max_sp = 0
            min_b = b1
            max_a = a1
            for _, b, a in h:
                if a - b > max_sp:
                    max_sp = a - b
                if b < min_b:
                    min_b = b
                if a > max_a:
                    max_a = a
            if max_sp < self.RIDE_MIN_SPREAD:
                return False
            pb = h[-2][1]
            pa = h[-2][2]
            up = b1 - min_b >= self.RIDE_MIN_MOVE and a1 <= h[0][2] + 1 and b1 > pb and a1 <= pa
            dn = max_a - a1 >= self.RIDE_MIN_MOVE and b1 >= h[0][1] - 1 and a1 < pa and b1 >= pb
            if up == dn:
                return False
            d = 1 if up else -1
            self.ride = d
            self.ride_t = now
            self.ride_ref = a1 if up else b1
            self.ride_conf = 0
            self._cancel_all()
            pend_ioc = 0
            for o in self.orders.values():
                if o[0] == d and o[4] >= 8:
                    pend_ioc += o[2]
            self._ride_ioc(d, a1 + self.RIDE_SLIP if up else b1 - self.RIDE_SLIP, self.RIDE_TARGET - d * self.inv - pend_ioc)
            return True
        d = self.ride
        if not self.ride_conf:
            if (b1 >= self.ride_ref + self.RIDE_CONFIRM) if d > 0 else (a1 <= self.ride_ref - self.RIDE_CONFIRM):
                self.ride_conf = now
            elif now - self.ride_t < self.RIDE_TIMEOUT_US:
                return True
        for o in self.orders.values():
            if o[4] == _RIDE:
                return True
        excess = d * self.inv - self.MAX_POS
        if excess > 0:
            x = self.RIDE_EXIT_SLIP
            self._ride_ioc(-d, max(b1 - x, a1 - 1 - x) if d > 0 else min(a1 + x, b1 + 1 + x), excess)
            return True
        self.ride = 0
        return False

    def _unwind(self):
        """IOC the inventory beyond MAX_POS back into the band (guarded against stale far orders)."""
        if self.unwind_id is not None or not self.b1 or self.ride:
            return
        excess = (self.inv if self.inv > 0 else -self.inv) - self.MAX_POS
        if excess <= 0:
            return
        x = self.UNWIND_SLIP
        if self.inv > 0:
            sign, price = -1, max(self.b1 - x, self.a1 - 1 - x)
        else:
            sign, price = 1, min(self.a1 + x, self.b1 + 1 + x)
        if price <= 0:
            return
        oid = self.send_order(OrderRequest(side=_BUY if sign > 0 else _SELL, price=price,
                                           quantity=excess, order_type=_IOC))
        self.orders[oid] = [sign, price, excess, 0, _UNWIND]
        self.unwind_id = oid

    # ---------------------------------------------------------------- private
    def on_private_order_update(self, event):
        oid = event.order_id
        o = self.orders.get(oid)
        if o is None:
            return
        status = event.status
        if status is _PART or status is _FILLED:
            self.inv += o[0] * event.filled_quantity
            o[2] = event.remaining_quantity
            if status is _FILLED:
                del self.orders[oid]
                if oid == self.unwind_id:
                    self.unwind_id = None
            if self.inv > self.MAX_POS or -self.inv > self.MAX_POS:
                self._unwind()
            self._guard(o[0])
        elif status is _ACCEPTED:
            if o[3] == 0:
                o[3] = 1
        elif status is _CANCELED:
            del self.orders[oid]
            if oid == self.unwind_id:
                self.unwind_id = None
        elif status is _REJECTED:
            if o[3] != 1:
                del self.orders[oid]
                if oid == self.unwind_id:
                    self.unwind_id = None
