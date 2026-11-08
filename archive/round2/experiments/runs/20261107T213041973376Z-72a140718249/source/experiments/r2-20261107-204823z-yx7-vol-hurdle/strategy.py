"""push-1m HB5 = Track V candidate + track J/W ENTRY rule (ENTRY_U -0.2 on the reducing side while our best order
there is not at the touch and side*pred in [-0.6, -0.1)).

Track V candidate = HB4-take (track G) + two causal take gates + online forecast-tail calibration.

Track V changes to the take-replace overlay (everything else is HB4-take unchanged):
  TSL_MIN_US  no take within this many us after the last mid change (the forecast's momentum terms spike right after
              a move; such takes lost 0.2-0.6 tick/lot on Round 1 train and on the independent old tape).
  OPPQ_LO     no take when the touch we would take from holds fewer market lots than this (the IOC fills almost
              nothing, cancels our passive quotes and arms the cooldown).
  CAL_*       online tail calibration: every >= 100 ms at spread 1 with |pred| > 0.6 record (sign, mid, |pred|); 1 s
              later regress the realised move in the predicted direction on |pred| through the origin (exponential
              forgetting, prior at K_REF). Take threshold is divided by min(1, slope / K_REF); takes stop below
              ratio CAL_RMIN. On Round 1 the slope is 1.03-1.10 (never binding at K_REF 0.9); on the old tape 0.44.

Base: Track G candidate G1 = HB1 + spread-1 take-replace IOC + E4 fair/edge params.

Derived from hybrid market maker (frozen candidate HB1): queue-aware passive quoting plus a short-horizon price forecast.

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

from math import ceil, floor, log1p, tanh, exp, sqrt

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
_UNWIND = 9
_TAKE = 8



class HybridTakeReplace(BaseStrategy):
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
             'lbq', 'laq', 'dm100', 'dm300')
    # v2: all 25 features, fit on Round 1 train [0, 4740 s), 1 s horizon, target de-meaned
    COEF = (-0.079132, -0.107147, -0.109119, -0.033585, 0.240673, 0.209689,
            -0.037048, -0.082317, 0.003321, -0.002397, -0.021277, 0.035314,
            0.540166, 0.296865, 0.005574, -0.003300, 0.010833, 0.023975,
            0.135250, -0.038498, 0.004525, 0.030644, -0.029629, -0.020413,
            -0.050211)
    INTERCEPT = -0.048796
    COEF2 = None              # optional second-horizon forecast on the same features
    INTERCEPT2 = 0.0
    FAIR_K2 = 0.0
    TRIM_EV = 50_000
    TRIM_MID = 20_000

    TAKE_TH = 0.85
    TAKE_MAX = 200
    TAKE_COOLDOWN_US = 200_000
    TAKE_CANCEL = False      # cancel same-side resting quotes to free band for the take
    TAKE_LIMIT = False        # marketable LIMIT instead of IOC: remainder rests at the old touch
    TAKE_REDUCE_ONLY = False  # only take when it moves inventory toward zero
    TAKE_MIN_INV = 0          # ... and only when |inventory| >= this
    PULL_TH = 0.0
    FAIR_K = 0.75
    INV_SKEW = 0.0            # fair -= INV_SKEW * inventory (ticks per lot)
    TRACK_AHEAD = False
    EDGE_INC = 0.2            # spread-1 edge for the side that increases |inventory| (None = EDGE)
    EDGE_RED = 0.1            # spread-1 edge for the side that reduces |inventory| (None = EDGE)
    EDGE2_INC = None          # same for spread >= 2 (None = EDGE2)
    EDGE2_RED = None
    QAWARE = False            # step back a touch quote that sits deep in the queue without forecast support
    AHEAD_TH = 200            # market lots ahead of our best order at the touch
    QA_PRED_TH = 0.0          # ... unless side * pred exceeds this
    USE_QMM_FAIR = True
    # push-1m lead overlays (0 = off -> identical to HB1)
    HYST = 0.0                # keep an existing more-aggressive order while fair-edge+HYST still supports it
    KEEP_DEEP = 0             # keep existing orders up to KEEP_DEEP ticks behind target (queue priority)
    FAIR_K_S2 = 0.3          # FAIR_K when spread >= 2 (None = FAIR_K)
    PRED_CLIP = 0.0           # clip |pred| (0 = off)
    CAP_EXTRA = 0             # quote capacity beyond the band (relies on fill guard / unwind)
    # ---- track G policy overlays (0 = off -> identical to HB1) ----
    SLOW_EMA_US = 0           # causal slow signal = EMA of fast pred with this time constant (0 = pred itself)
    SLOW_GAIN = 1.0           # causal slow signal multiplier
    LIM_K = 0.0               # per-side inventory limit: lim_long = MAX_POS*clip(LIM0 + LIM_K*slow, LIM_LO, 1)
    LIM0 = 1.0
    LIM_LO = -1.0
    LIM_HYST = 0.0            # flip-controller mode: target sign switches only when |slow| > LIM_HYST
    FLIP = 0                  # 1: flip controller (target +-MAX_POS by sign of slow with hysteresis LIM_HYST)
    FLIP_NEUTRAL = 0          # flip controller: inside the deadband keep both sides (1) or hold target (0)
    TAKE_SLOW_TH = 0.0        # IOC toward slow-signal target when |slow| > this (0 = off)
    TAKE_SLOW_GAP = 100       # ... and target - inv >= this
    STEP_TH = 0.0             # adverse fast pred beyond this -> step the quote back STEP_N more ticks
    STEP_N = 1
    IMP_TH = 0.0              # spread>=2: improve inside spread only when side*pred > IMP_TH (0 = off)
    SIZE_K = 0.0              # confidence size: qty *= clip(SIZE0 + SIZE_K*side*pred, SIZE_MIN, 1)
    SIZE0 = 1.0
    SIZE_MIN = 0.0
    TAKE_OVERSUB = True      # take: cancel same-side passive quotes and size the IOC ignoring them (replace)
    TAKE_TH_INC = 0.0         # extra threshold when the take does not reduce |inventory| (sign*inv >= 0)
    TAKE_S1 = True           # take only when spread == 1
    TAKE_SLIP = 0             # take: IOC limit this many ticks through the touch
    ENTRY_U = -0.2            # track J/W: fair shift on the reducing side while our best order there is not at the touch
    ENTRY_ZLO = -0.6
    ENTRY_ZHI = -0.1
    TSL_MIN_US = 100_000      # track V: no take within this long after a mid change
    OPPQ_LO = 30              # track V: no take when the taken touch has fewer market lots
    CAL_MODE = 1              # track V: online tail calibration of the take threshold (0 = off)
    CAL_LO = 0.6
    CAL_GAP_US = 100_000
    CAL_H_US = 1_000_000
    CAL_N = 300
    CAL_PRIOR_N = 300
    K_REF = 0.9
    CAL_RMIN = 0.3
    FAIR_KF = 0.0             # fair += FAIR_KF * fast

    # Independent policy probes; all prediction coefficients remain historical HB5.
    POLICY_DEFAULTS = dict(FAMILY='', H0=.85, K=0., DISCOUNT=0., VOL_ADD=0.,
        DRIVER='vol', STRENGTH=.5, DEPTH=1, SURPLUS=.1, RETAIN='partial',
        GAIN=.5, QUANTILE=.75, BAND=100, TARGET=0, STATIC_BAND=100)
    SIGMA_REF = PRED_REF = DRIFT_REF = 1.
    DEPTH_P25 = DEPTH_P10 = 100.
    PRED_P25 = .1
    PRED_P75 = PRED_P90 = 1.
    VOL_P75 = VOL_P90 = 1.
    FLOW_P75 = FLOW_P90 = 1.
    LOSS_VAR = 1.

    def __init__(self, **parameters):
        unknown = set(parameters) - set(self.POLICY_DEFAULTS)
        if unknown:
            raise ValueError(f'Unknown policy parameters: {unknown}')
        for key, default in self.POLICY_DEFAULTS.items():
            setattr(self, key, parameters.get(key, default))
        if self.FAMILY not in ('', 'vol', 'scale', 'hybrid', 'size', 'deep', 'retain',
                               'fair', 'toxic', 'capacity', 'target'):
            raise ValueError('Unknown policy family')
        self.FORECAST_SCALE = 1.
        self.OVERSUB = self.TAKE_OVERSUB = False
        self.TAKE_CANCEL = self.RETAIN != 'retain'
        self.EDGE_SIZE_MODE = self.PERSIST_LOW_US = self.PERSIST_HIGH_US = 0
        self.EDGE_WIDTH = .2
        self.policy_t = None
        self.vol2 = self.pred_scale = 0.
        self.policy_vol = self.policy_drift = self.policy_flow = 0.
        self.policy_target = 0.
        self.policy_band = self.STATIC_BAND
        self.policy_depth = ([], [])
        self.policy_counts = {'callbacks': 0, 'active': 0, 'deep_extra_requested': 0,
                              'deep_vwap_surplus_lots': 0., 'wait_skips': 0}
        super().__init__()
        self.inv = 0
        # order id -> [sign, price, remaining, state, kind]; state 0 sent, 1 resting, 2 cancel sent
        self.orders = {}
        self.b1 = 0
        self.a1 = 0
        self.unwind_id = None
        self.pred = 0.0
        self.pred2 = 0.0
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
        self.slow = 0.0
        self.ema = 0.0
        self.ema_t = 0
        self.tgt = 0
        self.lim = (100, 100)
        self.n_take_slow = 0
        self.cal_q = []
        self.cal_i = 0
        self.cal_last = -10**18
        self.cal_sxy = self.CAL_PRIOR_N * self.K_REF * 0.5625
        self.cal_sxx = self.CAL_PRIOR_N * 0.5625
        self.cal_r = 1.0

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
                else:
                    break
        if self.TRACK_AHEAD or self.QAWARE:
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

        pred, qi = self._features(now, b1, a1, bq, aq, bq2, aq2, nb, na, trades)
        pred *= self.FORECAST_SCALE
        self._policy(now, pred, bq, aq, a1 - b1)
        self.policy_depth = (snapshot.asks, snapshot.bids)
        cpred = pred
        if self.SLOW_EMA_US:
            dt = now - self.ema_t
            a = dt / (dt + self.SLOW_EMA_US) if self.ema_t else 1.0
            self.ema += a * (cpred - self.ema)
            self.ema_t = now
            slow = self.SLOW_GAIN * self.ema
        else:
            slow = self.SLOW_GAIN * cpred
        self.pred = pred
        self.slow = slow
        fast = cpred
        spread = a1 - b1
        mid = (a1 + b1) * 0.5
        if self.CAL_MODE:
            self._calib(now, mid, spread, pred)
        fair = mid
        if self.USE_QMM_FAIR:
            if spread == 1:
                adj = 0.096 * qi + 0.296 * qi * qi * qi
            else:
                adj = 0.521 * qi - 0.222 * qi * qi * qi
                if spread > 2:
                    adj *= spread * 0.5
            fair += self.QI_SCALE * adj
        if self.PRED_CLIP:
            pc = self.PRED_CLIP
            pred = pc if pred > pc else (-pc if pred < -pc else pred)
        fk = self.FAIR_K if (spread == 1 or self.FAIR_K_S2 is None) else self.FAIR_K_S2
        if self.FAMILY == 'fair':
            driver = (1. / max(.25, self.policy_vol / self.SIGMA_REF) if self.DRIVER == 'vol'
                      else min(2., abs(pred) / self.PRED_REF) if self.DRIVER == 'confidence'
                      else min(2., (bq + aq) / (2. * self.DEPTH_P25)))
            fk *= max(.25, min(1.75, 1. + self.GAIN * (driver - 1.)))
        if fk:
            fair += fk * pred
        if self.FAIR_K2:
            fair += self.FAIR_K2 * self.pred2
        if self.FAIR_KF:
            fair += self.FAIR_KF * fast
        if self.INV_SKEW:
            fair -= self.INV_SKEW * self.inv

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
        ub = us = 0.0
        if self.ENTRY_U and spread == 1:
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
        if self.STEP_TH:
            if buy and pred < -self.STEP_TH:
                buy -= self.STEP_N
                if buy < b1 - self.MAX_DEPTH - self.STEP_N:
                    buy = 0
            if sell and pred > self.STEP_TH:
                sell += self.STEP_N
                if sell > a1 + self.MAX_DEPTH + self.STEP_N:
                    sell = 0
        if self.IMP_TH and spread > 1:
            if buy > b1 and pred < self.IMP_TH:
                buy = b1
            if sell and sell < a1 and -pred < self.IMP_TH:
                sell = a1
        if self.FAMILY == 'toxic':
            threshold = self.PRED_P75 if self.QUANTILE == .75 else self.PRED_P90
            for sign in (1, -1):
                toxic = (-sign * pred > threshold if self.DRIVER == 'pred' else
                         (bq if sign == 1 else aq) < (self.DEPTH_P25 if self.QUANTILE == .75 else self.DEPTH_P10) and -sign * pred > 0
                         if self.DRIVER == 'queue' else
                         self.policy_vol > (self.VOL_P75 if self.QUANTILE == .75 else self.VOL_P90)
                         and -sign * tanh(self.policy_flow / 1000.) > (self.FLOW_P75 if self.QUANTILE == .75 else self.FLOW_P90))
                if toxic:
                    self.policy_counts['active'] += 1
                    if sign == 1 and buy == b1: buy = b1 - 1
                    if sign == -1 and sell == a1: sell = a1 + 1
        mp = self.policy_band
        if self.FLIP:
            h = self.LIM_HYST
            if slow > h:
                self.tgt = 1
            elif slow < -h:
                self.tgt = -1
            elif self.FLIP_NEUTRAL:
                self.tgt = 0
            if self.tgt > 0:
                lb, ls = mp, -mp
            elif self.tgt < 0:
                lb, ls = -mp, mp
            else:
                lb, ls = mp, mp
        elif self.LIM_K:
            x = self.LIM_K * slow
            lo = self.LIM_LO
            fb = self.LIM0 + x
            fs = self.LIM0 - x
            fb = 1.0 if fb > 1.0 else (lo if fb < lo else fb)
            fs = 1.0 if fs > 1.0 else (lo if fs < lo else fs)
            lb = int(mp * fb)
            ls = int(mp * fs)
        else:
            lb = ls = mp
        if self.FAMILY == 'target':
            # Translate the allowed inventory interval without forcing an IOC.
            width = max(0., mp - abs(self.policy_target))
            lb = min(100, int(width + self.policy_target))
            ls = min(100, int(width - self.policy_target))
        self.lim = (lb, ls)
        self.b1 = b1
        self.a1 = a1
        if self.inv > self.MAX_POS or -self.inv > self.MAX_POS:
            self._unwind()
        if self.TAKE_SLOW_TH and self.unwind_id is None:
            if slow > self.TAKE_SLOW_TH and lb - self.inv >= self.TAKE_SLOW_GAP:
                self._take(1, a1, now)
            elif slow < -self.TAKE_SLOW_TH and ls + self.inv >= self.TAKE_SLOW_GAP:
                self._take(-1, b1, now)
        cooldown = self.TAKE_COOLDOWN_US
        if self.PERSIST_LOW_US:
            cooldown = self.PERSIST_LOW_US if pred * self.last_dir > 0 else self.PERSIST_HIGH_US
        if self.TAKE_TH and self.unwind_id is None and now - self.last_take_us >= cooldown \
                and (not self.TAKE_S1 or spread == 1) and now - self.last_chg_us >= self.TSL_MIN_US \
                and self.cal_r >= self.CAL_RMIN:
            buy_th = sell_th = self.TAKE_TH
            if self.FAMILY == 'hybrid':
                extra = self.VOL_ADD if self.policy_vol > self.VOL_P75 else 0.
                buy_th = max(.6, self.H0 + extra - (self.DISCOUNT if self.inv < 0 else 0.))
                sell_th = max(.6, self.H0 + extra - (self.DISCOUNT if self.inv > 0 else 0.))
            th = buy_th / self.cal_r
            if pred > th + (self.TAKE_TH_INC if self.inv >= 0 else 0.0) and aq >= self.OPPQ_LO \
                    and (not self.TAKE_REDUCE_ONLY or -self.inv >= self.TAKE_MIN_INV > 0
                         or (self.TAKE_MIN_INV == 0 and self.inv < 0)):
                self._take(1, a1, now)
            elif pred < -sell_th / self.cal_r - (self.TAKE_TH_INC if self.inv <= 0 else 0.0) and bq >= self.OPPQ_LO \
                    and (not self.TAKE_REDUCE_ONLY or self.inv >= self.TAKE_MIN_INV > 0
                         or (self.TAKE_MIN_INV == 0 and self.inv > 0)):
                self._take(-1, b1, now)
        h = self.HYST
        kd = self.KEEP_DEEP
        if buy:
            hi = min(a1 - 1, b1 + self.MAX_IMPROVE, floor(fair - eb + h)) if h else buy
            if hi < buy:
                hi = buy
            self._side(1, buy, b1, buy - kd, hi)
        else:
            self._side(1, 0, b1, 1, 0)
        if sell:
            lo = max(b1 + 1, a1 - self.MAX_IMPROVE, ceil(fair + es - h)) if h else sell
            if lo > sell:
                lo = sell
            self._side(-1, sell, a1, lo, sell + kd)
        else:
            self._side(-1, 0, a1, 1, 0)

    def _policy(self, now, pred, bq, aq, spread):
        dm1 = self.last_mid - self.m_v[self.mp[2]]
        dm10 = self.last_mid - self.m_v[self.mp[3]]
        dt = max(0, now - self.policy_t) if self.policy_t is not None else 0
        weight = -exp(-dt / (15e6 / .6931471805599453)) + 1. if dt else 0.
        if self.policy_t is None:
            self.vol2 = self.SIGMA_REF ** 2
            self.pred_scale = self.PRED_REF
        self.vol2 += weight * (dm1 * dm1 - self.vol2)
        self.pred_scale += weight * (abs(pred) - self.pred_scale)
        self.policy_t = now
        self.policy_vol = sqrt(max(0., self.vol2))
        self.policy_drift = dm10
        self.policy_flow = self.cf - self.ev_f[self.fp[2] - 1]
        self.policy_counts['callbacks'] += 1
        if self.FAMILY in ('vol', 'scale'):
            index = (self.policy_vol / self.SIGMA_REF if self.FAMILY == 'vol'
                     else self.pred_scale / self.PRED_REF)
            self.TAKE_TH = min(1.4, max(.6, self.H0 + self.K * (index - 1.)))
        elif self.FAMILY == 'hybrid':
            self.TAKE_TH = self.H0
        if self.FAMILY == 'capacity':
            active = (self.policy_vol > self.SIGMA_REF if self.DRIVER == 'vol' else
                      abs(dm10) > self.DRIFT_REF if self.DRIVER == 'drift' else
                      abs(pred) < self.PRED_P25)
            self.policy_band = self.BAND if active else self.STATIC_BAND
            self.policy_counts['active'] += int(active)
        if self.FAMILY == 'target':
            driver = dm10 / self.DRIFT_REF if self.DRIVER == 'drift' else pred * self.cal_r / self.PRED_REF
            self.policy_target = self.TARGET * max(-1., min(1., driver))

    def _best(self, sign):
        bp = None
        for o in self.orders.values():
            if o[0] != sign or o[3] == 2 or o[4] == _UNWIND or o[4] == _TAKE:
                continue
            if bp is None or sign * (o[1] - bp) > 0:
                bp = o[1]
        return bp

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
        room = self.lim[0 if sign > 0 else 1] - sign * self.inv - expo
        if self.TAKE_OVERSUB:
            expo = 0
            for oid, o in self.orders.items():
                if o[0] != sign:
                    continue
                if o[4] == _UNWIND or o[4] == _TAKE:
                    expo += o[2]
                elif o[3] != 2:
                    self.cancel_order(oid)
                    o[3] = 2
                    self.n_cancel += 1
            room = self.MAX_POS - sign * self.inv - expo
            price = price + sign * self.TAKE_SLIP
        if self.TAKE_CANCEL and room < self.TAKE_MAX:
            # Free the band held by passive quotes on this side; take next time.
            for oid, o in self.orders.items():
                if o[0] == sign and o[3] != 2 and o[4] != _UNWIND and o[4] != _TAKE:
                    self.cancel_order(oid)
                    o[3] = 2
                    self.n_cancel += 1
        if self.RETAIN == 'wait' and any(o[0] == sign and o[4] not in (_UNWIND, _TAKE)
                                         for o in self.orders.values()):
            self.policy_counts['wait_skips'] += 1
            return
        cap = self.TAKE_MAX
        if self.FAMILY == 'size':
            if self.DRIVER == 'confidence':
                factor = min(1., max(.1, abs(self.pred) / self.PRED_REF * self.STRENGTH))
            elif self.DRIVER == 'inventory':
                factor = min(1., max(.1, 1. - self.STRENGTH * sign * self.inv / 100.))
            else:
                edge = max(0., sign * self.pred * self.cal_r - .5)
                factor = min(1., max(.1, self.STRENGTH * edge / max(.25, self.LOSS_VAR)))
            cap = max(1, int(cap * factor))
        if self.EDGE_SIZE_MODE:
            surplus = max(0.0, sign * self.pred * self.cal_r - self.TAKE_TH)
            ramp = min(1.0, surplus / self.EDGE_WIDTH)
            if self.EDGE_SIZE_MODE == 2:
                ramp = 0.5 if ramp < 0.5 else 1.0
            cap = max(1, int(cap * ramp))
        qty = min(cap, room)
        if self.TAKE_REDUCE_ONLY:
            qty = min(qty, sign * -self.inv)
        if self.FAMILY == 'deep':
            remaining = qty
            total = touch_lots = 0
            cost = 0.
            touch = price
            for order in self.policy_depth[0 if sign > 0 else 1]:
                if order.owner != 'market': continue
                distance = sign * (order.price - touch)
                if distance > self.DEPTH - 1: break
                marginal = sign * self.pred * self.cal_r - .5 - distance
                if marginal < self.SURPLUS: break
                lots = min(remaining, order.quantity)
                total += lots
                if distance == 0: touch_lots += lots
                cost += lots * marginal
                remaining -= lots
                price = order.price
                if remaining <= 0: break
            qty = total
            self.policy_counts['deep_extra_requested'] += total - touch_lots
            self.policy_counts['deep_vwap_surplus_lots'] += cost
        if qty < 1:
            return
        oid = self.send_order(OrderRequest(side=_BUY if sign > 0 else _SELL, price=price,
                                           quantity=qty, order_type=_LIMIT if self.TAKE_LIMIT else _IOC))
        self.orders[oid] = [sign, price, qty, 0, _TAKE]
        self.last_take_us = now
        self.n_take += 1

    def _side(self, sign, target, touch, lo, hi):
        active = 0
        expo = 0
        lim = self.lim[0] if sign > 0 else self.lim[1]
        over = sign * self.inv >= lim
        for oid, o in self.orders.items():
            if o[0] != sign:
                continue
            if o[4] == _UNWIND or o[4] == _TAKE:
                expo += o[2]
                continue
            if o[3] == 2:
                if not self.OVERSUB:
                    expo += o[2]
                continue
            if target and lo <= o[1] <= hi and not over:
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
        cap = lim + self.CAP_EXTRA - sign * self.inv - expo
        if self.SIZE_K:
            f = self.SIZE0 + self.SIZE_K * sign * self.pred
            f = 1.0 if f > 1.0 else (self.SIZE_MIN if f < self.SIZE_MIN else f)
            cap = int(cap * f)
        qty = self.ORDER_SIZE if self.ORDER_SIZE < cap else cap
        if qty < 1:
            return
        oid = self.send_order(OrderRequest(side=_BUY if sign > 0 else _SELL, price=target,
                                           quantity=qty, order_type=_LIMIT))
        self.orders[oid] = [sign, target, qty, 0, sign * (target - touch)]
        self.n_sent += 1

    def _guard(self, sign):
        """After a fill, cancel the newest same-side quotes until the worst case fits the band."""
        room = self.MAX_POS - sign * self.inv
        live = []
        expo = 0
        for oid, o in self.orders.items():
            if o[0] != sign or o[3] == 2 or o[4] == _UNWIND:
                continue
            expo += o[2]
            if o[4] != _TAKE:
                live.append((oid, o))
        while expo > room and live:
            oid, o = live.pop()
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
        if self.unwind_id is not None or not self.b1:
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
            if status is _FILLED:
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
        elif status is _CANCELED:
            del self.orders[oid]
            if oid == self.unwind_id:
                self.unwind_id = None
        elif status is _REJECTED:
            if o[3] != 1:
                del self.orders[oid]
                if oid == self.unwind_id:
                    self.unwind_id = None

    def stats(self):
        return {'sent': self.n_sent, 'cancels': self.n_cancel, 'unwinds': self.n_unwind,
                'takes': self.n_take, 'take_vol': self.take_vol,
                'open_orders': len(self.orders), 'inventory': self.inv, 'cal_r': round(self.cal_r, 3),
                'policy': self.policy_counts}
