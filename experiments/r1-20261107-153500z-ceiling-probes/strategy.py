"""Hybrid market maker (candidate HB3): queue-aware passive quoting plus a short-horizon price forecast.

Base: queue_mm (experiments/r1-20261107-130600z-queue-mm/strategy.py), unchanged
when every overlay flag is off. The forecast is a causal linear model of the
market mid 1 s ahead (measured from the moment our orders would land, i.e. +5 ms)
on queue imbalance, level-2 imbalance, signed aggressive flow and recent mid
changes. Coefficients are literals fitted on Round 1 train only.

Overlays (each behind a flag, 0 = off):
  TAKE_TH   pred beyond +-TAKE_TH -> IOC at the touch toward the predicted side,
            limited so that worst-case inventory stays inside the band.
  PULL_TH   pred beyond +-PULL_TH -> do not quote / cancel the side that the
            forecast says is about to be picked off.
  FAIR_K    add FAIR_K * pred to fair value (price skew from the forecast).

Engine facts relied on (simulator source): penalty only for |inventory| > 100,
resting orders do not count; hard reject only if |inv + resting + new| > 1000;
5 ms for send/cancel/modify; our IOC never matches our own resting orders.
"""

from math import ceil, floor, log1p, tanh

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
_MODIFIED = OrderStatus.MODIFIED
_UNWIND = 9
_TAKE = 8
_BANK = 7


class HybridMarketMaker(BaseStrategy):
    MAX_POS = 100
    ORDER_SIZE = 200
    MAX_ORDERS = 5
    EDGE = 0.15
    EDGE2 = 0.5
    QI_SCALE = 1.0
    MAX_IMPROVE = 1
    MAX_DEPTH = 2
    OVERSUB = True
    FILL_GUARD = True
    UNWIND_SLIP = 1

    # Linear 1 s forecast. Feature order is FEATS; coefficients are literals fitted on train only.
    FEATS = ('qi', 'qi3', 'qi_sp2', 'qi2', 'f100', 'f1s', 'f10s', 'dm1', 'dm10', 'dm60', 'half',
             'qid', 'ni', 'f300', 'f3s', 'v1s', 'tsl', 'lastdir', 'lastdir_tsl', 'qi_f1s', 'sp2',
             'lbq', 'laq', 'dm100', 'dm300', 'ni2', 'ni3', 'ni12')   # last three only if len(COEF) > 25
    # v3: 28 features (incl. next-level order counts), fit on ALL public Round 1 events, 1 s horizon
    COEF = (-0.038444, -0.049549, -0.073782, 0.039730, 0.238194, 0.204655, 0.017293,
            -0.037071, -0.006433, 0.000824, -0.017824, -0.051702, 0.253273, 0.288650,
            0.003605, 0.010521, 0.006950, 0.031338, 0.123861, -0.034474, -0.003700,
            0.022818, -0.018588, -0.063293, -0.043494, -0.286639, -0.117077, 0.442470)
    INTERCEPT = -0.140823
    # Fill-conditional markout models (spread 1): quote a side at the touch only if the predicted
    # markout of a passive fill there clears FTH_INC / FTH_RED, else one tick behind.
    FILL_MODE = False
    COEF_FB = None
    INT_FB = 0.0
    COEF_FA = None
    INT_FA = 0.0
    FTH_INC = 0.0
    FTH_RED = 0.0
    COEF2 = None              # optional second-horizon forecast on the same features
    INTERCEPT2 = 0.0
    FAIR_K2 = 0.0
    TRIM_EV = 50_000
    TRIM_MID = 20_000

    TAKE_TH = 0.0
    TAKE_MAX = 200
    TAKE_COOLDOWN_US = 0
    TAKE_CANCEL = False      # cancel same-side resting quotes to free band for the take
    TAKE_LIMIT = False        # marketable LIMIT instead of IOC: remainder rests at the old touch
    TAKE_REDUCE_ONLY = False  # only take when it moves inventory toward zero
    TAKE_MIN_INV = 0          # ... and only when |inventory| >= this
    PULL_TH = 0.0
    FAIR_K = 0.4
    INV_SKEW = 0.0            # fair -= INV_SKEW * inventory (ticks per lot)
    FAIR_K3 = 0.4             # extra cubic forecast shift: fair += FAIR_K3 * pred**3
    RET_H = 0.0               # hysteresis: after retreating one tick, return to the touch only if the signal clears edge + RET_H
    RET_H_RED = None          # same for the inventory-reducing side (None = RET_H)
    GUARD_SHRINK = False      # fill guard shrinks the marginal order (modify keeps priority) instead of cancelling it
    UNWIND_MULTI = False      # unwind covers every breach, not only the first in flight
    KEEP_AHEAD = -1           # >=0: keep a touch order with <= this many market lots ahead when the target steps back
    K_RED_MULT = 1.0          # forecast shift multiplier for the side that reduces |inventory|
    FAIR_K_SP2 = None         # forecast weight when spread >= 2 (None = FAIR_K)
    TRACK_AHEAD = False
    EDGE_INC = 0.2            # spread-1 edge for the side that increases |inventory| (None = EDGE)
    EDGE_RED = 0.1            # spread-1 edge for the side that reduces |inventory| (None = EDGE)
    EDGE2_INC = None          # same for spread >= 2 (None = EDGE2)
    EDGE2_RED = None
    QAWARE = False            # step back a touch quote that sits deep in the queue without forecast support
    AHEAD_TH = 200            # market lots ahead of our best order at the touch
    QA_PRED_TH = 0.0          # ... unless side * pred exceeds this
    USE_QMM_FAIR = True
    # Queue bank: an aged reserve order one tick behind the touch that is NOT counted against the band while
    # it is not at risk. Priority survives modify-down, so when its level becomes live it is shrunk to the free
    # band (or promoted whole) instead of joining the back of the queue.
    SIZEFLOW = False          # v4: 18 size-split signed-flow features after the 28 v3 features (needs 46 COEF)
    TOUCH_CAP = 0             # max lots resting at the touch (or better) per side; 0 = no cap (HB3)
    TOUCH_CAP_RED = 0         # cap for the side that reduces |inventory| (0 = TOUCH_CAP)
    TOUCH_SHRINK = True       # trim an over-cap touch order with modify (priority kept) instead of leaving it
    NEWBACK = -1              # >=0: if we already hold the touch and its market queue >= this, add band one tick back
    LADDER = False            # with a cap: rest the remaining band one tick behind the touch
    LADDER_MIN = 10
    EDGE_V = 0.0              # extra edge per unit of log1p(1 s traded volume) above EDGE_V0 (volatility-scaled edge)
    EDGE_V0 = 7.0
    BANK_Q = 0                # bank order size (0 = off)
    BANK_SAFE = 300           # keep the bank only while the market queue at the touch in front of it is >= this
    BANK_NEW = 500            # place a new bank only when the touch queue in front is >= this
    BANK_FAR = 2              # cancel a bank that has fallen more than this many ticks behind the touch
    BANK_PINNED = False       # only bank on a side whose free band is below BANK_Q

    def __init__(self):
        super().__init__()
        self.inv = 0
        # order id -> [sign, price, remaining, state, kind]; state 0 sent, 1 resting, 2 cancel sent
        self.orders = {}
        self.b1 = 0
        self.a1 = 0
        self.unwind_id = None
        self.pred = 0.0
        self.pred2 = 0.0
        self.x = ()
        self.n23 = (0, 0, 0, 0)
        self.mod_pending = {}     # order id -> requested smaller quantity, until MODIFIED/REJECTED
        self.rec = None           # research only: (ts array, mid array, sample idx array, flat x array)
        self.rec_n = 0
        self.mb = 0.0
        self.ma = 0.0
        self.last_take_us = -10**18
        # trade-flow events: parallel lists (ts, cumulative signed flow, cumulative volume), sentinel first
        self.ev_t = [-1]
        self.ev_f = [0]
        self.ev_v = [0]
        self.tq_b = 0
        self.tq_a = 0
        self.cx = [0, 0, 0, 0, 0, 0]          # cumulative signed volume/count per taker-size bucket (s, m, l)
        self.ev_x = [(0, 0, 0, 0, 0, 0)]
        self.cf = 0
        self.cv = 0
        self.fw = (100_000, 300_000, 1_000_000, 3_000_000, 10_000_000)
        self.fp = [1, 1, 1, 1, 1]
        # mid changes: parallel lists (ts, mid); lag pointers
        self.m_t = []
        self.m_v = []
        self.mw = (100_000, 300_000, 1_000_000, 10_000_000, 60_000_000)
        self.mp = [0, 0, 0, 0, 0]
        self.last_mid = 0.0
        self.last_chg_us = 0
        self.last_dir = 0.0
        self.n_sent = 0
        self.n_cancel = 0
        self.n_unwind = 0
        self.n_take = 0
        self.n_bank = 0
        self.take_vol = 0
        self.ahead = {}           # our order id -> market qty ahead of it at its price (last snapshot)
        self.diag = None          # research only: list of fill records when not None

    # ----------------------------------------------------------------- features
    def _features(self, now, b1, a1, bq, aq, bq2, aq2, nb, na, trades):
        f = 0
        v = 0
        bvc = 0
        for t in trades:
            if t.taker_owner == 'market':
                v += t.quantity
                if t.book_side == 'ask':
                    f += t.quantity
                    bvc += t.quantity
                else:
                    f -= t.quantity
        ev_t = self.ev_t
        ev_f = self.ev_f
        if v:
            self.cf += f
            self.cv += v
            ev_t.append(now)
            ev_f.append(self.cf)
            self.ev_v.append(self.cv)
            if self.SIZEFLOW:
                # size buckets of this callback's taker volume per side: [0,60), [60,300), [300,inf)
                svc = v - bvc
                cx = self.cx
                if bvc:
                    j = 0 if bvc < 60 else (2 if bvc < 300 else 4)
                    cx[j] += bvc
                    cx[j + 1] += 1
                if svc:
                    j = 0 if svc < 60 else (2 if svc < 300 else 4)
                    cx[j] -= svc
                    cx[j + 1] -= 1
                self.ev_x.append(tuple(cx))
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
        if fp[0] > self.TRIM_EV:          # trim consumed history (all pointers are >= fp[4])
            cut = fp[4] - 1
            del ev_t[1:cut]
            del ev_f[1:cut]
            del self.ev_v[1:cut]
            if self.SIZEFLOW:
                del self.ev_x[1:cut]
                self.ev_x[0] = self.ev_x[1] if len(self.ev_x) > 1 else tuple(self.cx)
            ev_f[0] = ev_f[1] if len(ev_f) > 1 else self.cf
            self.ev_v[0] = self.ev_v[1] if len(self.ev_v) > 1 else self.cv
            for k in range(5):
                fp[k] -= cut - 1
            # sentinel keeps the cumulative value just before the first retained event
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
        if len(self.COEF) > 25:
            nb2, nb3, na2, na3 = self.n23
            x = x + ((nb2 - na2) / (nb2 + na2 + 1), (nb3 - na3) / (nb3 + na3 + 1),
                     (nb + nb2 - na - na2) / (nb + nb2 + na + na2 + 1))
        if self.SIZEFLOW:
            cx = self.cx
            ev_x = self.ev_x
            b0 = ev_x[fp[0] - 1]
            b2 = ev_x[fp[2] - 1]
            b4 = ev_x[fp[4] - 1]
            x = x + (tanh((cx[0] - b0[0]) / 300.0), cx[1] - b0[1], tanh((cx[0] - b2[0]) / 1000.0), cx[1] - b2[1],
                     tanh((cx[0] - b4[0]) / 3000.0), cx[1] - b4[1],
                     tanh((cx[2] - b0[2]) / 300.0), cx[3] - b0[3], tanh((cx[2] - b2[2]) / 1000.0), cx[3] - b2[3],
                     tanh((cx[2] - b4[2]) / 3000.0), cx[3] - b4[3],
                     tanh((cx[4] - b0[4]) / 300.0), cx[5] - b0[5], tanh((cx[4] - b2[4]) / 1000.0), cx[5] - b2[5],
                     tanh((cx[4] - b4[4]) / 3000.0), cx[5] - b4[5])
        self.x = x
        p = self.INTERCEPT
        for c, xi in zip(self.COEF, x):
            if c:
                p += c * xi
        if self.COEF2 is not None:
            p2 = self.INTERCEPT2
            for c, xi in zip(self.COEF2, x):
                p2 += c * xi
            self.pred2 = p2
        return p, qi

    # ----------------------------------------------------------------- public
    def on_order_book_change(self, snapshot, trades):
        now = snapshot.timestamp_us
        b1 = 0
        bq = 0
        bq2 = 0
        nb = 0
        na = 0
        nb2 = nb3 = na2 = na3 = 0
        for o in snapshot.bids:
            if o.owner == 'market':
                if b1 == 0:
                    b1 = o.price
                if o.price == b1:
                    bq += o.quantity
                    nb += 1
                elif o.price == b1 - 1:
                    bq2 += o.quantity
                    nb2 += 1
                elif o.price == b1 - 2:
                    nb3 += 1
                else:
                    break
        a1 = 0
        aq = 0
        aq2 = 0
        for o in snapshot.asks:
            if o.owner == 'market':
                if a1 == 0:
                    a1 = o.price
                if o.price == a1:
                    aq += o.quantity
                    na += 1
                elif o.price == a1 + 1:
                    aq2 += o.quantity
                    na2 += 1
                elif o.price == a1 + 2:
                    na3 += 1
                else:
                    break
        if self.TRACK_AHEAD or self.QAWARE or self.KEEP_AHEAD >= 0:
            ahead = self.ahead
            ahead.clear()
            for book in (snapshot.bids, snapshot.asks):
                lvl = -1
                run = 0
                for o in book:
                    if o.price != lvl:
                        lvl = o.price
                        run = 0
                    if o.owner == 'market':
                        run += o.quantity
                    else:
                        ahead[o.order_id] = run
        if b1 == 0 or a1 == 0 or a1 <= b1:
            self._cancel_all()
            return

        self.n23 = (nb2, nb3, na2, na3)
        pred, qi = self._features(now, b1, a1, bq, aq, bq2, aq2, nb, na, trades)
        self.pred = pred
        if self.rec is not None:
            rt, rm, ri, rx = self.rec
            rt.append(now)
            rm.append((a1 + b1) * 0.5)
            self.rec_n += 1
            if self.rec_n % 3 == 0:
                ri.append(len(rt) - 1)
                rx.extend(self.x)
        spread = a1 - b1
        mid = (a1 + b1) * 0.5
        fair = mid
        if self.USE_QMM_FAIR:
            if spread == 1:
                adj = 0.096 * qi + 0.296 * qi * qi * qi
            else:
                adj = 0.521 * qi - 0.222 * qi * qi * qi
                if spread > 2:
                    adj *= spread * 0.5
            fair += self.QI_SCALE * adj
        if spread > 1 and self.FAIR_K_SP2 is not None:
            fair += self.FAIR_K_SP2 * pred
        elif self.FAIR_K:
            fair += self.FAIR_K * pred
        if self.FAIR_K3:
            fair += self.FAIR_K3 * pred * pred * pred
        if self.FAIR_K2:
            fair += self.FAIR_K2 * self.pred2
        if self.INV_SKEW:
            fair -= self.INV_SKEW * self.inv

        fb = fs = fair
        if self.K_RED_MULT != 1.0 and self.inv:
            shift = (self.K_RED_MULT - 1.0) * (fair - mid - (self.QI_SCALE * adj if self.USE_QMM_FAIR else 0.0))
            if self.inv < 0:
                fb = fair + shift
            else:
                fs = fair + shift
        edge = self.EDGE if spread == 1 else self.EDGE2
        eb = es = edge
        if spread == 1 and (self.EDGE_INC is not None or self.EDGE_RED is not None):
            inc = self.EDGE if self.EDGE_INC is None else self.EDGE_INC
            red = self.EDGE if self.EDGE_RED is None else self.EDGE_RED
            eb = red if self.inv < 0 else inc
            es = red if self.inv > 0 else inc
        elif spread > 1 and (self.EDGE2_INC is not None or self.EDGE2_RED is not None):
            inc = self.EDGE2 if self.EDGE2_INC is None else self.EDGE2_INC
            red = self.EDGE2 if self.EDGE2_RED is None else self.EDGE2_RED
            eb = red if self.inv < 0 else inc
            es = red if self.inv > 0 else inc
        if self.EDGE_V:
            vx = self.x[15] - self.EDGE_V0
            if vx > 0:
                eb += self.EDGE_V * vx
                es += self.EDGE_V * vx
        buy = min(a1 - 1, b1 + self.MAX_IMPROVE, floor(fb - eb))
        if buy < b1 - self.MAX_DEPTH:
            buy = 0
        sell = max(b1 + 1, a1 - self.MAX_IMPROVE, ceil(fs + es))
        if sell > a1 + self.MAX_DEPTH:
            sell = 0
        if self.RET_H and spread == 1:
            hb = self.RET_H if (self.RET_H_RED is None or self.inv >= 0) else self.RET_H_RED
            hs = self.RET_H if (self.RET_H_RED is None or self.inv <= 0) else self.RET_H_RED
            if hb and buy == b1 and self._has_at(1, b1 - 1) and not self._has_at(1, b1):
                if floor(fb - eb - hb) < b1:
                    buy = b1 - 1
            if hs and sell == a1 and self._has_at(-1, a1 + 1) and not self._has_at(-1, a1):
                if ceil(fs + es + hs) > a1:
                    sell = a1 + 1
        if self.FILL_MODE and spread == 1:
            x = self.x
            mb = self.INT_FB
            for c, xi in zip(self.COEF_FB, x):
                mb += c * xi
            ma = self.INT_FA
            for c, xi in zip(self.COEF_FA, x):
                ma += c * xi
            self.mb = mb
            self.ma = ma
            buy = b1 if mb >= (self.FTH_RED if self.inv < 0 else self.FTH_INC) else b1 - 1
            sell = a1 if ma >= (self.FTH_RED if self.inv > 0 else self.FTH_INC) else a1 + 1
        if self.PULL_TH:
            if pred < -self.PULL_TH:
                buy = 0
            elif pred > self.PULL_TH:
                sell = 0
        if self.QAWARE:
            if buy == b1 and pred < self.QA_PRED_TH and self._ahead(1, b1, bq) > self.AHEAD_TH:
                buy = b1 - 1
            if sell == a1 and -pred < self.QA_PRED_TH and self._ahead(-1, a1, aq) > self.AHEAD_TH:
                sell = a1 + 1
        self.b1 = b1
        self.a1 = a1
        self.tq_b = bq
        self.tq_a = aq
        if self.inv > self.MAX_POS or -self.inv > self.MAX_POS:
            self._unwind()
        if self.TAKE_TH and self.unwind_id is None and now - self.last_take_us >= self.TAKE_COOLDOWN_US:
            if pred > self.TAKE_TH and (not self.TAKE_REDUCE_ONLY or -self.inv >= self.TAKE_MIN_INV > 0
                                         or (self.TAKE_MIN_INV == 0 and self.inv < 0)):
                self._take(1, a1, now)
            elif pred < -self.TAKE_TH and (not self.TAKE_REDUCE_ONLY or self.inv >= self.TAKE_MIN_INV > 0
                                           or (self.TAKE_MIN_INV == 0 and self.inv > 0)):
                self._take(-1, b1, now)
        if self.BANK_Q:
            self._bank(1, buy, b1, bq)
            self._bank(-1, sell, a1, aq)
        self._side(1, buy, b1)
        self._side(-1, sell, a1)

    def _bank(self, sign, target, touch, tq):
        """Maintain the reserve order behind the touch; promote/shrink it when its level is wanted or live."""
        room = self.MAX_POS - sign * self.inv
        expo = 0
        banks = []
        for oid, o in self.orders.items():
            if o[0] != sign:
                continue
            if o[4] == _BANK:
                if o[3] != 2:
                    banks.append((oid, o))
                continue
            if o[3] == 2 and self.OVERSUB and o[4] != _UNWIND and o[4] != _TAKE:
                continue
            expo += o[2]
        free = room - expo
        bp = touch - sign
        have = False
        for oid, o in banks:
            p = o[1]
            behind = sign * (touch - p)
            live = behind <= 0 or (behind == 1 and tq < self.BANK_SAFE)
            if live:
                # At (or about to be at) the touch: it must fit the free band, else drop it.
                if o[3] == 1 and p == target and free >= 1:
                    q = o[2]
                    if q > free:
                        self.modify_order(oid, free)
                        o[2] = free
                        q = free
                    o[4] = sign * (p - touch) if behind > 0 else 0
                    free -= q
                    continue
                self.cancel_order(oid)
                o[3] = 2
                self.n_cancel += 1
                continue
            if behind > self.BANK_FAR:
                self.cancel_order(oid)
                o[3] = 2
                self.n_cancel += 1
                continue
            if p == target and o[3] == 1 and free >= o[2]:
                o[4] = sign * (p - touch)
                free -= o[2]
                continue
            if p == bp:
                have = True
        if have or tq < self.BANK_NEW or bp == target:
            return
        if self.BANK_PINNED and free >= self.BANK_Q:
            return
        # Hard-limit check: |inv + sign*(all same-side resting incl. banks + q)| <= 1000.
        tot = 0
        for o in self.orders.values():
            if o[0] == sign and o[3] != 2:
                tot += o[2]
        q = self.BANK_Q
        if sign * self.inv + tot + q > 950:
            return
        oid = self.send_order(OrderRequest(side=_BUY if sign > 0 else _SELL, price=bp, quantity=q, order_type=_LIMIT))
        self.orders[oid] = [sign, bp, q, 0, _BANK]
        self.n_sent += 1
        self.n_bank += 1

    def _has_at(self, sign, price):
        for o in self.orders.values():
            if o[0] == sign and o[1] == price and o[3] != 2 and o[4] != _UNWIND and o[4] != _TAKE and o[4] != _BANK:
                return True
        return False

    def _ahead(self, sign, price, queue):
        """Market quantity ahead of our best-placed order at `price`, or the whole queue for a new order."""
        best = queue
        ahead = self.ahead
        for oid, o in self.orders.items():
            if o[0] == sign and o[1] == price and o[3] != 2:
                a = ahead.get(oid)
                if a is not None and a < best:
                    best = a
        return best

    def _take(self, sign, price, now):
        """IOC toward the forecast, sized so worst-case inventory stays within the band."""
        expo = 0
        pending_take = False
        for oid, o in self.orders.items():
            if o[0] != sign:
                continue
            if o[4] == _TAKE:
                pending_take = True
            expo += o[2]
        if pending_take:
            return
        room = self.MAX_POS - sign * self.inv - expo
        if self.TAKE_CANCEL and room < self.TAKE_MAX:
            # Free the band held by passive quotes on this side; take next time.
            for oid, o in self.orders.items():
                if o[0] == sign and o[3] != 2 and o[4] != _UNWIND and o[4] != _TAKE:
                    self.cancel_order(oid)
                    o[3] = 2
                    self.n_cancel += 1
        qty = min(self.TAKE_MAX, room)
        if self.TAKE_REDUCE_ONLY:
            qty = min(qty, sign * -self.inv)
        if qty < 1:
            return
        oid = self.send_order(OrderRequest(side=_BUY if sign > 0 else _SELL, price=price,
                                           quantity=qty, order_type=_LIMIT if self.TAKE_LIMIT else _IOC))
        self.orders[oid] = [sign, price, qty, 0, _TAKE]
        self.last_take_us = now
        self.n_take += 1

    def _side(self, sign, target, touch):
        active = 0
        expo = 0
        over = sign * self.inv >= self.MAX_POS
        reducing = sign * self.inv < 0
        tcap = self.TOUCH_CAP_RED if (reducing and self.TOUCH_CAP_RED) else self.TOUCH_CAP
        capped = tcap and target and sign * (target - touch) >= 0
        ladder = ((self.LADDER and capped) or (self.NEWBACK >= 0 and target == touch)) and not over
        lpx = target - sign
        at_t = []
        at_t_q = 0
        lad_q = 0
        for oid, o in self.orders.items():
            if o[0] != sign or o[4] == _BANK:
                continue
            if o[4] == _UNWIND or o[4] == _TAKE:
                expo += o[2]
                continue
            if o[3] == 2:
                if not self.OVERSUB:
                    expo += o[2]
                continue
            if target and o[1] == target and not over:
                active += 1
                q = self.mod_pending.get(oid, o[2]) if self.GUARD_SHRINK else o[2]
                expo += q
                at_t.append((oid, o))
                at_t_q += q
                continue
            if ladder and o[1] == lpx:
                expo += o[2]
                lad_q += o[2]
                continue
            if (self.KEEP_AHEAD >= 0 and target and not over and o[1] == target + sign
                    and self.ahead.get(oid, 1 << 30) <= self.KEEP_AHEAD):
                active += 1
                expo += o[2]
                continue
            self.cancel_order(oid)
            o[3] = 2
            self.n_cancel += 1
            if not self.OVERSUB:
                expo += o[2]
        if capped and at_t_q > tcap and self.TOUCH_SHRINK:
            # A ladder order that became the touch: trim to the cap in place (modify keeps FIFO priority).
            excess = at_t_q - tcap
            for oid, o in reversed(at_t):
                if excess <= 0:
                    break
                if o[3] != 1:
                    continue
                if o[2] > excess:
                    self.modify_order(oid, o[2] - excess)
                    o[2] -= excess
                    expo -= excess
                    excess = 0
                else:
                    self.cancel_order(oid)
                    o[3] = 2
                    self.n_cancel += 1
                    expo -= o[2]
                    excess -= o[2]
                    active -= 1
            at_t_q = tcap
        if not target or active >= self.MAX_ORDERS:
            return
        cap = self.MAX_POS - sign * self.inv - expo
        qty = self.ORDER_SIZE if self.ORDER_SIZE < cap else cap
        if capped and qty > tcap - at_t_q:
            qty = tcap - at_t_q
        if (self.NEWBACK >= 0 and target == touch and at_t and lad_q == 0
                and (self.tq_b if sign > 0 else self.tq_a) >= self.NEWBACK):
            # We already hold the touch: extra band goes one tick back (front of the next level) instead of the
            # back of a long touch queue, where it would fill only as the level depletes.
            qty = 0
        if qty >= 1:
            oid = self.send_order(OrderRequest(side=_BUY if sign > 0 else _SELL, price=target,
                                               quantity=qty, order_type=_LIMIT))
            self.orders[oid] = [sign, target, qty, 0, sign * (target - touch)]
            self.n_sent += 1
            cap -= qty
        if ladder and lad_q == 0 and cap >= self.LADDER_MIN and (self.LADDER or at_t):
            oid = self.send_order(OrderRequest(side=_BUY if sign > 0 else _SELL, price=lpx,
                                               quantity=cap, order_type=_LIMIT))
            self.orders[oid] = [sign, lpx, cap, 0, sign * (lpx - touch)]
            self.n_sent += 1

    def _guard(self, sign):
        """After a fill, cancel the newest same-side quotes until the worst case fits the band."""
        room = self.MAX_POS - sign * self.inv
        live = []
        expo = 0
        for oid, o in self.orders.items():
            if o[0] != sign or o[3] == 2 or o[4] == _UNWIND or o[4] == _BANK:
                continue
            expo += self.mod_pending.get(oid, o[2]) if self.GUARD_SHRINK else o[2]
            if o[4] != _TAKE:
                live.append((oid, o))
        while expo > room and live:
            oid, o = live.pop()
            if self.GUARD_SHRINK:
                cur = self.mod_pending.get(oid, o[2])
                excess = expo - room
                if o[3] == 1 and cur > excess:
                    # Shrink in place: keeps FIFO priority for the part that still fits the band.
                    self.modify_order(oid, cur - excess)
                    self.mod_pending[oid] = cur - excess
                    expo -= excess
                    continue
            self.cancel_order(oid)
            o[3] = 2
            self.n_cancel += 1
            expo -= o[2]

    def _cancel_all(self):
        for oid, o in self.orders.items():
            if o[3] != 2 and o[4] != _UNWIND and o[4] != _TAKE:
                self.cancel_order(oid)
                o[3] = 2
                self.n_cancel += 1

    def _unwind(self):
        if not self.b1:
            return
        if self.unwind_id is not None or self.UNWIND_MULTI:
            if not self.UNWIND_MULTI:
                return
            out_sign = -1 if self.inv > 0 else 1
            pending = 0
            for o in self.orders.values():
                if o[4] == _UNWIND and o[0] == out_sign:
                    pending += o[2]
            excess = (self.inv if self.inv > 0 else -self.inv) - self.MAX_POS - pending
            if excess <= 0:
                return
            if self.inv > 0:
                sign, price = -1, self.b1 - self.UNWIND_SLIP
            else:
                sign, price = 1, self.a1 + self.UNWIND_SLIP
            if price <= 0:
                return
            oid = self.send_order(OrderRequest(side=_BUY if sign > 0 else _SELL, price=price,
                                               quantity=excess, order_type=_IOC))
            self.orders[oid] = [sign, price, excess, 0, _UNWIND]
            if self.unwind_id is None:
                self.unwind_id = oid
            self.n_unwind += 1
            return
        excess = (self.inv if self.inv > 0 else -self.inv) - self.MAX_POS
        if excess <= 0:
            return
        if self.inv > 0:
            sign, price = -1, self.b1 - self.UNWIND_SLIP
        else:
            sign, price = 1, self.a1 + self.UNWIND_SLIP
        if price <= 0:
            return
        oid = self.send_order(OrderRequest(side=_BUY if sign > 0 else _SELL, price=price,
                                           quantity=excess, order_type=_IOC))
        self.orders[oid] = [sign, price, excess, 0, _UNWIND]
        self.unwind_id = oid
        self.n_unwind += 1

    # ---------------------------------------------------------------- private
    def on_private_order_update(self, event):
        oid = event.order_id
        o = self.orders.get(oid)
        if o is None:
            return
        status = event.status
        if status is _PART or status is _FILLED:
            if self.diag is not None:
                self.diag.append((event.timestamp_us, o[0], event.fill_price, event.filled_quantity,
                                  self.ahead.get(oid, -1), self.pred, self.inv, o[4], self.b1, self.a1))
            self.inv += o[0] * event.filled_quantity
            if o[4] == _TAKE:
                self.take_vol += event.filled_quantity
            o[2] = event.remaining_quantity
            if oid in self.mod_pending and self.mod_pending[oid] >= o[2]:
                del self.mod_pending[oid]
            if status is _FILLED:
                self.mod_pending.pop(oid, None)
                del self.orders[oid]
                if oid == self.unwind_id:
                    self.unwind_id = None
            if self.inv > self.MAX_POS or -self.inv > self.MAX_POS:
                self._unwind()
            if self.FILL_GUARD:
                self._guard(o[0])
        elif status is _ACCEPTED:
            if o[3] == 0:
                o[3] = 1
            if o[4] == _TAKE and self.TAKE_LIMIT:
                # Any remainder after crossing rests as an ordinary quote at this price.
                o[4] = 0
        elif status is _MODIFIED:
            o[2] = event.remaining_quantity
            self.mod_pending.pop(oid, None)
        elif status is _CANCELED:
            self.mod_pending.pop(oid, None)
            del self.orders[oid]
            if oid == self.unwind_id:
                self.unwind_id = None
        elif status is _REJECTED:
            self.mod_pending.pop(oid, None)
            if o[3] != 1:
                del self.orders[oid]
                if oid == self.unwind_id:
                    self.unwind_id = None

    def stats(self):
        return {'sent': self.n_sent, 'cancels': self.n_cancel, 'unwinds': self.n_unwind,
                'takes': self.n_take, 'banks': self.n_bank, 'take_vol': self.take_vol,
                'open_orders': len(self.orders), 'inventory': self.inv}
