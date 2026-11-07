# Online-RLS forecast overlay on the HB5-R2-VOL candidate (experiment r2-20261107-201000z-online-rls-forecast).
# Adds an online recursive-least-squares re-estimation of the HB25 forecast weights from causally matured
# labels, behind RLS_* constants (RLS_ON = 0 reproduces the parent file exactly).
# Parent: HB5-R2-VOL frozen candidate (r2-20261107-202500z-hb5-vol-extension): pull-all realized-volatility gate
# (10 s window, 1.5 ticks/sqrt(s)), MAX_POS 100; HB25 forecast refit on Round 2 train [67, 3600 s).
# Base: HB5-R2 reference + causal
# realized-volatility / jump gate and continuous volatility scaling. All controls off = HB5-R2.
# HB5-R2 reference: strategies/hybrid_mm_hb5.py (f2747b98...) with MAX_POS 50 and PULL_TH 0.6 (selected on HB8 Round 2 walk-forward).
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

from math import ceil, floor, log1p, sqrt, tanh

import numpy as np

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
    COEF = (-0.4969608196657444, -0.027917168554150287, -0.09084097578997984, -0.11517430299487381, 0.43562153012697463, 0.027968895359879217,
            -0.03477709884534332, -0.026156633141905822, 0.013292012059221764, -0.004085914299221711, 0.023077924356528747, 0.010240556737941466,
            0.626835054663015, 0.41328340384310325, -0.04115717650323185, 0.006036818504825168, -0.009208442191697553, 0.02886173131199633,
            0.5136937536321259, 0.03605437259061423, 0.014984617138151858, 0.07217377186639358, -0.07558992574138662, 0.01439093740018231,
            0.006655522161163602)
    INTERCEPT = 0.03422616134086689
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
    PULL_TH = 0.6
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
    # ---- R2 volatility regime controls (all 0/False -> HB5-R2 unchanged) ----
    VG_WIN_US = 10000000
    VG_TH = 1.5
    VG_JUMP = 0.0             # gate when one update moves the mid by >= this many ticks; 0 = off
    VG_HOLD_US = 0            # keep the gate on this long after the last trigger
    VG_CAP = 0                # per-side inventory limit while gated (0 = reduce-only passive)
    VG_PULL_ALL = True
    VG_NOTAKE = False         # while gated: no forecast IOC takes
    VG_FLAT = False           # while gated: IOC at the touch for inventory above VG_CAP
    VG_FLAT_MIN = 5           # ... only when the excess is at least this many lots
    VG_FLAT_COOL_US = 200_000  # ... and at most once per this interval
    VS_REF = 0.0              # continuous: per-side limit *= min(1, VS_REF / vol); 0 = off
    VE_K = 0.0                # continuous: edges += VE_K * max(0, vol - VE_REF); 0 = off
    VE_REF = 2.0
    # ---- online RLS forecast layer (RLS_ON = 0 -> parent file unchanged) ----
    RLS_ON = 0                # 1 = re-estimate the forecast weights online with RLS
    RLS_LAM = 0.9999          # forgetting factor per weight update
    RLS_P0 = 0.1              # prior covariance scale: w starts at the file's COEF/INTERCEPT, P = RLS_P0 * I
    RLS_BLEND = 0.0           # pred := (1 - BLEND) * frozen + BLEND * rls
    RLS_STEP_US = 100_000     # sample x for label updates at most once per this many us
    RLS_H_US = 1_005_000      # label horizon: mid(now) - mid(sample) when the label matures
    RLS_WD = 0.0              # per-update shrinkage of w toward the prior weights (0 = pure forgetting)
    RLS_TOPK = 0              # adapt only the K largest-|prior| weights (0 = adapt all)
    RLS_GATE = 0.0            # engage the blend only while online slope >= GATE * frozen slope (0 = always)
    RLS_MIN_N = 300           # ... and only after this many matured labels (slope estimate must be warm)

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
        self.vol = 0.0
        self.vg_q = []
        self.vg_i = 0
        self.vg_sum = 0.0
        self.vg_mid = 0.0
        self.vg_until = -1
        self.vg_on = False
        self.vg_trig = False
        self.n_vg = 0
        self.n_flat = 0
        self.last_flat_us = -10**18
        # RLS state (lazy-initialized on first use so the prior picks up refitted COEF/INTERCEPT)
        self.rls_w = None
        self.rls_P = None
        self.rls_wl = None
        self.rls_w0 = None
        self.rls_m = None
        self.rls_q = []       # matured-label queue: (due_us, augmented x, mid at sample)
        self.rls_i = 0
        self.rls_last = -10**18
        self.rls_x = ()
        self.pred_rls = 0.0
        self.rls_n = 0
        self.rls_engaged = 0
        self.rls_syy = 0.0
        self.rls_see = 0.0
        self.rls_qfy = [0.0, 0.0, 0.0, 0.0]  # EWMA y*pred, pred^2, y*pred_rls, pred_rls^2 (slope diagnostics)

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

    # Verbatim copy of _features that also exposes the feature vector for the online RLS layer.
    # _features itself must stay AST-identical for the remote HB25 refit adapter, so the quoting path
    # calls this copy instead; keep the two bodies in sync (tools/check_feature_copy.py guards it).
    def _features_rls(self, now, b1, a1, bq, aq, bq2, aq2, nb, na, trades):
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
        self.rls_x = x + (1.0,)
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

    def _rls(self, now, mid, pred):
        """Online RLS re-estimation of the HB25 forecast weights from causally matured labels.

        x is sampled at most once per RLS_STEP_US; the label (mid move over the next RLS_H_US)
        matures RLS_H_US later and is only consumed then, so every update uses past data only.
        Weights start lazily at the file's current COEF/INTERCEPT (the remote runner refits those
        per fold before the replay) with prior covariance RLS_P0 * I and forget with factor RLS_LAM.
        Returns the prediction actually used for quoting (blend of frozen and online weights).
        """
        if self.rls_w is None:
            self.rls_w = np.array(tuple(float(c) for c in self.COEF) + (float(self.INTERCEPT),))
            self.rls_P = np.eye(self.rls_w.size) * float(self.RLS_P0)
            self.rls_wl = self.rls_w.tolist()
            self.rls_w0 = self.rls_w.copy()
            k = int(self.RLS_TOPK)
            m = np.ones(self.rls_w.size)
            if 0 < k < self.rls_w.size:
                m[:] = 0.0
                m[np.argsort(-np.abs(self.rls_w0))[:k]] = 1.0
            self.rls_m = m
        xv = self.rls_x
        q = self.rls_q
        i = self.rls_i
        n = len(q)
        if i < n and q[i][0] <= now:
            lam = float(self.RLS_LAM)
            wd = float(self.RLS_WD)
            w = self.rls_w
            P = self.rls_P
            while i < n and q[i][0] <= now:
                item = q[i]
                y = mid - item[2]
                e = y - float(w @ item[1])
                if e == e and -1e9 < e < 1e9:
                    Px = P @ item[1]
                    den = lam + float(item[1] @ Px)
                    if den > 1e-8:
                        K = (Px / den) * self.rls_m
                        w += K * e
                        P = (P - np.outer(K, Px)) / lam
                        if wd:
                            w += wd * (self.rls_w0 - w)
                        self.rls_wl = w.tolist()
                        self.rls_n += 1
                        self.rls_syy = lam * self.rls_syy + y * y
                        self.rls_see = lam * self.rls_see + e * e
                        # Diagnostic quality of the two predictions actually offered at sample time.
                        self.rls_qfy[0] = lam * self.rls_qfy[0] + y * item[3]
                        self.rls_qfy[1] = lam * self.rls_qfy[1] + item[3] * item[3]
                        self.rls_qfy[2] = lam * self.rls_qfy[2] + y * item[4]
                        self.rls_qfy[3] = lam * self.rls_qfy[3] + item[4] * item[4]
                i += 1
            self.rls_P = P
            if i > 50000:
                del q[:i]
                i = 0
            self.rls_i = i
        if now - self.rls_last >= self.RLS_STEP_US:
            self.rls_last = now
            q.append((now + self.RLS_H_US, xv, mid, pred, self._rls_pred(xv)))
        a = self.RLS_BLEND
        if a <= 0.0:
            return pred
        if self.RLS_GATE:
            # Causal evidence gate: only trust the online weights while their realised move per unit
            # forecast (EWMA slope of matured labels) beats the frozen model's by the GATE margin.
            c = self.rls_qfy
            if self.rls_n < self.RLS_MIN_N or c[1] <= 0.0 or c[3] <= 0.0 or c[2] <= 0.0:
                return pred
            if c[2] * c[1] < self.RLS_GATE * c[0] * c[3]:
                return pred
            self.rls_engaged += 1
        pr = self._rls_pred(xv)
        return pr if a >= 1.0 else pred + a * (pr - pred)

    def _rls_pred(self, xv):
        """Forecast of the next RLS_H_US mid move under the current online weights."""
        pr = 0.0
        for c, xi in zip(self.rls_wl, xv):
            pr += c * xi
        self.pred_rls = pr
        return pr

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

        pred, qi = self._features_rls(now, b1, a1, bq, aq, bq2, aq2, nb, na, trades)
        if self.RLS_ON:
            pred = self._rls(now, (a1 + b1) * 0.5, pred)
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
        if self.VG_TH or self.VG_JUMP or self.VS_REF or self.VE_K:
            self._vol(now, mid)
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
        if self.VE_K:
            x = self.VE_K * (self.vol - self.VE_REF)
            if x > 0:
                eb += x
                es += x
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
        mp = self.MAX_POS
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
        if self.VS_REF and self.vol > self.VS_REF:
            f = self.VS_REF / self.vol
            lb = int(lb * f)
            ls = int(ls * f)
        gated = False
        if self.VG_TH or self.VG_JUMP:
            gated = self.vg_trig or now < self.vg_until
            if gated:
                if not self.vg_on:
                    self.vg_on = True
                    self.n_vg += 1
                    self._cancel_all()  # re-quote under the gated limit
                c = self.VG_CAP
                if lb > c:
                    lb = c
                if ls > c:
                    ls = c
                if self.VG_PULL_ALL:
                    buy = 0
                    sell = 0
            else:
                self.vg_on = False
        self.lim = (lb, ls)
        self.b1 = b1
        self.a1 = a1
        if self.inv > self.MAX_POS or -self.inv > self.MAX_POS:
            self._unwind()
        if gated and self.VG_FLAT:
            self._flat(now)
        if self.TAKE_SLOW_TH and self.unwind_id is None:
            if slow > self.TAKE_SLOW_TH and lb - self.inv >= self.TAKE_SLOW_GAP:
                self._take(1, a1, now)
            elif slow < -self.TAKE_SLOW_TH and ls + self.inv >= self.TAKE_SLOW_GAP:
                self._take(-1, b1, now)
        if self.TAKE_TH and not (gated and self.VG_NOTAKE) and self.unwind_id is None \
                and now - self.last_take_us >= self.TAKE_COOLDOWN_US \
                and (not self.TAKE_S1 or spread == 1) and now - self.last_chg_us >= self.TSL_MIN_US \
                and self.cal_r >= self.CAL_RMIN:
            th = self.TAKE_TH / self.cal_r
            if pred > th + (self.TAKE_TH_INC if self.inv >= 0 else 0.0) and aq >= self.OPPQ_LO \
                    and (not self.TAKE_REDUCE_ONLY or -self.inv >= self.TAKE_MIN_INV > 0
                         or (self.TAKE_MIN_INV == 0 and self.inv < 0)):
                self._take(1, a1, now)
            elif pred < -th - (self.TAKE_TH_INC if self.inv <= 0 else 0.0) and bq >= self.OPPQ_LO \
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

    def _vol(self, now, mid):
        """Causal realized variance of market-mid changes over the trailing window; sets gate trigger."""
        q = self.vg_q
        jump = False
        if self.vg_mid:
            d = mid - self.vg_mid
            if d:
                q.append((now, d * d))
                self.vg_sum += d * d
                if self.VG_JUMP and (d if d > 0 else -d) >= self.VG_JUMP:
                    jump = True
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
        trig = jump or (self.VG_TH and self.vol > self.VG_TH)
        if trig:
            self.vg_until = now + self.VG_HOLD_US
        self.vg_trig = trig

    def _flat(self, now):
        """While gated: IOC at the touch for inventory above the gated limit."""
        if self.unwind_id is not None or not self.b1 or now - self.last_flat_us < self.VG_FLAT_COOL_US:
            return
        a = self.inv if self.inv > 0 else -self.inv
        excess = a - self.VG_CAP
        if excess < self.VG_FLAT_MIN:
            return
        if self.inv > 0:
            sign, price = -1, self.b1
        else:
            sign, price = 1, self.a1
        oid = self.send_order(OrderRequest(side=_BUY if sign > 0 else _SELL, price=price,
                                           quantity=excess, order_type=_IOC))
        self.orders[oid] = [sign, price, excess, 0, _UNWIND]
        self.unwind_id = oid
        self.last_flat_us = now
        self.n_flat += 1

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
        room = self.MAX_POS - sign * self.inv - expo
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
                'gate_activations': self.n_vg, 'flattens': self.n_flat,
                'rls_updates': self.rls_n, 'rls_engaged': self.rls_engaged,
                'rls_1mr2': round(1.0 - self.rls_see / self.rls_syy, 3) if self.rls_syy > 0 else None,
                'slope_frozen': round(self.rls_qfy[0] / self.rls_qfy[1], 3) if self.rls_qfy[1] > 0 else None,
                'slope_rls': round(self.rls_qfy[2] / self.rls_qfy[3], 3) if self.rls_qfy[3] > 0 else None}
