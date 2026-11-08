# Lane 2: Dominik Huml / gpt-6.1-sol / high. R3 prefix-only fit.
# Regime-switch research strategy: r2-pnlmax regular state + flag-controlled volatile state.
# Evidence: experiments/r2-20261107-211600z-regime-switch/README.md (parent r2-20261107-210000z-pnl-max).
# All RS_*/VM_* flags at defaults reproduce hybrid_mm_r2_pnlmax.py exactly.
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
_MOM = 10                 # volatile-state passive momentum order
_MOMI = 11                # volatile-state momentum IOC



class HybridTakeReplace(BaseStrategy):
    FV_MODE = 3  # 0 off, 1 volatile takes, 3 volatile takes plus passive skew/pull
    FV_WEIGHT = 0.5
    FV_FILTER = True
    FV_COEF = (0.4193079484219739, 0.34333490820019996, 0.24374383622663864, 0.36231412149540165)
    CLOSE_ONLY_IMPROVE = False
    MAX_POS = 100
    ORDER_SIZE = 200
    MAX_ORDERS = 5
    EDGE = 0.15
    EDGE2 = 0.75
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
    FAIR_K = 0.5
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
    FAIR_K_S2 = 0.2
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
    VG_WIN_US = 5000000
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
    # ---- regime switch: volatile-state policy and detector (defaults -> pnlmax unchanged) ----
    RS_SPREAD = 0             # extra entry trigger: market spread >= this many ticks (0 = off)
    RS_EXIT_TH = 0.0          # exit hysteresis: once volatile, stay while vol > RS_EXIT_TH (0 = off)
    VM_MODE = 0               # volatile policy: 0 pnlmax (regular takes, frozen inventory); 1 momentum target
    VM_WIN_US = 10_000_000    # momentum lookback for the mid move
    VM_TH = 28.0              # |mid move over lookback| >= this many ticks -> target its sign
    VM_POS = 100              # target |inventory|
    VM_NEUTRAL = 0            # below VM_TH: 0 hold inventory, 1 target flat
    VM_EXEC = 0               # 0 IOC at the touch (+VM_SLIP); 1 passive join at the touch
    VM_SLIP = 0
    VM_MIN = 10               # minimum |target - inventory - pending| to act
    VM_COOL_US = 200_000      # minimum interval between momentum IOCs
    VM_PASSIVE_US = 0         # VM_EXEC 1: escalate to IOC once the target is this old (0 = never)
    VM_TAKES = True           # keep the regular forecast IOC takes in the volatile state
    VT_TH = 0.5
    VT_COOL_US = 50000
    VT_TSL_US = 0
    VT_OPPQ = None            # volatile-state minimum taken-touch market lots (None = OPPQ_LO)
    VT_MAX = None             # volatile-state take size cap (None = TAKE_MAX)
    VT_NOCAL = True
    VT_SLIP = None            # volatile-state take limit this many ticks through the touch (None = TAKE_SLIP)
    VT_PRED2 = False          # volatile state: take on the second forecast (COEF2/INTERCEPT2) instead of pred

    def __init__(self, CLOSE_ONLY_IMPROVE=False, *,
                 RDF_W_TAKE=0.0, RDF_AGE_W=0.25, RDF_W_US=500_000,
                 RDF_SCALE=500.0, RDF_T0_US=20_000, RDF_T1_US=500_000,
                 DEP_MIN_Q=20, RDF_CANCEL_DEP=0, RDF_OWN_FILLS=0,
                 RDF_W_FAIR=0.0, RDF_DELAY_US=0, CRX_MODE=0,
                 CRX_K=3, D_MIN=50, CRX_W_US=300_000,
                 CRX_W_LAF=1.0, CRX_W_RDF=0.5, CRX_W_DM=0.25,
                 CRX_SIGN=1, CRX_SIG=0, S_IN=1.0,
                 S_OUT=0.25, N_CONF=2, T_CONF_US=10_000,
                 T_MAX_US=3_000_000, CRX_RHO=0.8, CRX_EXH_W_US=200_000,
                 CRX_HOLD=0, CRX_COOL_US=50_000, CRX_MIN_Q=10, CRX_ENTRY_FLAT=0):
        super().__init__()
        self.CLOSE_ONLY_IMPROVE = CLOSE_ONLY_IMPROVE
        self.RDF_W_TAKE = RDF_W_TAKE
        self.RDF_AGE_W = RDF_AGE_W
        self.RDF_W_US = RDF_W_US
        self.RDF_SCALE = RDF_SCALE
        self.RDF_T0_US = RDF_T0_US
        self.RDF_T1_US = RDF_T1_US
        self.DEP_MIN_Q = DEP_MIN_Q
        self.RDF_CANCEL_DEP = RDF_CANCEL_DEP
        self.RDF_OWN_FILLS = RDF_OWN_FILLS
        self.RDF_W_FAIR = RDF_W_FAIR
        self.RDF_DELAY_US = RDF_DELAY_US
        self.CRX_MODE = CRX_MODE
        self.CRX_K = CRX_K
        self.D_MIN = D_MIN
        self.CRX_W_US = CRX_W_US
        self.CRX_W_LAF = CRX_W_LAF
        self.CRX_W_RDF = CRX_W_RDF
        self.CRX_W_DM = CRX_W_DM
        self.CRX_SIGN = CRX_SIGN
        self.CRX_SIG = CRX_SIG
        self.S_IN = S_IN
        self.S_OUT = S_OUT
        self.N_CONF = N_CONF
        self.T_CONF_US = T_CONF_US
        self.T_MAX_US = T_MAX_US
        self.CRX_RHO = CRX_RHO
        self.CRX_EXH_W_US = CRX_EXH_W_US
        self.CRX_HOLD = CRX_HOLD
        # 1: FLAT also flattens inventory inherited at gate entry (first measured batch); 0: flatten only after a LONG/SHORT exit
        self.CRX_ENTRY_FLAT = CRX_ENTRY_FLAT
        self.CRX_COOL_US = CRX_COOL_US
        self.CRX_MIN_Q = CRX_MIN_Q
        self.rdf_windows = (self.RDF_W_US, 200_000)
        self._rdf_reset()
        self.rdf_depletions = [0, 0]
        self.rdf_refills = [0, 0]
        self.rdf_acceptances = [0, 0]
        self.rdf_timeouts = [0, 0]
        self.rdf_latency_us = [0, 0]
        self.rdf_added = self.rdf_removed = 0
        self.rdf_samples = self.rdf_nonzero = 0
        self.rdf_min = self.rdf_max = 0.0
        self.rdf_windows = (self.RDF_W_US, self.CRX_EXH_W_US)
        self._crx_reset()
        self.crx_flow = []
        self.crx_fi = 0
        self.crx_sums = [0, 0]
        self.crx_laf = self.crx_signal = self.lag300 = 0.0
        self.crx_entries = self.crx_flips = 0
        self.crx_flat_s_out = self.crx_flat_exhaustion = self.crx_flat_timeout = 0
        self.crx_gated = self.crx_iocs = 0
        self.fv_maxid = -1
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
        self.fv_x = [0.0] * 4
        self.fv_signal = 0.0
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
        self.regime = 0
        self.vm_tq = []
        self.vm_mq = []
        self.vm_i = 0
        self.vm_move = 0.0
        self.vm_tgt = None
        self.vm_tgt_since = 0
        self.vm_last_ioc = -10**18
        self.n_mom = 0
        self.mom_vol = 0
        self.n_regime = 0
        self.t_max = self.TAKE_MAX
        self.t_slip = self.TAKE_SLIP

    def _rdf_reset(self):
        self.rdf = self.rdf_used = 0.0
        self.rdf_now = None
        self.rdf_best = [0, 0]
        self.rdf_qty = [0, 0]
        self.rdf_maxid = -1
        self.rdf_open = [None, None]
        # Columns: eaten bid/ask, refilled bid/ask; rows: RDF/exhaustion windows.
        self.rdf_events = []
        self.rdf_ptr = [0, 0]
        self.rdf_sums = [[0, 0, 0, 0], [0, 0, 0, 0]]
        self.rdf_history = []
        self.rdf_hi = 0

    def _rdf_push(self, now, column, quantity):
        self.rdf_events.append((now, column, quantity))
        for sums in self.rdf_sums:
            sums[column] += quantity

    def _rdf_update(self, snapshot, trades, b1, a1, bq, aq):
        now = snapshot.timestamp_us
        if self.rdf_now is not None and now - self.rdf_now > 1_000_000:
            self._rdf_reset()
        best = (b1, a1)
        eaten = [0, 0]
        for trade in trades:
            j = 1 if trade.book_side == 'ask' else 0
            if trade.price == self.rdf_best[j] and (self.RDF_OWN_FILLS or trade.maker_owner == 'market'):
                eaten[j] += trade.quantity
        mx = self.rdf_maxid
        for j, book in enumerate((snapshot.bids, snapshot.asks)):
            old = self.rdf_best[j]
            depleted = old and (b1 < old if j == 0 else a1 > old)
            if depleted:
                trade_kind = eaten[j] >= max(self.DEP_MIN_Q, 0.5 * self.rdf_qty[j])
                if trade_kind or self.RDF_CANCEL_DEP:
                    self._rdf_push(now, j, eaten[j])
                    self.rdf_open[j] = (now, old)
                    if trade_kind:
                        self.rdf_depletions[j] += 1
            episode = self.rdf_open[j]
            refill = 0
            for order in book:
                if order.owner != 'market':
                    continue
                oid = int(order.order_id)
                mx = max(mx, oid)
                if episode is not None:
                    better = order.price > old if j == 0 else order.price < old
                    at_old = order.price >= episode[1] if j == 0 else order.price <= episode[1]
                    if at_old and (oid > self.rdf_maxid or better):
                        refill += order.quantity
            if episode is not None:
                age = now - episode[0]
                if refill:
                    self._rdf_push(now, j + 2, refill)
                    self.rdf_refills[j] += 1
                    self.rdf_latency_us[j] += age
                    self.rdf_open[j] = None
                elif (a1 <= episode[1] if j == 0 else b1 >= episode[1]):
                    self.rdf_acceptances[j] += 1
                    self.rdf_open[j] = None
                elif age > self.RDF_T1_US:
                    self.rdf_timeouts[j] += 1
                    self.rdf_open[j] = None
        self.rdf_maxid = mx
        self.rdf_best = best
        self.rdf_qty = (bq, aq)
        self.rdf_now = now
        events = self.rdf_events
        for w, window in enumerate(self.rdf_windows):
            i = self.rdf_ptr[w]
            while i < len(events) and events[i][0] <= now - window:
                _, column, quantity = events[i]
                self.rdf_sums[w][column] -= quantity
                i += 1
            self.rdf_ptr[w] = i
        cut = min(self.rdf_ptr)
        if cut > 1024:
            del events[:cut]
            self.rdf_ptr[0] -= cut
            self.rdf_ptr[1] -= cut
        eb, ea, rb, ra = self.rdf_sums[0]
        age_term = 0
        for j in (0, 1):
            episode = self.rdf_open[j]
            if episode is not None and self.RDF_T0_US <= now - episode[0] <= self.RDF_T1_US:
                age_term += 1 if j == 1 else -1
        self.rdf = max(-1.5, min(1.5, tanh(((ea - ra) - (eb - rb)) / self.RDF_SCALE)
                                + self.RDF_AGE_W * age_term))
        self.rdf_used = self.rdf
        if self.RDF_DELAY_US > 0:
            history = self.rdf_history
            history.append((now, self.rdf))
            i = self.rdf_hi
            while i + 1 < len(history) and history[i + 1][0] <= now - self.RDF_DELAY_US:
                i += 1
            self.rdf_used = history[i][1] if history[i][0] <= now - self.RDF_DELAY_US else 0.0
            if i > 1024:
                del history[:i]
                i = 0
            self.rdf_hi = i
        self.rdf_samples += 1
        self.rdf_nonzero += self.rdf != 0.0
        self.rdf_min = min(self.rdf_min, self.rdf)
        self.rdf_max = max(self.rdf_max, self.rdf)

    def _rdf_take_side(self, forecast, th, bq, aq, oppq):
        if forecast > th + (self.TAKE_TH_INC if self.inv >= 0 else 0.0) and aq >= oppq \
                and (not self.TAKE_REDUCE_ONLY or -self.inv >= self.TAKE_MIN_INV > 0
                     or (self.TAKE_MIN_INV == 0 and self.inv < 0)):
            return 1
        if forecast < -th - (self.TAKE_TH_INC if self.inv <= 0 else 0.0) and bq >= oppq \
                and (not self.TAKE_REDUCE_ONLY or self.inv >= self.TAKE_MIN_INV > 0
                     or (self.TAKE_MIN_INV == 0 and self.inv > 0)):
            return -1
        return 0

    def _crx_reset(self):
        self.pos_tgt = 0
        self.crx_conf_sign = self.crx_n_conf = 0
        self.crx_first_conf = self.t_last_conf = 0
        self.crx_blocked = [False, False]
        self.crx_exited = False

    def _crx_inputs(self, snapshot, trades, b1, a1):
        now = snapshot.timestamp_us
        buys = sells = 0
        for trade in trades:
            if trade.taker_owner == 'market':
                if trade.book_side == 'ask':
                    buys += trade.quantity
                else:
                    sells += trade.quantity
        if buys or sells:
            self.crx_flow.append((now, buys, sells))
            self.crx_sums[0] += buys
            self.crx_sums[1] += sells
        i = self.crx_fi
        while i < len(self.crx_flow) and self.crx_flow[i][0] <= now - self.CRX_W_US:
            self.crx_sums[0] -= self.crx_flow[i][1]
            self.crx_sums[1] -= self.crx_flow[i][2]
            i += 1
        if i > 1024:
            del self.crx_flow[:i]
            i = 0
        self.crx_fi = i
        db = sum(o.quantity for o in snapshot.bids if o.owner == 'market' and o.price >= b1 - self.CRX_K + 1)
        da = sum(o.quantity for o in snapshot.asks if o.owner == 'market' and o.price <= a1 + self.CRX_K - 1)
        self.crx_laf = max(-2 * self.CRX_K, min(2 * self.CRX_K,
            self.CRX_K * (self.crx_sums[0] / max(da, self.D_MIN) - self.crx_sums[1] / max(db, self.D_MIN))))

    def _crx_control(self, now, signal):
        self.crx_gated += 1
        self.crx_signal = signal
        eb, ea, rb, ra = self.rdf_sums[1]
        exhausted = (eb >= self.DEP_MIN_Q and rb >= self.CRX_RHO * eb,
                     ea >= self.DEP_MIN_Q and ra >= self.CRX_RHO * ea)
        for j in (0, 1):
            if not exhausted[j]:
                self.crx_blocked[j] = False
        direction = 1 if signal >= self.S_IN else (-1 if signal <= -self.S_IN else 0)
        if direction and self.crx_blocked[1 if direction > 0 else 0]:
            direction = 0
        if direction != self.crx_conf_sign:
            self.crx_conf_sign = direction
            self.crx_n_conf = 0
            self.crx_first_conf = now
        if direction:
            self.crx_n_conf += 1
        else:
            self.crx_n_conf = 0
        confirmed = direction and self.crx_n_conf >= self.N_CONF and now - self.crx_first_conf >= self.T_CONF_US
        old = self.pos_tgt
        if old:
            if old * signal >= self.S_IN:
                self.t_last_conf = now
            j = 1 if old > 0 else 0
            if exhausted[j]:
                self.pos_tgt = 0
                self.crx_blocked[j] = True
                self.crx_flat_exhaustion += 1
            elif now - self.t_last_conf > self.T_MAX_US:
                self.pos_tgt = 0
                self.crx_flat_timeout += 1
            elif direction == -old:
                # Keep the target while a strong opposite signal confirms a direct flip.
                if confirmed:
                    self.pos_tgt = direction
                    self.t_last_conf = now
                    self.crx_flips += 1
            elif old * signal <= self.S_OUT:
                self.pos_tgt = 0
                self.crx_flat_s_out += 1
        elif confirmed:
            self.pos_tgt = direction
            self.t_last_conf = now
            self.crx_entries += 1
        if old and not self.pos_tgt:
            self.crx_exited = True
            self.crx_conf_sign = self.crx_n_conf = 0
            self.crx_first_conf = now

    def _crx_take(self, now, b1, a1, bq, aq):
        if (not self.pos_tgt and (self.CRX_HOLD or not (self.crx_exited or self.CRX_ENTRY_FLAT))) \
                or self.unwind_id is not None:
            return
        if now - self.last_take_us < self.CRX_COOL_US or (self.TAKE_S1 and a1 - b1 != 1):
            return
        gap = self.pos_tgt * self.MAX_POS - self.inv
        if not gap:
            return
        sign = 1 if gap > 0 else -1
        oppq = self.OPPQ_LO if self.VT_OPPQ is None else self.VT_OPPQ
        if (aq if sign > 0 else bq) < oppq:
            return
        pending = 0
        pending_take = False
        expo = 0
        for o in self.orders.values():
            if o[0] == sign:
                expo += o[2]
                if o[4] == _TAKE:
                    pending += o[2]
                    pending_take = True
        need = sign * gap - pending
        if pending_take or need < self.CRX_MIN_Q:
            return
        if self.TAKE_OVERSUB:
            expo = 0
            for oid, o in self.orders.items():
                if o[0] != sign:
                    continue
                if o[4] >= 8:
                    expo += o[2]
                elif o[3] != 2:
                    self.cancel_order(oid)
                    o[3] = 2
                    self.n_cancel += 1
        room = self.MAX_POS - sign * self.inv - expo
        qty = min(self.t_max, need, room)
        if not self.pos_tgt:
            qty = min(qty, abs(self.inv))
        if qty < self.CRX_MIN_Q:
            return
        price = (a1 if sign > 0 else b1) + sign * self.t_slip
        oid = self.send_order(OrderRequest(side=_BUY if sign > 0 else _SELL, price=price,
                                           quantity=qty, order_type=_IOC))
        self.orders[oid] = [sign, price, qty, 0, _TAKE]
        self.last_take_us = now
        self.n_take += 1
        self.crx_iocs += 1

    def _fv_insert(self, now, sign, offset):
        self.fv_t.append(now)
        self.fv_s.append(sign)
        self.fv_r.append(offset)
        j = 0 if sign > 0 else 1
        for sums, counts in zip(self.fv_sums, self.fv_counts):
            sums[j] += offset
            counts[j] += 1
        self.fv_typ[j] += 0.0002 * (offset - self.fv_typ[j])

    def _fv_update(self, snapshot):
        now = snapshot.timestamp_us
        new = []
        mx = self.fv_maxid
        top_b = top_a = 0
        for sign, book in ((1, snapshot.bids), (-1, snapshot.asks)):
            for o in book:
                if o.owner != 'market':
                    continue
                if sign > 0 and not top_b:
                    top_b = o.price
                if sign < 0 and not top_a:
                    top_a = o.price
                k = int(o.order_id)
                if k > mx:
                    new.append((k, sign, o.price, o.quantity))
        new.sort()
        for k, sign, price, quantity in new:
            self.fv_maxid = k
            if not self.fv_mid:
                continue
            r = max(-10.0, min(10.0, price - self.fv_mid))
            if not self.FV_FILTER:
                self._fv_insert(now, sign, r)
                continue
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
        self.fv_x = x
        value = sum(c * v for c, v in zip(self.FV_COEF, x))
        self.fv_signal = max(-6.0, min(6.0, value)) * self.FV_WEIGHT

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
        if self.CRX_MODE:
            self.lag300 = lags[1]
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
        if self.FV_MODE:
            self._fv_update(snapshot)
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
            if self.RDF_W_TAKE or self.RDF_W_FAIR or self.CRX_MODE:
                self._rdf_reset()
            if self.CRX_MODE:
                self._crx_reset()
                self.crx_flow = []
                self.crx_fi = 0
                self.crx_sums = [0, 0]
                self.crx_laf = self.crx_signal = self.lag300 = 0.0
            self._cancel_all()
            return

        if self.CRX_MODE:
            if self.rdf_now is not None and now - self.rdf_now > 1_000_000:
                self._crx_reset()
                self.crx_flow = []
                self.crx_fi = 0
                self.crx_sums = [0, 0]
            self._crx_inputs(snapshot, trades, b1, a1)
        if self.RDF_W_TAKE or self.RDF_W_FAIR or self.CRX_MODE:
            self._rdf_update(snapshot, trades, b1, a1, bq, aq)

        pred, qi = self._features(now, b1, a1, bq, aq, bq2, aq2, nb, na, trades)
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
        if self.VM_MODE:
            self._mom_hist(now, mid)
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
        if self.FV_MODE & 2:
            pred += self.fv_signal
        if self.RDF_W_FAIR:
            pred += self.RDF_W_FAIR * self.rdf_used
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
        if self.CLOSE_ONLY_IMPROVE and spread > 1:
            if buy > b1 and self.inv >= 0 and pred < self.PULL_TH:
                buy = b1
            if sell and sell < a1 and self.inv <= 0 and -pred < self.PULL_TH:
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
            if self.RS_SPREAD and spread >= self.RS_SPREAD:
                gated = True
                if now + self.VG_HOLD_US > self.vg_until:
                    self.vg_until = now + self.VG_HOLD_US
            if not gated and self.vg_on and self.RS_EXIT_TH and self.vol > self.RS_EXIT_TH:
                gated = True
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
                if self.vg_on and self.VM_MODE:
                    self._mom_cancel(0)
                self.vg_on = False
        if gated != (self.regime == 1):
            self.regime = 1 if gated else 0
            if gated:
                self.n_regime += 1
                self.vm_tgt = None
        self.lim = (lb, ls)
        self.b1 = b1
        self.a1 = a1
        if self.inv > self.MAX_POS or -self.inv > self.MAX_POS:
            self._unwind()
        if gated and self.VG_FLAT:
            self._flat(now)
        if gated and self.VM_MODE == 1 and self.unwind_id is None:
            self._mom(now, b1, a1)
        if self.TAKE_SLOW_TH and self.unwind_id is None:
            if slow > self.TAKE_SLOW_TH and lb - self.inv >= self.TAKE_SLOW_GAP:
                self._take(1, a1, now)
            elif slow < -self.TAKE_SLOW_TH and ls + self.inv >= self.TAKE_SLOW_GAP:
                self._take(-1, b1, now)
        t_th = self.TAKE_TH
        t_cool = self.TAKE_COOLDOWN_US
        t_tsl = self.TSL_MIN_US
        t_oppq = self.OPPQ_LO
        t_cal = self.cal_r
        self.t_max = self.TAKE_MAX
        self.t_slip = self.TAKE_SLIP
        t_pred = pred - self.fv_signal if self.FV_MODE & 2 else pred
        if gated:
            if self.VT_SLIP is not None:
                self.t_slip = self.VT_SLIP
            if self.VT_PRED2 and self.COEF2 is not None:
                t_pred = self.pred2
            if self.VT_TH is not None:
                t_th = self.VT_TH
            if self.VT_COOL_US is not None:
                t_cool = self.VT_COOL_US
            if self.VT_TSL_US is not None:
                t_tsl = self.VT_TSL_US
            if self.VT_OPPQ is not None:
                t_oppq = self.VT_OPPQ
            if self.VT_MAX is not None:
                self.t_max = self.VT_MAX
            if self.VT_NOCAL:
                t_cal = 1.0
        if gated and self.FV_MODE & 1:
            t_pred += self.fv_signal
        if gated and self.RDF_W_TAKE and self.CRX_MODE != 1:
            rdf_parent_pred = t_pred
            t_pred += self.RDF_W_TAKE * self.rdf_used
        if self.CRX_MODE == 1:
            if gated:
                signal = t_pred if self.CRX_SIG == 1 else (
                    self.CRX_SIGN * (self.CRX_W_LAF * self.crx_laf + self.CRX_W_RDF * self.rdf_used)
                    + self.CRX_W_DM * max(-4.0, min(4.0, self.lag300)))
                self._crx_control(now, signal)
                self._crx_take(now, b1, a1, bq, aq)
            else:
                self._crx_reset()
        if not (gated and self.CRX_MODE == 1) and t_th and not (gated and (self.VG_NOTAKE or not self.VM_TAKES)) and self.unwind_id is None \
                and now - self.last_take_us >= t_cool \
                and (not self.TAKE_S1 or spread == 1) and now - self.last_chg_us >= t_tsl \
                and t_cal >= self.CAL_RMIN:
            th = t_th / t_cal
            if gated and self.RDF_W_TAKE and self.CRX_MODE != 1:
                before = self._rdf_take_side(rdf_parent_pred, th, bq, aq, t_oppq)
                after = self._rdf_take_side(t_pred, th, bq, aq, t_oppq)
                if before != after:
                    self.rdf_added += after != 0
                    self.rdf_removed += before != 0
            if t_pred > th + (self.TAKE_TH_INC if self.inv >= 0 else 0.0) and aq >= t_oppq \
                    and (not self.TAKE_REDUCE_ONLY or -self.inv >= self.TAKE_MIN_INV > 0
                         or (self.TAKE_MIN_INV == 0 and self.inv < 0)):
                self._take(1, a1, now)
            elif t_pred < -th - (self.TAKE_TH_INC if self.inv <= 0 else 0.0) and bq >= t_oppq \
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

    def _mom_hist(self, now, mid):
        """Market-mid history at changes; vm_move = mid - mid(now - VM_WIN_US)."""
        tq = self.vm_tq
        mq = self.vm_mq
        if not mq or mid != mq[-1]:
            tq.append(now)
            mq.append(mid)
        cut = now - self.VM_WIN_US
        i = self.vm_i
        n = len(tq)
        while i + 1 < n and tq[i + 1] <= cut:
            i += 1
        if i > 5000:
            del tq[:i]
            del mq[:i]
            i = 0
        self.vm_i = i
        self.vm_move = mid - mq[i]

    def _mom_cancel(self, keep_sign):
        """Cancel resting momentum orders except those on keep_sign (0 = cancel all)."""
        for oid, o in self.orders.items():
            if o[4] == _MOM and o[3] != 2 and o[0] != keep_sign:
                self.cancel_order(oid)
                o[3] = 2
                self.n_cancel += 1

    def _mom(self, now, b1, a1):
        """Volatile state: move inventory toward +-VM_POS in the direction of the trailing mid move."""
        m = self.vm_move
        if m >= self.VM_TH:
            tgt = self.VM_POS
        elif m <= -self.VM_TH:
            tgt = -self.VM_POS
        elif self.VM_NEUTRAL:
            tgt = 0
        else:
            tgt = None
        if tgt != self.vm_tgt:
            self.vm_tgt = tgt
            self.vm_tgt_since = now
        if tgt is None:
            self._mom_cancel(0)
            return
        gap = tgt - self.inv
        if gap == 0:
            self._mom_cancel(0)
            return
        sign = 1 if gap > 0 else -1
        self._mom_cancel(sign)
        # worst case: every same-side non-quote order fills (cancel-sent ones may still fill)
        pend = 0
        ioc_pending = False
        for o in self.orders.values():
            if o[4] >= 8 and o[0] == sign:
                pend += o[2]
                if o[4] == _MOMI:
                    ioc_pending = True
        need = sign * gap - pend
        if need < self.VM_MIN:
            return
        need *= sign
        use_ioc = self.VM_EXEC == 0 or (self.VM_PASSIVE_US and now - self.vm_tgt_since >= self.VM_PASSIVE_US)
        if use_ioc:
            if ioc_pending or now - self.vm_last_ioc < self.VM_COOL_US:
                return
            # resting same-side momentum quotes stay; they are already counted in pend
            price = (a1 if sign > 0 else b1) + sign * self.VM_SLIP
            qty = need if need > 0 else -need
            if qty > 200:
                qty = 200
            oid = self.send_order(OrderRequest(side=_BUY if sign > 0 else _SELL, price=price,
                                               quantity=qty, order_type=_IOC))
            self.orders[oid] = [sign, price, qty, 0, _MOMI]
            self.vm_last_ioc = now
            self.n_mom += 1
            return
        price = b1 if sign > 0 else a1
        reprice = False
        for oid, o in self.orders.items():
            if o[4] == _MOM and o[3] != 2 and o[0] == sign and o[1] != price:
                self.cancel_order(oid)  # reprice to the current touch once the cancel is confirmed
                o[3] = 2
                self.n_cancel += 1
                reprice = True
        if reprice:
            return
        qty = need if need > 0 else -need
        if qty > 200:
            qty = 200
        if qty < 1:
            return
        oid = self.send_order(OrderRequest(side=_BUY if sign > 0 else _SELL, price=price,
                                           quantity=qty, order_type=_LIMIT))
        self.orders[oid] = [sign, price, qty, 0, _MOM]
        self.n_mom += 1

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
            if o[0] != sign or o[3] == 2 or o[4] >= 8:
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
                if o[4] >= 8:
                    expo += o[2]
                elif o[3] != 2:
                    self.cancel_order(oid)
                    o[3] = 2
                    self.n_cancel += 1
            room = self.MAX_POS - sign * self.inv - expo
            price = price + sign * self.t_slip
        if self.TAKE_CANCEL and room < self.t_max:
            # Free the band held by passive quotes on this side; take next time.
            for oid, o in self.orders.items():
                if o[0] == sign and o[3] != 2 and o[4] != _UNWIND and o[4] != _TAKE:
                    self.cancel_order(oid)
                    o[3] = 2
                    self.n_cancel += 1
        qty = min(self.t_max, room)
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
        forecast = self.pred + (self.fv_signal if self.FV_MODE & 2 else 0.0)
        closing = self.CLOSE_ONLY_IMPROVE and sign * (target - touch) > 0 and sign * forecast < self.PULL_TH
        if closing:
            lim = min(lim, 0)
        over = sign * self.inv >= lim
        for oid, o in self.orders.items():
            if o[0] != sign:
                continue
            if o[4] >= 8:
                expo += o[2]
                continue
            if o[3] == 2:
                if not self.OVERSUB or closing:
                    expo += o[2]
                continue
            if target and lo <= o[1] <= hi and not over and (not closing or expo + o[2] <= lim - sign * self.inv):
                active += 1
                expo += o[2]
                continue
            self.cancel_order(oid)
            o[3] = 2
            self.n_cancel += 1
            if not self.OVERSUB or closing:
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
            if o[4] < 8:
                live.append((oid, o))
        while expo > room and live:
            oid, o = live.pop()
            self.cancel_order(oid)
            o[3] = 2
            self.n_cancel += 1
            expo -= o[2]

    def _cancel_all(self):
        for oid, o in self.orders.items():
            if o[3] != 2 and o[4] < 8:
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
            elif o[4] >= _MOM:
                self.mom_vol += event.filled_quantity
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
                'gate_activations': self.n_vg, 'flattens': self.n_flat, 'regimes': self.n_regime,
                'rdf_dep_bid': self.rdf_depletions[0], 'rdf_dep_ask': self.rdf_depletions[1],
                'rdf_refill_bid': self.rdf_refills[0], 'rdf_refill_ask': self.rdf_refills[1],
                'rdf_accept_bid': self.rdf_acceptances[0], 'rdf_accept_ask': self.rdf_acceptances[1],
                'rdf_timeout_bid': self.rdf_timeouts[0], 'rdf_timeout_ask': self.rdf_timeouts[1],
                'rdf_latency_bid_us': self.rdf_latency_us[0], 'rdf_latency_ask_us': self.rdf_latency_us[1],
                'rdf_added': self.rdf_added, 'rdf_removed': self.rdf_removed,
                'rdf_samples': self.rdf_samples, 'rdf_nonzero': self.rdf_nonzero,
                'rdf_min': self.rdf_min, 'rdf_max': self.rdf_max,
                'crx_entries': self.crx_entries, 'crx_flips': self.crx_flips,
                'crx_flat_s_out': self.crx_flat_s_out, 'crx_flat_exhaustion': self.crx_flat_exhaustion,
                'crx_flat_timeout': self.crx_flat_timeout, 'crx_gated': self.crx_gated,
                'crx_iocs': self.crx_iocs,
                'mom_orders': self.n_mom, 'mom_vol': self.mom_vol}
