# Frozen Track Z policy; both USE_R/USE_U=False reproduce HB5.
# Track Z: HB5 with optional R causal expert gate and U richer forecast.
# U coefficients fit before 2340s; R alternate fit before old-tape 2875s.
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

from math import ceil, floor, log1p, tanh, exp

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
    USE_R = True
    USE_U = True
    U_PREFIX_BASE = True
    U_BASE_COEF = (-0.09004748867746212, -0.09650527949491704, -0.06305532352665795, -0.022908398992138798, 0.23939617432544072, 0.19580985110110546, 0.009568591944138031, -0.061853866572547066, -0.004539595614292325, -0.003807435831226677, -0.021108731657889367, 0.03521822787839558, 0.5477598108051499, 0.31041119193069927, 0.005013757680797414, 0.014955881010755389, 0.01285930328325529, 0.027822156783764134, 0.125447467071579, -0.0434823137548339, -0.010759548657610233, 0.037623132542780977, -0.02356120738630195, -0.00870112301088495, -0.0665593526534821)
    U_BASE_INTERCEPT = -0.2690693732302998
    R_SKILL = False
    U_MIX = 0.5
    # Overlay-specific policy knobs leave flags-off HB5 exactly unchanged.
    Z_TAKE_TH = 0.9
    Z_FAIR_K = 0.75
    SKILL_TAU = 180.0
    SKILL_PRIOR_SECONDS = 30.0
    EXPERT_TAU = 120.0
    EXPERT_WARM_SECONDS = 60.0
    EXPERT_MIN_REL = 0.05
    EXPERT_TEMPERATURE = 0.02
    ALT_COEF = (0.15670876732250974, -0.01920921077539079, 4.961309141293668e-16, -0.5487657975878363, -0.040694024755227626, -0.08189287136225588, -0.012438678768219972, -0.007060616003267514, 0.007255893730398761, -0.003185033944119923, -0.0034044038004819527, 1.0626880284664926, -0.025763528320386187, -0.14751032501395644, 0.004629796228856166, 0.0, 0.0, 0.006936234607524889, 0.3381341031653972, 0.0, 0.0, 0.026163407270954907, -0.026163407270954907, 0.23557568997799228, 0.2997984017414592)
    ALT_COEF_WIDE = (0.23087522114937029, -0.31259200347381366, 0.23087522114937142, -0.18253882355942522, -0.05153909910610728, -0.06964100549026611, -0.015359083448069674, 0.05558620138558215, -0.0014773209328745786, -0.0021609775266363757, -0.0575786022326831, 0.2702178587752157, -0.3364204235282659, -0.04991759729743086, -0.03185091308428231, 0.0, 0.0, 0.05253630798862731, -0.04772449413471999, 0.0, 0.0, 0.12211093105323573, -0.12211093105323573, -0.017752317770217213, 0.08282525480277428)
    U_COEF = (-0.005791840439465684, 0.016511595217353407, 0.08228934717765828, 0.015874210976129028, 0.22377810913155222, 0.026892323746170756, 0.01906509478564385, -0.16499298714183624, -0.037642507421641436, -0.0037258265236515984, -0.0072144524378030045, -0.034800951247188086, 0.05703371421943393, 0.16473725227437513, 0.003329938054503577, 0.04643574937819529, 0.013186311465091792, -0.008534048093490239, 0.02621220185052011, -0.041885276827043516, -0.012996685778194501, 0.03679358199094665, -0.015499082524158998, -0.11041994483336927, -0.13751371504826942)
    U_INTERCEPT = -0.4473124841042567
    U_ECOEF = (-0.02866133045545798, 0.01797576597449593, -0.0026986080976799474, 0.02990451687355051, 0.045870229944906506, -0.007376022976314761, -0.05665258542577366, -0.14000880048628891, 0.0295783304680357, -0.06765489946261688, 0.0232507094581901, 0.032125142015236405, -0.07658872327595428, -0.019896207055155025, 0.008959768590189213, 0.0014614780819757912, 0.028824908649319303, -0.07760335249845779, 0.022492735401414256, 0.02879924011954904, -0.19335601452954634, 0.0564055820698903, 0.0030547389823818816, -0.05808191560776293, 0.013657695480996893, 0.09241494689991504, -0.022621096751857646, -0.007850326503989714, 0.06580633543606516, -0.04117262622160533, -0.0404357415878949, 0.005409393435828657, 0.004355898706598931, -0.00800131875920194, -0.006775615847175206, 0.002230682659477038, 0.008545378890548466, -0.010117229580147326, 0.0249449520714862, -0.03716112986518858, -0.011290990412903108, -0.056445299105719826, 0.03779907750670251, -0.010536045748099443, -0.01807398982830405, 0.018843163864082902, -0.039205721184260155, 0.017560857164442528, -0.003265426381200543, 0.013623476082084808, 0.009690429266736265, -0.015611881808232125, 0.01882746772994356, 0.2266787930112234, 0.2894701754714255, 0.08507915260643685, -0.04922040883010528, -0.04988603535952491, -0.3138128331287288, -0.03028132460911108, 0.7925831325836059, 0.21323788380520156, -0.08173573001197985, -0.016451633776549637, 0.668043026506069, -0.08714812166042266, -0.06892119418599292, 0.159130732674588, -0.047198666192186836, 0.2188944978592198, 0.033566147094603406, 0.08951221701741345, -0.06643412728659842, -0.02733802885829792, 0.003862324491518506, 0.005445137340220563, 0.006977199857116475, 0.09433078325505402, 0.12752861715961197, -0.09502868860604483, -0.024415385341585556, -0.062341322491071494, -0.013428345001290117, 0.015177352178859214, 0.14765580442271, 0.0031933763920130092, 0.07381085846262507, 0.08955278107959642, 0.0422756788081989, 0.01936275328886369, -0.14017712447073677, 0.12665184627298667, -0.05739799517667528, -0.0668512628210268, -0.057152400686391096, -0.08717328238272659, 0.16069871945040995, 0.05475353254464576, 0.04533702484788657, -0.05083645644701464, 0.09445373530745602, 0.11030544366138353, 0.032381566230031904, -0.07741191278378594, 0.0020180476524318544)
    U_EINTERCEPT = 0.0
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

    def __init__(self, safe_reserve=False, take_size="fixed", take_cap=200,
                 queue_ahead=-1, queue_marginal=1.3, queue_flow=False,
                 soft_band=100, replenish=1.0, aligned_band=False,
                 wide_policy="base", wide_fk=0.3, cooldown_us=200000,
                 freshness_us=100000, conditional_timing=False,
                 terminal_end_us=0, forecast_scale=1.0):
        super().__init__()
        self.safe_reserve = safe_reserve
        self.take_size = take_size
        self.TAKE_MAX = take_cap
        self.queue_ahead = queue_ahead
        self.queue_marginal = queue_marginal
        self.queue_flow = queue_flow
        self.soft_band = soft_band
        self.replenish = replenish
        self.aligned_band = aligned_band
        self.wide_policy = wide_policy
        self.FAIR_K_S2 = wide_fk
        self.TAKE_COOLDOWN_US = cooldown_us
        self.TSL_MIN_US = freshness_us
        self.conditional_timing = conditional_timing
        self.terminal_end_us = terminal_end_us
        self.forecast_scale = forecast_scale
        self.reserve_side = 0
        self.reserve_until = -1
        self.market_depth = (0, 0)
        self.queue_skips = 0
        self.flow_time = -1
        self.flow_ema = [0.0, 0.0]
        self.cancel_ema = [0.0, 0.0]
        self.prev_depth = (0, 0)
        self.prev_touch = (0, 0)
        self.TRACK_AHEAD = queue_ahead >= 0 or queue_flow
        self.transfer_pending = []
        self.transfer_si = 0
        self.transfer_ei = 0
        self.transfer_next_us = 0
        self.transfer_prev_mid = 0.0
        self.transfer_first_us = -1
        self.transfer_last_update_us = -1
        self.skill_xy = 0.0
        self.skill_xx = 0.0
        self.skill_gain = 1.0
        self.calibrated_sse = 0.0
        self.expert_loss0 = 0.0
        self.expert_loss1 = 0.0
        self.expert_weight = 0.0
        self.transfer_count = 0
        self.forecast_sse = 0.0
        self.base_sse = 0.0
        self.alt_sse = 0.0
        self.label_sum = 0.0
        self.label_sum2 = 0.0
        self.transfer_prev_us = -1
        self.expert_active_us = 0
        self.expert_weighted_us = 0.0
        self.expert_elapsed_us = 0
        self.expert_max_pending = 0
        self.ema_last = -100000
        self.ema_state = None
        self.r_t = [-1]
        self.r_v = [(0.0,)*7]
        self.r_p = [1]*5
        self.r_sum = [0.0]*7
        self.r_pending_ts = -1
        self.r_pending = {}
        self.robust_values = (0.0,)*35
        self.ext = ()
        self.feature_x = ()
        self.qhist = []
        self.qptr = [0, 0, 0, 0]
        self.qprev = None
        self.birth_b = {}
        self.birth_a = {}
        self.cofi = 0.0
        self.ccancel = 0.0
        self.cinsert = 0.0
        self.take_pred = 0.0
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
        self.feature_x = x
        if self.USE_U:
            xx = x + self.ext
            v = [xx[j] for j in (0, 12, 4, 13, 38, 34)]
            if self.ema_state is None:
                self.ema_state = [v[:], v[:], v[:]]
                self.ema_last = now
            elif now - self.ema_last >= 20000:
                for k, w in enumerate((200000, 1000000, 5000000)):
                    decay = exp(-(now - self.ema_last) / w)
                    for j in range(6):
                        self.ema_state[k][j] = decay * self.ema_state[k][j] + (1 - decay) * v[j]
                self.ema_last = now
            ext = self.ext + tuple(value for state in self.ema_state for value in state) + self.robust_values
            richer = self.U_INTERCEPT
            for c, xi in zip(self.U_COEF, x):
                if c:
                    richer += c * xi
            richer += self.U_EINTERCEPT
            for c, xi in zip(self.U_ECOEF, ext):
                richer += c * xi
            blend_base = p
            if self.U_PREFIX_BASE:
                blend_base = self.U_BASE_INTERCEPT
                for c, xi in zip(self.U_BASE_COEF, x):
                    blend_base += c * xi
            p = blend_base + self.U_MIX * (richer - blend_base)
        if self.USE_R:
            alt = 0.0
            alt_coef = self.ALT_COEF if spread == 1 else self.ALT_COEF_WIDE
            for c, xi in zip(alt_coef, x):
                if c:
                    alt += c * xi
            p = self._transfer(now, mid, p, alt)
        return p, qi

    def _transfer(self, now, mid, base, alt):
        pending = self.transfer_pending
        si = self.transfer_si
        ei = self.transfer_ei
        # Wait strictly beyond each endpoint, including final same-timestamp rows.
        while si < len(pending) and pending[si][0] < now:
            pending[si][4] = self.transfer_prev_mid
            si += 1
        while ei < si and pending[ei][1] < now:
            row = pending[ei]
            y = self.transfer_prev_mid - row[4]
            dt = 0.1 if self.transfer_last_update_us < 0 else (row[1] - self.transfer_last_update_us) / 1_000_000.0
            sw = 1.0 - exp(-dt / self.SKILL_TAU)
            self.skill_xy += sw * (row[2] * y - self.skill_xy)
            self.skill_xx += sw * (row[2] * row[2] - self.skill_xx)
            w = 1.0 - exp(-dt / self.EXPERT_TAU)
            self.expert_loss0 += w * ((y - row[6]) ** 2 - self.expert_loss0)
            self.expert_loss1 += w * ((y - row[3]) ** 2 - self.expert_loss1)
            self.transfer_last_update_us = row[1]
            self.transfer_count += 1
            self.forecast_sse += (y - row[5]) ** 2
            self.base_sse += (y - row[2]) ** 2
            self.calibrated_sse += (y - row[6]) ** 2
            self.alt_sse += (y - row[3]) ** 2
            self.label_sum += y
            self.label_sum2 += y * y
            ei += 1
        if ei > 1024:
            del pending[:ei]
            si -= ei
            ei = 0
        self.transfer_si = si
        self.transfer_ei = ei
        if self.transfer_first_us < 0:
            self.transfer_first_us = now
        age = (now - self.transfer_first_us) / 1_000_000.0
        rel = (self.expert_loss0 - self.expert_loss1) / max(0.0001, self.expert_loss0)
        self.expert_weight = max(0.0, min(1.0, (rel - self.EXPERT_MIN_REL) / self.EXPERT_TEMPERATURE))
        if age < self.EXPERT_WARM_SECONDS:
            self.expert_weight = 0.0
        prior = max(0.0, self.SKILL_PRIOR_SECONDS / max(1.0, self.SKILL_TAU)) * exp(-age / self.SKILL_TAU)
        slope = (self.skill_xy + 0.15 * prior) / max(0.000001, self.skill_xx + 0.15 * prior)
        self.skill_gain = max(0.0, min(1.0, slope))
        if not self.R_SKILL:
            self.skill_gain = 1.0
        calibrated = base * self.skill_gain
        pred = calibrated + self.expert_weight * (alt - calibrated)
        if now >= self.transfer_next_us:
            pending.append([now + 5000, now + 1005000, base, alt, 0.0, pred, calibrated])
            self.transfer_next_us = now + 100000
        self.expert_max_pending = max(self.expert_max_pending, len(pending) - ei)
        if self.transfer_prev_us >= 0:
            dt_us = now - self.transfer_prev_us
            self.expert_elapsed_us += dt_us
            self.expert_weighted_us += dt_us * self.expert_weight
            if self.expert_weight > 0:
                self.expert_active_us += dt_us
        self.transfer_prev_mid = mid
        self.transfer_prev_us = now
        return pred

    def _robust(self, now, trades):
        if now != self.r_pending_ts:
            if self.r_pending:
                for sign, qty in self.r_pending.values():
                    values = (sign,sign*min(qty,50),sign*min(qty,200),sign*qty**0.5,
                              sign if qty<=50 else 0,sign if qty>=200 else 0,1)
                    for j in range(7):
                        self.r_sum[j] += values[j]
                self.r_t.append(self.r_pending_ts)
                self.r_v.append(tuple(self.r_sum))
            self.r_pending_ts = now
            self.r_pending = {}
        for t in trades:
            if t.taker_owner == 'market':
                old = self.r_pending.get(t.taker_order_id)
                sign = 1 if t.book_side == 'ask' else -1
                self.r_pending[t.taker_order_id] = (sign,t.quantity+(old[1] if old else 0))
        vals = []
        for k, window in enumerate((100000,300000,1000000,3000000,10000000)):
            i = self.r_p[k]
            while i<len(self.r_t) and self.r_t[i]<=now-window:
                i += 1
            self.r_p[k] = i
            old = self.r_v[i-1]
            scale = (2.0,3.0,6.0,12.0,25.0)[k]
            for j, units in enumerate((1.0,50.0,100.0,8.0,1.0,1.0)):
                vals.append(tanh((self.r_sum[j]-old[j])/(scale*units)))
            vals.append(log1p(self.r_sum[6]-old[6]))
        if self.r_p[4]>3000:
            cut=self.r_p[4]-1
            del self.r_t[:cut]
            del self.r_v[:cut]
            for k in range(5):
                self.r_p[k]-=cut
        return tuple(vals)

    def _extra(self, snapshot, trades, b1, a1, bq, aq, nb, na):
        now = snapshot.timestamp_us
        qi = (bq - aq) / (bq + aq)
        ni = (nb - na) / (nb + na)
        sp = a1 - b1
        values = []
        side_stats = []
        for book, touch, sign, births in ((snapshot.bids, b1, 1, self.birth_b),
                                           (snapshot.asks, a1, -1, self.birth_a)):
            first = front4 = square = mx = small = large = count2 = count3 = qty3 = 0
            age = agev = oldqty = 0.0
            fresh = {}
            count = 0
            for o in book:
                if o.owner != 'market':
                    continue
                depth = sign * (touch - o.price)
                if depth > 2:
                    break
                if depth == 2:
                    count3 += 1
                    qty3 += o.quantity
                elif depth == 1:
                    count2 += 1
                elif depth == 0:
                    count += 1
                    q = o.quantity
                    if count == 1:
                        first = q
                    if count <= 4:
                        front4 += q
                    square += q*q
                    mx = max(mx, q)
                    small += q <= 20
                    large += q >= 100
                    born = births.get(o.order_id, now)
                    fresh[o.order_id] = born
                    a = log1p((now-born)/1000.0)
                    age += a
                    agev += a*q
                    if now-born > 200_000:
                        oldqty += q
            side_stats.append((first,front4,square,mx,small,large,count2,count3,qty3,age/max(1,count),agev,oldqty))
            if sign == 1:
                self.birth_b = fresh
            else:
                self.birth_a = fresh
        B, A = side_stats
        def imb(b,a):
            return (b-a)/(b+a+1.0)
        for k in (0,1,2,3,4,5,6,7,8):
            values.append(imb(B[k], A[k]))
        values.extend((B[2]/(bq*bq+1)-A[2]/(aq*aq+1),
                       B[3]/bq-A[3]/aq, B[4]/nb-A[4]/na,
                       B[5]/nb-A[5]/na, B[9]-A[9],
                       B[10]/bq-A[10]/aq, B[11]/bq-A[11]/aq,
                       ni*ni*ni, qi*ni*ni, ni*qi*qi, qi*ni,
                       ni if sp>1 else 0.0,
                       ni/(1.0+log1p(bq+aq)),
                       qi/(1.0+log1p(nb+na)),
                       tanh((bq/nb-aq/na)/100.0)))
        bv = sv = 0
        for t in trades:
            if t.taker_owner == 'market':
                if t.book_side == 'ask':
                    bv += t.quantity
                else:
                    sv += t.quantity
        if self.qprev is not None:
            pb,pa,pbq,paq = self.qprev
            db = bq-pbq if b1==pb else 0
            da = aq-paq if a1==pa else 0
            self.cofi += (bq if b1>pb else (-pbq if b1<pb else db))
            self.cofi -= (aq if a1<pa else (-paq if a1>pa else da))
            self.ccancel += (max(0,-da-bv) if a1==pa else 0) - (max(0,-db-sv) if b1==pb else 0)
            self.cinsert += max(0,db)-max(0,da)
        self.qprev = (b1,a1,bq,aq)
        row = (now,b1,a1,bq,aq,nb,na,qi,ni,self.cofi,self.ccancel,self.cinsert)
        hist = self.qhist
        hist.append(row)
        for k, window in enumerate((50_000,200_000,1_000_000,3_000_000)):
            j = self.qptr[k]
            while j+1 < len(hist) and hist[j+1][0] <= now-window:
                j += 1
            self.qptr[k] = j
            old = hist[j]
            db = (bq-old[3])/(bq+old[3]+1.0) if b1==old[1] else 0.0
            da = (aq-old[4])/(aq+old[4]+1.0) if a1==old[2] else 0.0
            dn = ((nb-old[5])/(nb+old[5]+1.0) if b1==old[1] else 0.0) - ((na-old[6])/(na+old[6]+1.0) if a1==old[2] else 0.0)
            values.extend((db-da,dn,qi-old[7],ni-old[8],
                           tanh((self.cofi-old[9])/1000.0),
                           tanh((self.ccancel-old[10])/500.0),
                           tanh((self.cinsert-old[11])/500.0)))
        if len(hist)>5000 and self.qptr[3]>1000:
            cut=self.qptr[3]
            del hist[:cut]
            for k in range(4):
                self.qptr[k]-=cut
        return tuple(values)

    # ----------------------------------------------------------------- public
    def on_order_book_change(self, snapshot, trades):
        now = snapshot.timestamp_us
        if self.USE_U:
            self.robust_values = self._robust(now, trades)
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

        if self.USE_U:
            self.ext = self._extra(snapshot, trades, b1, a1, bq, aq, nb, na)
        pred, qi = self._features(now, b1, a1, bq, aq, bq2, aq2, nb, na, trades)
        pred *= self.forecast_scale
        cpred = pred
        if self.SLOW_EMA_US:
            dt = now - self.ema_t
            a = dt / (dt + self.SLOW_EMA_US) if self.ema_t else 1.0
            self.ema += a * (cpred - self.ema)
            self.ema_t = now
            slow = self.SLOW_GAIN * self.ema
        else:
            slow = self.SLOW_GAIN * cpred
        self.market_depth = (bq, aq)
        if self.queue_flow:
            dt = max(0, now - self.flow_time) if self.flow_time >= 0 else 0
            decay = exp(-dt / 200000.0)
            consumed = [0, 0]
            for trade in trades:
                if trade.taker_owner == 'market':
                    consumed[0 if trade.book_side == 'bid' else 1] += trade.quantity
            for k in (0, 1):
                depth = bq if k == 0 else aq
                touch = b1 if k == 0 else a1
                canceled = max(0, self.prev_depth[k] - depth - consumed[k]) if self.prev_touch[k] == touch else 0
                self.flow_ema[k] = decay * self.flow_ema[k] + consumed[k]
                self.cancel_ema[k] = decay * self.cancel_ema[k] + canceled
            self.flow_time = now
            self.prev_depth = (bq, aq)
            self.prev_touch = (b1, a1)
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
        active_fk = self.Z_FAIR_K if (self.USE_R or self.USE_U) and self.Z_FAIR_K is not None else self.FAIR_K
        fk = active_fk if (spread == 1 or self.FAIR_K_S2 is None) else self.FAIR_K_S2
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
        if spread > 1 and self.wide_policy != "base":
            if self.wide_policy == "favorable":
                # Improve exactly one tick only with aligned forecast and depth support.
                buy = b1 + 1 if pred >= 0.3 and bq >= 100 else min(buy, b1)
                sell = a1 - 1 if -pred >= 0.3 and aq >= 100 else max(sell, a1)
            elif self.wide_policy == "reduce":
                buy = b1 + 1 if self.inv < 0 else min(buy, b1)
                sell = a1 - 1 if self.inv > 0 else max(sell, a1)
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
        if self.soft_band != 100 or self.aligned_band:
            lb = min(lb, 100 if self.aligned_band and pred > 0 else self.soft_band)
            ls = min(ls, 100 if self.aligned_band and pred < 0 else self.soft_band)
        if self.terminal_end_us and now >= self.terminal_end_us - 60000000:
            band = max(0, min(100, int(100 * (self.terminal_end_us - now) / 60000000)))
            lb, ls = min(lb, band), min(ls, band)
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
        active_th = self.Z_TAKE_TH if (self.USE_R or self.USE_U) and self.Z_TAKE_TH is not None else self.TAKE_TH
        cooldown = self.TAKE_COOLDOWN_US
        freshness = self.TSL_MIN_US
        if self.conditional_timing:
            strong = abs(pred) >= 1.5 and self.expert_weight < 0.25
            cooldown = 100000 if strong else 400000
            freshness = 100000 if strong else 150000
        if active_th and self.unwind_id is None and now - self.last_take_us >= cooldown \
                and (not self.TAKE_S1 or spread == 1) and now - self.last_chg_us >= freshness \
                and self.cal_r >= self.CAL_RMIN:
            th = active_th / self.cal_r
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
        desired = self.TAKE_MAX
        if self.take_size == "edge":
            strength = sign * self.pred * self.cal_r
            desired = min(desired, 50 if strength < 1.2 else (100 if strength < 1.6 else 200))
        elif self.take_size == "inventory":
            desired = min(desired, 200 if sign * self.inv < -50 else (100 if sign * self.inv < 0 else 50))
        elif self.take_size == "liquidity":
            desired = min(desired, self.market_depth[1 if sign > 0 else 0])
        if self.queue_ahead >= 0 and sign * self.pred * self.cal_r < self.queue_marginal:
            touch = self.b1 if sign > 0 else self.a1
            queue = self.market_depth[0 if sign > 0 else 1]
            front = self._ahead(sign, touch, queue)
            valuable = False
            for oid, order in self.orders.items():
                if order[0] == sign and order[1] == touch and order[3] == 1 and order[4] != _TAKE and order[4] != _UNWIND:
                    if self.ahead.get(oid, queue + 1) <= self.queue_ahead:
                        valuable = True
            if valuable and self.queue_flow:
                k = 0 if sign > 0 else 1
                # 200ms causal depletion, extrapolated to one second; no future data.
                depletion = 5 * (self.flow_ema[k] + self.cancel_ema[k])
                fill_lots = min(desired, max(0.0, depletion - front))
                hold_value = fill_lots * max(0.0, 0.5 + sign * self.pred)
                take_value = desired * max(0.0, sign * self.pred - 0.5)
                valuable = hold_value > take_value
            if valuable:
                self.queue_skips += 1
                return
        if self.safe_reserve:
            expo = 0
            pending_take = False
            for oid, order in self.orders.items():
                if order[0] != sign:
                    continue
                expo += order[2]  # includes sends AND unconfirmed cancels
                if order[4] == _TAKE:
                    pending_take = True
                elif order[4] != _UNWIND and order[3] != 2:
                    self.cancel_order(oid)
                    order[3] = 2
                    self.n_cancel += 1
            if pending_take:
                return
            room = self.MAX_POS - sign * self.inv - expo
            qty = min(desired, room)
            self.reserve_side = sign
            self.reserve_until = now + 5000
            if qty < 1:
                return
            oid = self.send_order(OrderRequest(side=_BUY if sign > 0 else _SELL, price=price,
                                               quantity=qty, order_type=_IOC))
            self.orders[oid] = [sign, price, qty, 0, _TAKE]
            self.last_take_us = now
            self.n_take += 1
            return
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
        qty = min(desired, room)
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
        if self.safe_reserve and self.reserve_side == sign and self.now_us() <= self.reserve_until:
            return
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
                if self.safe_reserve or not self.OVERSUB:
                    expo += o[2]
                continue
            if target and lo <= o[1] <= hi and not over:
                active += 1
                expo += o[2]
                continue
            self.cancel_order(oid)
            o[3] = 2
            self.n_cancel += 1
            if self.safe_reserve or not self.OVERSUB:
                expo += o[2]
        if not target or active >= self.MAX_ORDERS:
            return
        cap = lim + self.CAP_EXTRA - sign * self.inv - expo
        if self.SIZE_K:
            f = self.SIZE0 + self.SIZE_K * sign * self.pred
            f = 1.0 if f > 1.0 else (self.SIZE_MIN if f < self.SIZE_MIN else f)
            cap = int(cap * f)
        if self.replenish != 1.0:
            # Retain the whole reducing portion, scale only exposure beyond flat.
            reducing = max(0, -sign * self.inv - expo)
            cap = min(cap, reducing + int(max(0, cap - reducing) * self.replenish))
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
        return {'expert_weight': self.expert_weight, 'expert_mean_weight': self.expert_weighted_us / max(1, self.expert_elapsed_us), 'expert_active_fraction': self.expert_active_us / max(1, self.expert_elapsed_us), 'skill_gain': self.skill_gain, 'expert_updates': self.transfer_count, 'expert_max_pending': self.expert_max_pending, 'expert_loss0': self.expert_loss0, 'expert_loss1': self.expert_loss1, 'sent': self.n_sent, 'cancels': self.n_cancel, 'unwinds': self.n_unwind,
                'queue_skips': self.queue_skips, 'takes': self.n_take, 'take_vol': self.take_vol,
                'open_orders': len(self.orders), 'inventory': self.inv, 'cal_r': round(self.cal_r, 3)}
