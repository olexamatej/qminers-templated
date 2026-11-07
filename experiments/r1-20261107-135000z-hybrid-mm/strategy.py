"""Hybrid market maker: queue-aware passive quoting plus a short-horizon price forecast.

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
_PROBE = 7
_TAKE = 8


class HybridMarketMaker(BaseStrategy):
    MAX_POS = 100
    ORDER_SIZE = 200
    MAX_ORDERS = 5
    EDGE = 0.2
    EDGE2 = 0.6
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
    # v1: base features, fit on train [0, 4740 s), intercept dropped
    COEF = (0.1038, 0.2379, -0.1632, -0.0889, 0.4016, 0.4870, -0.0075, -0.1505, -0.0002, -0.0020, 0.0055,
            0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
    INTERCEPT = 0.0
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
    FAIR_K = 0.0
    INV_SKEW = 0.0            # fair -= INV_SKEW * inventory (ticks per lot)
    FAIR_K3 = 0.0             # extra cubic forecast shift: fair += FAIR_K3 * pred**3
    TRANS_TH = 0.0            # >0: also step back a touch quote when P(touch moves away within H) > TRANS_TH
    COEF_TB = None            # linear-probability model: bid drops (on the v3 feature vector)
    INT_TB = 0.0
    COEF_TA = None            # ask rises
    INT_TA = 0.0
    RESERVE = 0               # >0: rest this many lots at unreachable prices so the exchange's 1000-lot
                              # admission check enforces inv + resting <= 100 per side (e.g. 900)
    RES_ASK_MULT = 10         # reservation ask price = first ask * this; reservation bid price = 1
    PROBE_Q = 0               # with reservations: while a side has no room, keep sending this many lots
    PROBE_EVERY_US = 2_000    # ... at most this often; the exchange rejects them unless room opened
    BAND_EXT = 0              # extra lots per side allowed beyond the +-100 band during a two-sided burst
    BURST_US = 50_000         # burst window
    BURST_VOL = 150           # aggressive volume needed on BOTH sides inside the window
    BREACH_MAX_US = 0         # wait this long for a passive reversal before the IOC unwind (0 = immediate)
    SEED_FRAC = 0.0           # keep this share of side capacity one tick behind the target (aged queue seed)
    SEED_TOL = 5              # lots of seed excess tolerated before trimming
    RET_H = 0.0               # hysteresis: after retreating one tick, return to the touch only if the signal clears edge + RET_H
    RET_H_RED = None          # same for the inventory-reducing side (None = RET_H)
    GUARD_SHRINK = False      # fill guard shrinks the marginal order (modify keeps priority) instead of cancelling it
    UNWIND_MULTI = False      # unwind covers every breach, not only the first in flight
    KEEP_AHEAD = -1           # >=0: keep a touch order with <= this many market lots ahead when the target steps back
    K_RED_MULT = 1.0          # forecast shift multiplier for the side that reduces |inventory|
    FAIR_K_SP2 = None         # forecast weight when spread >= 2 (None = FAIR_K)
    TRACK_AHEAD = False
    EDGE_INC = None           # spread-1 edge for the side that increases |inventory| (None = EDGE)
    EDGE_RED = None           # spread-1 edge for the side that reduces |inventory| (None = EDGE)
    EDGE2_INC = None          # same for spread >= 2 (None = EDGE2)
    EDGE2_RED = None
    QAWARE = False            # step back a touch quote that sits deep in the queue without forecast support
    AHEAD_TH = 200            # market lots ahead of our best order at the touch
    QA_PRED_TH = 0.0          # ... unless side * pred exceeds this
    USE_QMM_FAIR = True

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
        self.res_ids = {}         # reservation order id -> sign
        self.res_live = 0
        self.now = 0
        self.last_probe = {1: -10**18, -1: -10**18}
        self.n_probe = 0
        self.n_probe_ok = 0
        self.bq_ev = []           # (ts, buy vol, sell vol) for the burst window
        self.bq_i = 0
        self.bq_b = 0
        self.bq_s = 0
        self.burst = False
        self.breach_us = None
        self.n_burst_quotes = 0
        self.stale_fill_vol = 0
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
        self.take_vol = 0
        self.ahead = {}           # our order id -> market qty ahead of it at its price (last snapshot)
        self.diag = None          # research only: list of fill records when not None

    # ----------------------------------------------------------------- features
    def _features(self, now, b1, a1, bq, aq, bq2, aq2, nb, na, trades):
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
        if fp[0] > self.TRIM_EV:          # trim consumed history (all pointers are >= fp[4])
            cut = fp[4] - 1
            del ev_t[1:cut]
            del ev_f[1:cut]
            del self.ev_v[1:cut]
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
        self.now = now
        if self.RESERVE and not self.res_ids and b1 and a1:
            for sign, price in ((1, 1), (-1, a1 * self.RES_ASK_MULT)):
                rid = self.send_order(OrderRequest(side=_BUY if sign > 0 else _SELL, price=price,
                                                   quantity=self.RESERVE, order_type=_LIMIT))
                self.res_ids[rid] = sign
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
        if self.BAND_EXT:
            vb = vs = 0
            for t in trades:
                if t.taker_owner == 'market':
                    if t.book_side == 'ask':
                        vb += t.quantity
                    else:
                        vs += t.quantity
            ev = self.bq_ev
            if vb or vs:
                ev.append((now, vb, vs))
                self.bq_b += vb
                self.bq_s += vs
            cut = now - self.BURST_US
            i = self.bq_i
            while i < len(ev) and ev[i][0] <= cut:
                self.bq_b -= ev[i][1]
                self.bq_s -= ev[i][2]
                i += 1
            if i > 10_000:
                del ev[:i]
                i = 0
            self.bq_i = i
            self.burst = self.bq_b >= self.BURST_VOL and self.bq_s >= self.BURST_VOL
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
        if self.TRANS_TH and spread == 1:
            x = self.x
            if buy == b1:
                pb = self.INT_TB
                for c, xi in zip(self.COEF_TB, x):
                    pb += c * xi
                if pb > self.TRANS_TH:
                    buy = b1 - 1
            if sell == a1:
                pa = self.INT_TA
                for c, xi in zip(self.COEF_TA, x):
                    pa += c * xi
                if pa > self.TRANS_TH:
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
        if self.inv > self.MAX_POS or -self.inv > self.MAX_POS:
            if self.breach_us is None:
                self.breach_us = now
            if now - self.breach_us >= self.BREACH_MAX_US:
                self._unwind()
        else:
            self.breach_us = None
        if self.TAKE_TH and self.unwind_id is None and now - self.last_take_us >= self.TAKE_COOLDOWN_US:
            if pred > self.TAKE_TH and (not self.TAKE_REDUCE_ONLY or -self.inv >= self.TAKE_MIN_INV > 0
                                         or (self.TAKE_MIN_INV == 0 and self.inv < 0)):
                self._take(1, a1, now)
            elif pred < -self.TAKE_TH and (not self.TAKE_REDUCE_ONLY or self.inv >= self.TAKE_MIN_INV > 0
                                           or (self.TAKE_MIN_INV == 0 and self.inv > 0)):
                self._take(-1, b1, now)
        if self.SEED_FRAC:
            self._side_seed(1, buy)
            self._side_seed(-1, sell)
        else:
            self._side(1, buy, b1)
            self._side(-1, sell, a1)

    def _has_at(self, sign, price):
        for o in self.orders.values():
            if o[0] == sign and o[1] == price and o[3] != 2 and o[4] != _UNWIND and o[4] != _TAKE:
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
        over = sign * self.inv >= self.MAX_POS + (self.BAND_EXT if self.burst else 0)
        probe_pending = False
        for oid, o in self.orders.items():
            if o[0] != sign:
                continue
            if o[4] == _PROBE:
                probe_pending = True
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
                expo += self.mod_pending.get(oid, o[2]) if self.GUARD_SHRINK else o[2]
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
        if not target or active >= self.MAX_ORDERS:
            return
        cap = self.MAX_POS - sign * self.inv - expo
        if self.BAND_EXT and self.burst:
            cap += self.BAND_EXT
            self.n_burst_quotes += 1
        qty = self.ORDER_SIZE if self.ORDER_SIZE < cap else cap
        if qty < 1:
            if (self.PROBE_Q and self.res_live == 2 and not probe_pending
                    and self.now - self.last_probe[sign] >= self.PROBE_EVERY_US):
                # Exchange-checked probe: accepted only if our other side filled before it lands.
                oid = self.send_order(OrderRequest(side=_BUY if sign > 0 else _SELL, price=target,
                                                   quantity=self.PROBE_Q, order_type=_LIMIT))
                self.orders[oid] = [sign, target, self.PROBE_Q, 0, _PROBE]
                self.last_probe[sign] = self.now
                self.n_probe += 1
            return
        oid = self.send_order(OrderRequest(side=_BUY if sign > 0 else _SELL, price=target,
                                           quantity=qty, order_type=_LIMIT))
        self.orders[oid] = [sign, target, qty, 0, sign * (target - touch)]
        self.n_sent += 1

    def _side_seed(self, sign, target):
        """Like _side, but keep SEED_FRAC of capacity one tick behind `target` so it ages in that queue."""
        cap_total = self.MAX_POS - sign * self.inv
        over = sign * self.inv >= self.MAX_POS
        ps = target - sign if target else 0
        if ps <= 0:
            ps = 0
        core = []
        seed = []
        fixed = 0
        for oid, o in self.orders.items():
            if o[0] != sign:
                continue
            if o[4] == _UNWIND or o[4] == _TAKE:
                fixed += o[2]
                continue
            if o[3] == 2:
                continue
            if target and not over and o[1] == target:
                core.append(o)
                continue
            if ps and not over and o[1] == ps:
                seed.append((oid, o))
                continue
            self.cancel_order(oid)
            o[3] = 2
            self.n_cancel += 1
        if not target or over:
            return
        seed_goal = int(self.SEED_FRAC * cap_total + 0.5)
        seed_expo = 0
        for _, o in seed:
            seed_expo += o[2]
        while seed and seed_expo > seed_goal + self.SEED_TOL:
            oid, o = seed.pop()          # newest first; the oldest seed keeps its age
            self.cancel_order(oid)
            o[3] = 2
            self.n_cancel += 1
            seed_expo -= o[2]
        core_expo = 0
        for o in core:
            core_expo += o[2]
        room = cap_total - fixed - core_expo - seed_expo
        core_goal = cap_total - seed_goal
        side = _BUY if sign > 0 else _SELL
        if room > 0 and len(core) < self.MAX_ORDERS and core_expo < core_goal:
            q = min(self.ORDER_SIZE, room, core_goal - core_expo)
            if q >= 1:
                oid = self.send_order(OrderRequest(side=side, price=target, quantity=q, order_type=_LIMIT))
                self.orders[oid] = [sign, target, q, 0, 0]
                self.n_sent += 1
                room -= q
        if ps and room > 0 and len(seed) < self.MAX_ORDERS and seed_expo < seed_goal:
            q = min(room, seed_goal - seed_expo)
            if q >= 1:
                oid = self.send_order(OrderRequest(side=side, price=ps, quantity=q, order_type=_LIMIT))
                self.orders[oid] = [sign, ps, q, 0, 0]
                self.n_sent += 1

    def _guard(self, sign):
        """After a fill, cancel the newest same-side quotes until the worst case fits the band."""
        room = self.MAX_POS - sign * self.inv + (self.BAND_EXT if self.burst else 0)
        live = []
        expo = 0
        for oid, o in self.orders.items():
            if o[0] != sign or o[3] == 2 or o[4] == _UNWIND or o[4] == _PROBE:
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
            rs = self.res_ids.get(oid)
            if rs is not None:
                if event.status is _ACCEPTED:
                    self.res_live += 1
                elif event.status is _PART or event.status is _FILLED:
                    self.inv += rs * event.filled_quantity   # should never happen; keep books right
                elif event.status is _CANCELED or event.status is _REJECTED:
                    self.res_live -= 1 if event.status is _CANCELED else 0
            return
        status = event.status
        if status is _PART or status is _FILLED:
            if self.diag is not None:
                self.diag.append((event.timestamp_us, o[0], event.fill_price, event.filled_quantity,
                                  self.ahead.get(oid, -1), self.pred, self.inv, o[4], self.b1, self.a1, o[3]))
            if o[3] == 2:
                self.stale_fill_vol += event.filled_quantity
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
                if self.breach_us is None:
                    self.breach_us = event.timestamp_us
                if self.BREACH_MAX_US <= 0:
                    self._unwind()
            else:
                self.breach_us = None
            if self.FILL_GUARD:
                self._guard(o[0])
        elif status is _ACCEPTED:
            if o[3] == 0:
                o[3] = 1
            if o[4] == _PROBE:
                o[4] = 0
                self.n_probe_ok += 1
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
                'takes': self.n_take, 'take_vol': self.take_vol, 'stale_fill_vol': self.stale_fill_vol,
                'burst_quotes': self.n_burst_quotes, 'probes': self.n_probe, 'probes_ok': self.n_probe_ok,
                'reservations_live': self.res_live,
                'open_orders': len(self.orders), 'inventory': self.inv}
