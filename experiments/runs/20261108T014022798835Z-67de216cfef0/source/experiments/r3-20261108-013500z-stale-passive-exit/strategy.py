"""Regime-switch IFJ: IFJ jumpk2 regular state + a separately parameterised volatile state.

Research file of experiment r2-20261107-211600z-regime-switch (parent: r2-20261107-205200z-insert-fair-jump-mm
final/ifj_jumpk2.py, SHA-256 d38d11fc...df8d). All RS_*/VT_*/VX_*/COEF_V defaults reproduce the parent exactly.

IFJ: insert-price fair-value maker-taker with volatility / jump protection.

Experiment r2-20261107-205200z-insert-fair-jump-mm (LufyCZ / claude-opus-5-5 / xhigh).

Signal: the other agents re-quote around their own value estimate. Fresh visible limit-order inserts (order ids
not seen before, newer than every id seen so far) are measured as price minus the mid before the insert, clipped,
and averaged per side over short windows. The bid mean plus the ask mean leads the mid by 0.1-1 s. A linear
forecast of the mid change over a short horizon combines it with queue imbalance, signed market flow and recent
mid changes; the coefficients are literals fitted offline on Round 2 [0, 1350) s with this file's own features.

Policy:
  fair = mid + FAIR_K * pred. Passive quotes at/near the touch (improve inside a wide spread), pulled on the side
  the forecast opposes; IOC takes when pred clears the half-spread by TAKE_TH; pull all passive quotes while the
  trailing realized volatility exceeds VG_TH; unwind IOC for inventory beyond MAX_POS; fill guard.
Optional jump sniper (SNIPE=1): IOC into stale liquidity on a stale-side cancel cascade.

Engine facts relied on: penalty only while |inventory| > 100 (10000/s), resting orders do not count; reject only if
|inv + same-side resting + new| > 1000; 5 ms for send/cancel/modify; snapshots list individual orders within 20
ticks of each side's best, best first, including ours (owner 'user').
"""

from collections import deque
from statistics import median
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

_QUOTE = 0
_TAKE = 1
_UNWIND = 2
_SNIPE = 3
_STALE = 4
_PACKET_EXIT = 5
_PROFIT_EXIT = 6


class InsertFairMM(BaseStrategy):
    EXECUTION_SLEEVES = {0: 'quote', 1: 'take', 2: 'unwind', 3: 'jump', 4: 'stale', 5: 'packet_exit', 6: 'profit_exit'}
    SP_WINDOW_US = 100000
    SP_WARM_US = 200000
    SP_MIN_FRESH = 2
    SP_EDGE = 1.0
    SP_OLD_SHARE = .5
    SP_QUANTITY = 25
    SP_COOL_US = 50000
    SP_MAX_SPREAD = 4

    # ---- risk / sizing
    MAX_POS = 100
    ORDER_SIZE = 200
    UNWIND_SLIP = 1
    FILL_GUARD = 1
    CAP_EXTRA = 0
    MIN_ADD = 1
    MIN_TOPUP = 20
    # ---- forecast (order of FEATURE_NAMES); literals fitted on R2 [0, 1350) s
    FEATURE_NAMES = ('ib1', 'ia1', 'ib2', 'ia2', 'icnt', 'qi', 'qi2', 'qis', 'f100', 'f1s',
                     'dm100', 'dm1s', 'dm10s', 'half', 'sp2')
    COEF = (0.435258, 0.501816, 0.131635, -0.20362, -0.013393, 0.163929, -0.05156, -0.11485, 0.400293, 0.019527, -0.142691, 0.019071, 0.002751, -0.053276, -0.009895)
    INTERCEPT = -0.047524
    INS_CLIP = 10.0
    INS_W1 = 100_000
    INS_W2 = 500_000
    TYP_B0 = -1.07
    TYP_A0 = 1.04
    TYP_ALPHA = 0.0002
    PRED_CLIP = 6.0
    FSET = 1                  # 1: 15-feature set (FEATURE_NAMES); 2: extended set (FEATURE_NAMES2, uses COEF/INTERCEPT)
    FEATURE_NAMES2 = ('ib25', 'ia25', 'ib50', 'ia50', 'ib100', 'ia100', 'ib250', 'ia250', 'ib500', 'ia500',
                      'ib1000', 'ia1000', 'icnt', 'imp100', 'imp500', 'join100', 'join500', 'qi', 'qi2', 'qis',
                      'f50', 'f100', 'f250', 'f1s', 'f5s', 'dm100', 'dm1s', 'dm10s', 'half', 'sp2', 'dimb',
                      'lbq', 'laq')
    INS_WINS = (25_000, 50_000, 100_000, 250_000, 500_000, 1_000_000)
    # ---- quoting
    FAIR_K = 0.6
    EDGE1 = 0.15
    EDGE2 = 0.5
    MAX_IMPROVE = 0
    MAX_DEPTH = 2
    KEEP_DEEP = 0
    PULL_TH = 0.5
    QUOTE = 1
    INV_SKEW = 0.0            # fair -= INV_SKEW * inventory (ticks per lot)
    EDGE_RED = None           # edge for the side that reduces |inventory| (None = same as EDGE1/EDGE2)
    VG_RED = 0                # while gated: keep reduce-only passive quotes instead of pulling all
    VG_WIDE = 0               # while gated: quote VG_WIDE ticks outside the touch instead of pulling (0 = off)
    THIN_D = 0                # pull passive quotes when visible market depth on a side < THIN_D (0 = off)
    THIN_MODE = 2             # 1: pull the thin side only, 2: pull both sides
    # ---- takes
    TAKE_TH = 0.5
    TAKE_MAX = 200
    TAKE_TH_G = 0.2
    TAKE_TH_RED = None        # take margin when the take reduces |inventory| (None = no special case)
    TAKE_SLIP_TH = 1.5
    TAKE_COOL_US = 50_000
    TAKE_MAX_SPREAD = 2
    OPPQ_LO = 1
    COEF_T = None             # optional separate take forecast (same features)
    INTERCEPT_T = 0.0
    # ---- volatility gate (passive quotes only)
    VG_WIN_US = 2_000_000
    VG_TH = 1.5
    VG_HOLD_US = 0
    # ---- jump sniper / guard
    SNIPE = 0
    SN_DROP = 0.3
    SN_MINQ = 50
    SN_QTY = 500
    SN_PRED = 1.0
    SN_HOLD_US = 300_000
    # ---- jump-onset take: a fresh insert improves its own touch by >= IMPJ_K ticks and lands within IMPJ_GAP of the
    # opposite (stale) touch -> IOC into the stale touch in the improver's direction
    IMPJ_K = 2
    IMPJ_GAP = 1
    IMPJ_MAXD = 1000
    IMPJ_QTY = 0              # extra lots beyond the +-MAX_POS band (pays the breach penalty while held)
    IMPJ_HOLD_US = 300_000    # keep an over-band position this long before the unwind may fire
    IMPJ_SLIP = 0             # IOC limit this many ticks through the stale touch
    IMPJ_COOL_US = 100_000
    # ---- research only
    REC_GAP_US = 50_000
    # ---- regime switch: volatile-state parameters (None/0 -> parent behaviour) ----
    RS_EXIT_TH = 0.0          # once gated, stay gated while vol > RS_EXIT_TH (exit hysteresis; 0 = off)
    VT_COOL_US = 0
    VT_MAX_SPREAD = None      # maximum spread for takes while gated
    VT_SLIP_TH = None         # slip threshold while gated (0 = never slip)
    VT_MAX = None             # take size cap while gated
    COEF_V = None             # separate volatile-state take forecast on the same features
    INTERCEPT_V = 0.0
    VX_TH = 3.0
    VX_TH_G = 0.1
    VX_COOL_US = None         # ... and this cooldown
    # ---- volatile-state second model: HB25 forecast (r2-pnlmax literals) as an extra take trigger while gated
    HB_ON = 1
    HB_TH = 0.9
    HB_TSL_US = 50000
    HB_AGREE = 0              # 1: also require the IFJ take forecast to have the same sign
    COEF_HB = (-0.4969608196657444, -0.027917168554150287, -0.09084097578997984, -0.11517430299487381,
               0.43562153012697463, 0.027968895359879217, -0.03477709884534332, -0.026156633141905822,
               0.013292012059221764, -0.004085914299221711, 0.023077924356528747, 0.010240556737941466,
               0.626835054663015, 0.41328340384310325, -0.04115717650323185, 0.006036818504825168,
               -0.009208442191697553, 0.02886173131199633, 0.5136937536321259, 0.03605437259061423,
               0.014984617138151858, 0.07217377186639358, -0.07558992574138662, 0.01439093740018231,
               0.006655522161163602)
    INTERCEPT_HB = 0.03422616134086689

    def __init__(self, SP_ENABLED=1, SP_AGE_US=100000, SP_REVERSE=0, CB_RESERVE=0, CB_ISOLATED=0, CB_TP=0):
        super().__init__()
        if SP_ENABLED not in (0, 1) or SP_AGE_US not in (0, 100000) or SP_REVERSE not in (0, 1):
            raise ValueError('Unregistered stale-liquidity setting')
        if CB_RESERVE not in (0, 25) or CB_ISOLATED not in (0, 1) or (CB_RESERVE and CB_ISOLATED):
            raise ValueError('Unregistered capacity mode')
        if CB_TP not in (0, 1) or (CB_TP and not CB_ISOLATED):
            raise ValueError('Profit targets require the registered isolated mode')
        self.CB_TP = CB_TP
        self.cb_tp_id = None
        self.cb_entry_value = 0.
        self.cb_entry_quantity = self.cb_profit_limits = self.cb_profit_cancels = 0
        self.CB_RESERVE, self.CB_ISOLATED = CB_RESERVE, CB_ISOLATED
        self.cb_entered_us = None
        self.cb_packet_cash = self.cb_closed_cash = 0.
        self.cb_completed = self.cb_exits = 0
        if CB_ISOLATED:
            self.QUOTE = self.TAKE_TH = self.SNIPE = self.IMPJ_K = self.HB_ON = 0
        self.SP_ENABLED, self.SP_AGE_US, self.SP_REVERSE = SP_ENABLED, SP_AGE_US, SP_REVERSE
        self.sp_seen = {}
        self.sp_fresh = deque()
        self.sp_start_us = 0
        self.sp_last_us = None
        self.sp_max_id = 0
        self.sp_side = self.sp_price = self.sp_old_lots = 0
        self.sp_candidates = self.sp_wait_capacity = self.sp_submits = self.sp_requested = 0
        self.inv = 0
        self.orders = {}          # id -> [sign, price, remaining, state(0 sent,1 live,2 cancel sent), kind]
        self.unwind_id = None
        self.prev_ids = set()
        self.max_id = -1
        self.last_mid = 0.0
        self.pred = 0.0
        self.b1 = 0
        self.a1 = 0
        # inserts: parallel lists with two window pointers
        self.in_t = []
        self.in_s = []
        self.in_r = []
        self.p1 = 0
        self.p2 = 0
        self.sb1 = self.sa1 = self.sb2 = self.sa2 = 0.0
        self.nb1 = self.na1 = self.nb2 = self.na2 = 0
        self.typ_b = self.TYP_B0
        self.typ_a = self.TYP_A0
        # flow
        self.fl_t = [-1]
        self.fl_c = [0]
        self.cf = 0
        self.fp = [1, 1]
        # mid history
        self.m_t = []
        self.m_v = []
        self.mp = [0, 0, 0]
        # vol
        self.vq_t = []
        self.vq_v = []
        self.vi = 0
        self.vsum = 0.0
        self.vmid = 0.0
        self.vol = 0.0
        self.vg_until = -1
        self.gated = False
        self.ro = False
        self.last_take = -10**18
        self.last_sn = -10**18
        self.prev_bq = 0
        self.prev_aq = 0
        self.n_take = 0
        self.n_unwind = 0
        self.n_snipe = 0
        self.rec = None           # research: list of feature rows when not None
        self.hold_until = -1
        self.now_cb = 0
        self.last_impj = -10**18
        self.n_impj = 0
        self.t_max = self.TAKE_MAX
        # HB25 state (separate names from the IFJ feature state)
        self.hb_ev_t = [-1]
        self.hb_ev_f = [0]
        self.hb_ev_v = [0]
        self.hb_cf = 0
        self.hb_cv = 0
        self.hb_fp = [1, 1, 1, 1, 1]
        self.hb_m_t = []
        self.hb_m_v = []
        self.hb_mp = [0, 0, 0, 0, 0]
        self.hb_last_mid = 0.0
        self.hb_last_chg = 0
        self.hb_last_dir = 0.0
        self.p_hb = 0.0
        self.n_hb = 0
        nw = len(self.INS_WINS)
        self.wp = [0] * nw
        self.ws = [[0.0, 0.0] for _ in range(nw)]   # per window: [sum bid rel, sum ask rel]
        self.wn = [[0, 0] for _ in range(nw)]
        self.in_k = []                                # insert kind: 1 improving, 0 joining, -1 deeper
        self.kp = [0, 0]
        self.kc = [[0, 0], [0, 0]]                    # per window(100ms, 500ms): [net improving, net joining]
        self.fp2 = [1, 1, 1, 1, 1]
        self.dbv = 0
        self.dav = 0
        self.rec_mid = None
        self.rec_last = -10**18

    # ------------------------------------------------------------------ public feed
    def on_order_book_change(self, snapshot, trades):
        self._sp_observe(snapshot, trades)
        now = snapshot.timestamp_us
        prev = self.prev_ids
        ids = set()
        new = None
        b1 = a1 = 0
        bq = aq = bq2 = aq2 = 0
        dbv = dav = 0
        nb = na = 0
        for o in snapshot.bids:
            if o.owner != 'market':
                continue
            oid = o.order_id
            ids.add(oid)
            p = o.price
            dbv += o.quantity
            if b1 == 0:
                b1 = p
            if p == b1:
                bq += o.quantity
                nb += 1
            elif p == b1 - 1:
                bq2 += o.quantity
            if oid not in prev:
                if new is None:
                    new = []
                new.append((1, p, oid))
        for o in snapshot.asks:
            if o.owner != 'market':
                continue
            oid = o.order_id
            ids.add(oid)
            p = o.price
            dav += o.quantity
            if a1 == 0:
                a1 = p
            if p == a1:
                aq += o.quantity
                na += 1
            elif p == a1 + 1:
                aq2 += o.quantity
            if oid not in prev:
                if new is None:
                    new = []
                new.append((-1, p, oid))
        self.prev_ids = ids
        self.dbv = dbv
        self.dav = dav
        pm = self.last_mid
        jcand = None
        if new is not None and pm:
            mx = self.max_id
            clip = self.INS_CLIP
            for s, p, oid in new:
                try:
                    k = int(oid)
                except ValueError:
                    k = mx + 1
                if k <= mx:
                    continue          # an old order that came into view, not an insert
                self.max_id = k
                r = p - pm
                r = clip if r > clip else (-clip if r < -clip else r)
                if s > 0:
                    kd = 1 if p > self.b1 else (0 if p == self.b1 else -1)
                    imp = p - self.b1
                else:
                    kd = 1 if p < self.a1 else (0 if p == self.a1 else -1)
                    imp = self.a1 - p
                if self.IMPJ_K and self.b1 and imp >= self.IMPJ_K:
                    jcand = (s, p)
                self._ins(now, s, r, kd)
        elif new is not None:
            for s, p, oid in new:
                try:
                    k = int(oid)
                except ValueError:
                    continue
                if k > self.max_id:
                    self.max_id = k
        if b1 == 0 or a1 == 0 or a1 <= b1:
            self._cancel_quotes()
            return
        mid = (a1 + b1) * 0.5
        # flow
        f = 0
        for t in trades:
            if t.taker_owner == 'market':
                f += t.quantity if t.book_side == 'ask' else -t.quantity
        if f:
            self.cf += f
            self.fl_t.append(now)
            self.fl_c.append(self.cf)
        if self.FSET == 2:
            x = self._features2(now, mid, b1, a1, bq, aq, bq2, aq2)
        else:
            x = self._features(now, mid, b1, a1, bq, aq, bq2, aq2)
        p = self.INTERCEPT
        for c, xi in zip(self.COEF, x):
            p += c * xi
        pc = self.PRED_CLIP
        pred = pc if p > pc else (-pc if p < -pc else p)
        self.pred = pred
        if self.COEF_T is not None:
            pt = self.INTERCEPT_T
            for c, xi in zip(self.COEF_T, x):
                pt += c * xi
        else:
            pt = pred
        self.last_mid = mid
        pb1 = self.b1
        pa1 = self.a1
        self.b1 = b1
        self.a1 = a1
        if self.rec is not None:
            if mid != self._rec_lastmid:
                self.rec_mid.append((now, mid))
                self._rec_lastmid = mid
            if now - self.rec_last >= self.REC_GAP_US:
                self.rec_last = now
                self.rec.append((now, mid, a1 - b1, bq, aq) + tuple(x))
        self._vol(now, mid)
        if self.HB_ON:
            self.p_hb = self._hb(now, b1, a1, bq, aq, bq2, aq2, nb, na, trades)
        spread = a1 - b1
        self.now_cb = now
        if self.CB_ISOLATED:
            self._cb_exit(now, b1, a1)
        if self.SP_ENABLED:
            self._sp_take(now)
        if jcand is not None and now - self.last_impj >= self.IMPJ_COOL_US:
            js, jp = jcand
            gap = (a1 - jp) if js > 0 else (jp - b1)
            sd = dav if js > 0 else dbv
            if 0 < gap <= self.IMPJ_GAP and (not self.IMPJ_MAXD or sd < self.IMPJ_MAXD):
                self._jtake(js, a1 if js > 0 else b1, now)
        if self.inv > self.MAX_POS or -self.inv > self.MAX_POS:
            self._unwind()
        if self.SNIPE:
            self._snipe(now, b1, a1, bq, aq, pred, pb1, pa1)
        self.prev_bq = bq
        self.prev_aq = aq
        # ---- takes
        gtd = self.gated
        wild = gtd and self.VX_TH and self.vol > self.VX_TH
        cool = self.TAKE_COOL_US
        mxs = self.TAKE_MAX_SPREAD
        sl = self.TAKE_SLIP_TH
        self.t_max = self.TAKE_MAX
        if gtd:
            if self.VT_COOL_US is not None:
                cool = self.VT_COOL_US
            if self.VT_MAX_SPREAD is not None:
                mxs = self.VT_MAX_SPREAD
            if self.VT_SLIP_TH is not None:
                sl = self.VT_SLIP_TH
            if self.VT_MAX is not None:
                self.t_max = self.VT_MAX
            if self.COEF_V is not None:
                pt = self.INTERCEPT_V
                for c, xi in zip(self.COEF_V, x):
                    pt += c * xi
            if wild and self.VX_COOL_US is not None:
                cool = self.VX_COOL_US
        if self.TAKE_TH and self.unwind_id is None and spread <= mxs \
                and now - self.last_take >= cool:
            tm = self.TAKE_TH if (self.TAKE_TH_G is None or not self.gated) else self.TAKE_TH_G
            if wild and self.VX_TH_G is not None:
                tm = self.VX_TH_G
            th = spread * 0.5 + tm
            thb = ths = th
            tr = self.TAKE_TH_RED
            if tr is not None:
                if self.inv < 0:
                    thb = spread * 0.5 + (tr if tr < tm else tm)
                elif self.inv > 0:
                    ths = spread * 0.5 + (tr if tr < tm else tm)
            if pt > thb and aq >= self.OPPQ_LO:
                self._take(1, a1 + (1 if sl and pt > sl else 0), now)
            elif pt < -ths and bq >= self.OPPQ_LO:
                self._take(-1, b1 - (1 if sl and -pt > sl else 0), now)
            elif gtd and self.HB_ON and spread == 1 and now - self.hb_last_chg < self.HB_TSL_US:
                ph = self.p_hb
                if ph > self.HB_TH and aq >= self.OPPQ_LO and (not self.HB_AGREE or pt > 0):
                    self.n_hb += 1
                    self._take(1, a1, now)
                elif ph < -self.HB_TH and bq >= self.OPPQ_LO and (not self.HB_AGREE or pt < 0):
                    self.n_hb += 1
                    self._take(-1, b1, now)
        # ---- passive quotes
        red_only = False
        if self.gated and self.VG_WIDE and self.QUOTE:
            w = self.VG_WIDE
            buy = b1 - w
            sell = a1 + w
            if pred < -self.PULL_TH:
                buy = 0
            elif pred > self.PULL_TH:
                sell = 0
            self.ro = False
            self._side(1, buy)
            self._side(-1, sell)
            return
        if not self.QUOTE or (self.gated and not self.VG_RED):
            self._cancel_quotes()
            return
        if self.gated:
            red_only = True
        fair = mid + self.FAIR_K * pred - self.INV_SKEW * self.inv
        edge = self.EDGE1 if spread == 1 else self.EDGE2
        eb = es = edge
        if self.EDGE_RED is not None:
            if self.inv < 0:
                eb = self.EDGE_RED
            elif self.inv > 0:
                es = self.EDGE_RED
        buy = floor(fair - eb)
        lim_b = a1 - 1
        if b1 + self.MAX_IMPROVE < lim_b:
            lim_b = b1 + self.MAX_IMPROVE
        if buy > lim_b:
            buy = lim_b
        if buy < b1 - self.MAX_DEPTH:
            buy = 0
        sell = ceil(fair + es)
        lim_s = b1 + 1
        if a1 - self.MAX_IMPROVE > lim_s:
            lim_s = a1 - self.MAX_IMPROVE
        if sell < lim_s:
            sell = lim_s
        if sell > a1 + self.MAX_DEPTH:
            sell = 0
        if pred < -self.PULL_TH:
            buy = 0
        elif pred > self.PULL_TH:
            sell = 0
        self.ro = red_only
        if red_only:
            if self.inv >= 0:
                buy = 0
            if self.inv <= 0:
                sell = 0
        td = self.THIN_D
        if td and (dbv < td or dav < td):
            if self.THIN_MODE == 2:
                buy = sell = 0
            else:
                if dbv < td:
                    buy = 0
                if dav < td:
                    sell = 0
        self._side(1, buy)
        self._side(-1, sell)

    # ------------------------------------------------------------------ features
    def _ins(self, now, s, r, kd=-1):
        self.in_t.append(now)
        self.in_s.append(s)
        self.in_r.append(r)
        self.in_k.append(kd)
        if self.FSET == 2:
            j = 0 if s > 0 else 1
            for w in self.ws:
                w[j] += r
            for w in self.wn:
                w[j] += 1
            if kd >= 0:
                for c in self.kc:
                    c[1 - kd] += s
        a = self.TYP_ALPHA
        if s > 0:
            self.sb1 += r
            self.sb2 += r
            self.nb1 += 1
            self.nb2 += 1
            self.typ_b += a * (r - self.typ_b)
        else:
            self.sa1 += r
            self.sa2 += r
            self.na1 += 1
            self.na2 += 1
            self.typ_a += a * (r - self.typ_a)

    def _features(self, now, mid, b1, a1, bq, aq, bq2, aq2):
        in_t = self.in_t
        in_s = self.in_s
        in_r = self.in_r
        n = len(in_t)
        cut = now - self.INS_W1
        i = self.p1
        while i < n and in_t[i] <= cut:
            if in_s[i] > 0:
                self.sb1 -= in_r[i]
                self.nb1 -= 1
            else:
                self.sa1 -= in_r[i]
                self.na1 -= 1
            i += 1
        self.p1 = i
        cut = now - self.INS_W2
        j = self.p2
        while j < n and in_t[j] <= cut:
            if in_s[j] > 0:
                self.sb2 -= in_r[j]
                self.nb2 -= 1
            else:
                self.sa2 -= in_r[j]
                self.na2 -= 1
            j += 1
        self.p2 = j
        if j > 20000 and self.FSET == 1:
            del in_t[:j]
            del in_s[:j]
            del in_r[:j]
            del self.in_k[:j]
            self.p1 -= j
            self.p2 = 0
        tb = self.typ_b
        ta = self.typ_a
        ib1 = self.sb1 / self.nb1 - tb if self.nb1 > 0 else 0.0
        ia1 = self.sa1 / self.na1 - ta if self.na1 > 0 else 0.0
        ib2 = self.sb2 / self.nb2 - tb if self.nb2 > 0 else 0.0
        ia2 = self.sa2 / self.na2 - ta if self.na2 > 0 else 0.0
        icnt = tanh((self.nb1 - self.na1) * 0.2)
        # flow windows 100 ms, 1 s
        fl_t = self.fl_t
        fl_c = self.fl_c
        n = len(fl_t)
        fp = self.fp
        cut = now - 100_000
        i = fp[0]
        while i < n and fl_t[i] <= cut:
            i += 1
        fp[0] = i
        f100 = self.cf - fl_c[i - 1]
        cut = now - 1_000_000
        i = fp[1]
        while i < n and fl_t[i] <= cut:
            i += 1
        fp[1] = i
        f1s = self.cf - fl_c[i - 1]
        if fp[0] > 20000 and fp[1] > 2:
            k = fp[1] - 1
            del fl_t[1:k]
            del fl_c[1:k]
            fl_c[0] = fl_c[1] if len(fl_c) > 1 else self.cf
            fp[0] -= k - 1
            fp[1] -= k - 1
        # mid lags
        m_t = self.m_t
        m_v = self.m_v
        if not m_v or mid != m_v[-1]:
            m_t.append(now)
            m_v.append(mid)
        n = len(m_t)
        mp = self.mp
        lags = [0.0, 0.0, 0.0]
        for k, w in ((0, 100_000), (1, 1_000_000), (2, 10_000_000)):
            cut = now - w
            i = mp[k]
            while i + 1 < n and m_t[i + 1] <= cut:
                i += 1
            mp[k] = i
            lags[k] = mid - m_v[i]
        if mp[2] > 20000:
            k = mp[2]
            del m_t[:k]
            del m_v[:k]
            mp[0] -= k
            mp[1] -= k
            mp[2] = 0
        spread = a1 - b1
        qi = (bq - aq) / (bq + aq)
        qi2 = (bq2 - aq2) / (bq2 + aq2 + 1)
        sq = 1.0 if qi > 0 else (-1.0 if qi < 0 else 0.0)
        return (ib1, ia1, ib2, ia2, icnt, qi, qi2, qi * spread, tanh(f100 / 300.0), tanh(f1s / 1000.0),
                lags[0], lags[1], lags[2], sq if spread % 2 == 1 else 0.0, 1.0 if spread > 1 else 0.0)

    def _features2(self, now, mid, b1, a1, bq, aq, bq2, aq2):
        in_t = self.in_t
        in_s = self.in_s
        in_r = self.in_r
        in_k = self.in_k
        n = len(in_t)
        wp = self.wp
        ws = self.ws
        wn = self.wn
        for k, w in enumerate(self.INS_WINS):
            cut = now - w
            i = wp[k]
            sk = ws[k]
            nk = wn[k]
            while i < n and in_t[i] <= cut:
                j = 0 if in_s[i] > 0 else 1
                sk[j] -= in_r[i]
                nk[j] -= 1
                i += 1
            wp[k] = i
        for k, w in ((0, 100_000), (1, 500_000)):
            cut = now - w
            i = self.kp[k]
            c = self.kc[k]
            while i < n and in_t[i] <= cut:
                kd = in_k[i]
                if kd >= 0:
                    c[1 - kd] -= in_s[i]
                i += 1
            self.kp[k] = i
        lo = wp[-1]
        if self.kp[1] < lo:
            lo = self.kp[1]
        if lo > 20000:
            del in_t[:lo]
            del in_s[:lo]
            del in_r[:lo]
            del in_k[:lo]
            for k in range(len(wp)):
                wp[k] -= lo
            self.kp[0] -= lo
            self.kp[1] -= lo
        tb = self.typ_b
        ta = self.typ_a
        out = []
        for k in range(len(wp)):
            sk = ws[k]
            nk = wn[k]
            out.append(sk[0] / nk[0] - tb if nk[0] > 0 else 0.0)
            out.append(sk[1] / nk[1] - ta if nk[1] > 0 else 0.0)
        out.append(tanh((wn[2][0] - wn[2][1]) * 0.2))
        out.append(float(self.kc[0][0]))
        out.append(float(self.kc[1][0]))
        out.append(float(self.kc[0][1]))
        out.append(float(self.kc[1][1]))
        fl_t = self.fl_t
        fl_c = self.fl_c
        nf = len(fl_t)
        fp = self.fp2
        fs = []
        for k, (w, sc) in enumerate(((50_000, 200.0), (100_000, 300.0), (250_000, 500.0), (1_000_000, 1000.0),
                                     (5_000_000, 2000.0))):
            cut = now - w
            i = fp[k]
            while i < nf and fl_t[i] <= cut:
                i += 1
            fp[k] = i
            fs.append(tanh((self.cf - fl_c[i - 1]) / sc))
        if fp[0] > 20000 and fp[4] > 2:
            k = fp[4] - 1
            del fl_t[1:k]
            del fl_c[1:k]
            fl_c[0] = fl_c[1] if len(fl_c) > 1 else self.cf
            for q in range(5):
                fp[q] -= k - 1
        m_t = self.m_t
        m_v = self.m_v
        if not m_v or mid != m_v[-1]:
            m_t.append(now)
            m_v.append(mid)
        nm = len(m_t)
        mp = self.mp
        lags = [0.0, 0.0, 0.0]
        for k, w in ((0, 100_000), (1, 1_000_000), (2, 10_000_000)):
            cut = now - w
            i = mp[k]
            while i + 1 < nm and m_t[i + 1] <= cut:
                i += 1
            mp[k] = i
            lags[k] = mid - m_v[i]
        if mp[2] > 20000:
            k = mp[2]
            del m_t[:k]
            del m_v[:k]
            mp[0] -= k
            mp[1] -= k
            mp[2] = 0
        spread = a1 - b1
        qi = (bq - aq) / (bq + aq)
        qi2 = (bq2 - aq2) / (bq2 + aq2 + 1)
        sq = 1.0 if qi > 0 else (-1.0 if qi < 0 else 0.0)
        db = self.dbv
        da = self.dav
        out.extend((qi, qi2, qi * spread, fs[0], fs[1], fs[2], fs[3], fs[4], lags[0], lags[1], lags[2],
                    sq if spread % 2 == 1 else 0.0, 1.0 if spread > 1 else 0.0, (db - da) / (db + da + 1.0),
                    log1p(bq), log1p(aq)))
        return out

    def _hb(self, now, b1, a1, bq, aq, bq2, aq2, nb, na, trades):
        """HB25 1 s forecast (feature code of strategies/hybrid_mm_r2_pnlmax.py, own state)."""
        f = 0
        v = 0
        for t in trades:
            if t.taker_owner == 'market':
                v += t.quantity
                f += t.quantity if t.book_side == 'ask' else -t.quantity
        ev_t = self.hb_ev_t
        ev_f = self.hb_ev_f
        ev_v = self.hb_ev_v
        if v:
            self.hb_cf += f
            self.hb_cv += v
            ev_t.append(now)
            ev_f.append(self.hb_cf)
            ev_v.append(self.hb_cv)
        fp = self.hb_fp
        n = len(ev_t)
        fsum = [0, 0, 0, 0, 0]
        for k, w in enumerate((100_000, 300_000, 1_000_000, 3_000_000, 10_000_000)):
            cut = now - w
            i = fp[k]
            while i < n and ev_t[i] <= cut:
                i += 1
            fp[k] = i
            fsum[k] = self.hb_cf - ev_f[i - 1]
        vol1s = self.hb_cv - ev_v[fp[2] - 1]
        if fp[0] > 50_000:
            cut = fp[4] - 1
            del ev_t[1:cut]
            del ev_f[1:cut]
            del ev_v[1:cut]
            ev_f[0] = ev_f[1] if len(ev_f) > 1 else self.hb_cf
            ev_v[0] = ev_v[1] if len(ev_v) > 1 else self.hb_cv
            for k in range(5):
                fp[k] -= cut - 1
        mid = (a1 + b1) * 0.5
        m_t = self.hb_m_t
        m_v = self.hb_m_v
        if mid != self.hb_last_mid or not m_t:
            if m_t:
                self.hb_last_dir = 1.0 if mid > self.hb_last_mid else -1.0
            self.hb_last_chg = now
            m_t.append(now)
            m_v.append(mid)
            self.hb_last_mid = mid
        mp = self.hb_mp
        n = len(m_t)
        lags = [0.0, 0.0, 0.0, 0.0, 0.0]
        for k, w in enumerate((100_000, 300_000, 1_000_000, 10_000_000, 60_000_000)):
            cut = now - w
            i = mp[k]
            while i + 1 < n and m_t[i + 1] <= cut:
                i += 1
            mp[k] = i
            lags[k] = mid - m_v[i]
        if mp[0] > 20_000:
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
        tsl = log1p((now - self.hb_last_chg) / 1000.0)
        ld = self.hb_last_dir
        x = (qi, qi * qi * qi, qi if spread > 1 else 0.0, qi2, tanh(fsum[0] / 300.0), f1s,
             tanh(fsum[4] / 3000.0), lags[2], lags[3], lags[4], half,
             qid, ni, tanh(fsum[1] / 500.0), tanh(fsum[3] / 2000.0), log1p(vol1s), tsl,
             ld, ld / (1.0 + tsl), qi * f1s, 1.0 if spread > 1 else 0.0,
             log1p(bq), log1p(aq), lags[0], lags[1])
        p = self.INTERCEPT_HB
        for c, xi in zip(self.COEF_HB, x):
            p += c * xi
        return p

    def _vol(self, now, mid):
        vm = self.vmid
        if vm and mid != vm:
            d = mid - vm
            self.vq_t.append(now)
            self.vq_v.append(d * d)
            self.vsum += d * d
        self.vmid = mid
        cut = now - self.VG_WIN_US
        q_t = self.vq_t
        i = self.vi
        n = len(q_t)
        while i < n and q_t[i] <= cut:
            self.vsum -= self.vq_v[i]
            i += 1
        if i > 5000:
            del q_t[:i]
            del self.vq_v[:i]
            i = 0
        self.vi = i
        v = self.vsum * 1_000_000 / self.VG_WIN_US
        self.vol = sqrt(v) if v > 0 else 0.0
        if self.VG_TH and self.vol > self.VG_TH:
            self.vg_until = now + self.VG_HOLD_US
            self.gated = True
        elif self.RS_EXIT_TH and self.gated and self.vol > self.RS_EXIT_TH:
            self.gated = True
        else:
            self.gated = now < self.vg_until

    # ------------------------------------------------------------------ execution
    def _expo(self, sign):
        e = 0
        for o in self.orders.values():
            if o[0] == sign and o[3] != 2:
                e += o[2]
        return e

    def _side(self, sign, target):
        """Keep quotes inside [target - KEEP_DEEP, target] (bids; mirrored for asks); top up the target level.

        Size at the target = min(ORDER_SIZE, MAX_POS + CAP_EXTRA - sign*inv - other same-side exposure): with
        ORDER_SIZE > MAX_POS a full fill flips the position toward the opposite band edge (HB5 semantics)."""
        if self.SP_ENABLED and sign == self.sp_side:
            target = 0
        orders = self.orders
        lim = self.MAX_POS - self.CB_RESERVE
        over = sign * self.inv >= lim
        at_target = 0
        expo = 0
        kd = self.KEEP_DEEP
        for oid, o in orders.items():
            if o[0] != sign or o[3] == 2:
                continue
            if o[4] != _QUOTE:
                expo += o[2]
                continue
            if target and not over and 0 <= sign * (target - o[1]) <= kd:
                if o[1] == target:
                    at_target += o[2]
                else:
                    expo += o[2]
                continue
            self.cancel_order(oid)
            o[3] = 2
        if not target or over:
            return
        pending = sum(o[2] for o in orders.values() if o[0] == sign and o[3] == 2) if self.CB_RESERVE else 0
        cap = lim + self.CAP_EXTRA - sign * self.inv - expo - pending
        if self.ro:
            r = -sign * self.inv - expo
            if cap > r:
                cap = r
        if cap > self.ORDER_SIZE:
            cap = self.ORDER_SIZE
        need = cap - at_target
        if need < self.MIN_ADD or (at_target and need < self.MIN_TOPUP):
            return
        oid = self.send_order(OrderRequest(side=_BUY if sign > 0 else _SELL, price=target,
                                           quantity=need, order_type=_LIMIT))
        orders[oid] = [sign, target, need, 0, _QUOTE]

    def _take(self, sign, price, now):
        for o in self.orders.values():
            if o[0] == sign and (o[4] == _TAKE or o[4] == _SNIPE or o[4] == _STALE):
                return
        expo = 0
        for oid, o in self.orders.items():
            if o[0] != sign or o[3] == 2:
                continue
            if o[4] == _QUOTE:
                self.cancel_order(oid)
                o[3] = 2
            else:
                expo += o[2]
        pending = sum(o[2] for o in self.orders.values() if o[0] == sign and o[3] == 2) if self.CB_RESERVE else 0
        qty = self.MAX_POS - self.CB_RESERVE - sign * self.inv - expo - pending
        if qty > self.t_max:
            qty = self.t_max
        if qty < 1:
            return
        oid = self.send_order(OrderRequest(side=_BUY if sign > 0 else _SELL, price=price,
                                           quantity=qty, order_type=_IOC))
        self.orders[oid] = [sign, price, qty, 0, _TAKE]
        self.last_take = now
        self.n_take += 1

    def _jtake(self, sign, price, now):
        expo = 0
        for oid, o in self.orders.items():
            if o[0] != sign or o[3] == 2:
                continue
            if o[4] == _QUOTE:
                self.cancel_order(oid)
                o[3] = 2
            else:
                expo += o[2]
        pending = sum(o[2] for o in self.orders.values() if o[0] == sign and o[3] == 2) if self.CB_RESERVE else 0
        qty = self.MAX_POS - self.CB_RESERVE - sign * self.inv - expo - pending
        extra = self.IMPJ_QTY
        if extra:
            room = 950 - sign * self.inv - expo
            qty = qty + extra if qty + extra < room else room
        if qty < 1:
            return
        px = price + sign * self.IMPJ_SLIP
        if px <= 0:
            return
        oid = self.send_order(OrderRequest(side=_BUY if sign > 0 else _SELL, price=px, quantity=qty, order_type=_IOC))
        self.orders[oid] = [sign, px, qty, 0, _SNIPE]
        self.last_impj = now
        self.last_take = now
        self.n_impj += 1
        if extra:
            self.hold_until = now + self.IMPJ_HOLD_US

    def _snipe(self, now, b1, a1, bq, aq, pred, pb1, pa1):
        """Stale-side cancel cascade: the touch queue collapses without a price change while the forecast agrees."""
        if now - self.last_sn < self.SN_HOLD_US:
            return
        pa = self.prev_aq
        pb = self.prev_bq
        sign = 0
        if a1 == pa1 and pa >= self.SN_MINQ and aq <= self.SN_DROP * pa and pred > self.SN_PRED:
            sign = 1
        elif b1 == pb1 and pb >= self.SN_MINQ and bq <= self.SN_DROP * pb and pred < -self.SN_PRED:
            sign = -1
        if not sign:
            return
        price = a1 + 20 if sign > 0 else b1 - 20
        qty = self.SN_QTY
        room = 950 - sign * self.inv - self._expo(sign)
        if qty > room:
            qty = room
        if qty < 1 or price <= 0:
            return
        oid = self.send_order(OrderRequest(side=_BUY if sign > 0 else _SELL, price=price,
                                           quantity=qty, order_type=_IOC))
        self.orders[oid] = [sign, price, qty, 0, _SNIPE]
        self.last_sn = now
        self.n_snipe += 1

    def _cancel_quotes(self):
        for oid, o in self.orders.items():
            if o[3] != 2 and o[4] == _QUOTE:
                self.cancel_order(oid)
                o[3] = 2

    def _guard(self, sign):
        room = self.MAX_POS - sign * self.inv
        live = []
        expo = 0
        for oid, o in self.orders.items():
            if o[0] != sign or o[3] == 2 or o[4] == _UNWIND:
                continue
            expo += o[2]
            if o[4] == _QUOTE:
                live.append((oid, o))
        while expo > room and live:
            oid, o = live.pop()
            self.cancel_order(oid)
            o[3] = 2
            expo -= o[2]

    def _unwind(self):
        if self.unwind_id is not None or not self.b1 or self.now_cb < self.hold_until:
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

    # ------------------------------------------------------------------ private feed
    def _cb_parent_private(self, event):
        oid = event.order_id
        o = self.orders.get(oid)
        if o is None:
            return
        st = event.status
        if st is _PART or st is _FILLED:
            self.inv += o[0] * event.filled_quantity
            o[2] = event.remaining_quantity
            if st is _FILLED:
                del self.orders[oid]
                if oid == self.unwind_id:
                    self.unwind_id = None
            if self.inv > self.MAX_POS or -self.inv > self.MAX_POS:
                self._unwind()
            if self.FILL_GUARD:
                self._guard(o[0])
        elif st is _ACCEPTED:
            if o[3] == 0:
                o[3] = 1
        elif st is _CANCELED:
            del self.orders[oid]
            if oid == self.unwind_id:
                self.unwind_id = None
        elif st is _REJECTED:
            if o[3] != 1:
                del self.orders[oid]
                if oid == self.unwind_id:
                    self.unwind_id = None

    def start_recording(self):
        self.rec = []
        self.rec_mid = []
        self._rec_lastmid = None

    def stats(self):
        return {'profit_limits': self.cb_profit_limits, 'profit_cancels': self.cb_profit_cancels,
                'capacity_reserve': self.CB_RESERVE, 'isolated': self.CB_ISOLATED,
                'packet_completed': self.cb_completed, 'packet_realized_cash': self.cb_closed_cash,
                'packet_open_cash': self.cb_packet_cash, 'packet_open_inventory': self.inv if self.CB_ISOLATED else 0,
                'packet_exits': self.cb_exits, 'stale_candidates': self.sp_candidates, 'stale_capacity_waits': self.sp_wait_capacity,
                'stale_submits': self.sp_submits, 'stale_requested_lots': self.sp_requested, 'hb_takes': self.n_hb, 'takes': self.n_take, 'unwinds': self.n_unwind, 'snipes': self.n_snipe, 'impj': self.n_impj, 'inv': self.inv,
                'open': len(self.orders), 'typ_b': round(self.typ_b, 3), 'typ_a': round(self.typ_a, 3)}

    def _sp_observe(self, snapshot, trades):
        self.sp_side = 0
        if not self.SP_ENABLED:
            return
        now = snapshot.timestamp_us
        initial = self.sp_last_us is None
        if initial or now - self.sp_last_us > 1000000:
            self.sp_seen = {}
            self.sp_fresh.clear()
            self.sp_start_us = now
            initial = True
        self.sp_last_us = now
        previous = self.sp_max_id
        highest = previous
        seen = {}
        touches = []
        for sign, orders in ((1, snapshot.bids), (-1, snapshot.asks)):
            price = total = old = 0
            for order in orders:
                if order.owner != 'market':
                    continue
                born = self.sp_seen.get(order.order_id, now)
                seen[order.order_id] = born
                if not price:
                    price = order.price
                if order.price == price:
                    total += order.quantity
                    if now - born >= self.SP_AGE_US:
                        old += order.quantity
                try:
                    number = int(order.order_id)
                except ValueError:
                    continue
                if not initial and order.order_id not in self.sp_seen and number > previous:
                    self.sp_fresh.append((now, sign, order.price))
                if number > highest:
                    highest = number
            touches.append((price, total, old))
        for trade in trades:
            if trade.taker_owner == 'market':
                try:
                    number = int(trade.taker_order_id)
                except ValueError:
                    continue
                if number > highest:
                    highest = number
        self.sp_seen = seen
        self.sp_max_id = highest
        while self.sp_fresh and self.sp_fresh[0][0] <= now - self.SP_WINDOW_US:
            self.sp_fresh.popleft()
        bid, bq, bold = touches[0]
        ask, aq, aold = touches[1]
        if not bid or not ask or ask <= bid:
            self.sp_seen = {}
            self.sp_fresh.clear()
            self.sp_start_us = now
            return
        if now - self.sp_start_us < self.SP_WARM_US or ask - bid > self.SP_MAX_SPREAD:
            return
        buys = [p for _, sign, p in self.sp_fresh if sign > 0]
        sells = [p for _, sign, p in self.sp_fresh if sign < 0]
        if len(buys) < self.SP_MIN_FRESH or len(sells) < self.SP_MIN_FRESH:
            return
        fair = (median(buys) + median(sells)) * .5
        if self.SP_REVERSE:
            fair = bid + ask - fair
        if fair - ask >= self.SP_EDGE and aold >= self.SP_OLD_SHARE * aq:
            self.sp_side, self.sp_price, self.sp_old_lots = 1, ask, aold
        elif bid - fair >= self.SP_EDGE and bold >= self.SP_OLD_SHARE * bq:
            self.sp_side, self.sp_price, self.sp_old_lots = -1, bid, bold
        if self.sp_side:
            self.sp_candidates += 1

    def _sp_take(self, now):
        sign = self.sp_side
        if self.CB_ISOLATED and (self.inv or self.orders or self.cb_entered_us is not None):
            return
        if not sign:
            return
        if self.unwind_id is not None or abs(self.inv) > self.MAX_POS:
            self.sp_side = 0
            return
        if now - self.last_take < self.SP_COOL_US:
            return
        for oid, order in self.orders.items():
            if order[0] == sign and order[4] == _QUOTE and order[3] != 2:
                self.cancel_order(oid)
                order[3] = 2
        # Pending cancels still reserve capacity until their private confirmation.
        exposure = sum(order[2] for order in self.orders.values() if order[0] == sign)
        quantity = min(self.SP_QUANTITY, self.sp_old_lots, self.MAX_POS - sign * self.inv - exposure)
        if quantity < 1:
            self.sp_wait_capacity += 1
            return
        if any(order[0] == sign and order[4] != _QUOTE for order in self.orders.values()):
            return
        oid = self.send_order(OrderRequest(side=_BUY if sign > 0 else _SELL,
            price=self.sp_price, quantity=quantity, order_type=_IOC))
        self.orders[oid] = [sign, self.sp_price, quantity, 0, _STALE]
        self.last_take = now
        self.n_take += 1
        self.sp_submits += 1
        self.sp_requested += quantity


    def _cb_exit(self, now, bid, ask):
        if self.cb_entered_us is None or not self.inv:
            return
        due = now - self.cb_entered_us >= 1000000
        if self.CB_TP:
            if not due:
                if self.orders:
                    return
                average = self.cb_entry_value / self.cb_entry_quantity
                sign = -1 if self.inv > 0 else 1
                price = ceil(average + 1) if sign < 0 else floor(average - 1)
                if price <= 0:
                    return
                oid = self.send_order(OrderRequest(side=_BUY if sign > 0 else _SELL,
                    price=price, quantity=abs(self.inv), order_type=_LIMIT))
                self.orders[oid] = [sign, price, abs(self.inv), 0, _PROFIT_EXIT]
                self.cb_tp_id = oid
                self.cb_profit_limits += 1
                return
            if self.cb_tp_id is not None and self.cb_tp_id in self.orders:
                order = self.orders[self.cb_tp_id]
                if order[3] != 2:
                    self.cancel_order(self.cb_tp_id)
                    order[3] = 2
                    self.cb_profit_cancels += 1
                return
        if not due or self.orders:
            return
        sign = -1 if self.inv > 0 else 1
        price = bid if sign < 0 else ask
        oid = self.send_order(OrderRequest(side=_BUY if sign > 0 else _SELL, price=price,
            quantity=abs(self.inv), order_type=_IOC))
        self.orders[oid] = [sign, price, abs(self.inv), 0, _PACKET_EXIT]
        self.unwind_id = oid
        self.cb_exits += 1


    def on_private_order_update(self, event):
        order = self.orders.get(event.order_id)
        if self.CB_ISOLATED and order is not None and event.filled_quantity:
            self.cb_packet_cash -= order[0] * event.fill_price * event.filled_quantity
            if order[4] == _STALE:
                self.cb_entry_quantity += event.filled_quantity
                self.cb_entry_value += event.fill_price * event.filled_quantity
                if self.cb_entered_us is None:
                    self.cb_entered_us = event.timestamp_us
        self._cb_parent_private(event)
        if self.cb_tp_id is not None and self.cb_tp_id not in self.orders:
            self.cb_tp_id = None
        if self.CB_ISOLATED and self.cb_entered_us is not None and not self.inv and not self.orders:
            self.cb_completed += 1
            self.cb_closed_cash += self.cb_packet_cash
            self.cb_packet_cash = 0.
            self.cb_entered_us = None
            self.cb_entry_quantity = 0
            self.cb_entry_value = 0.
            self.cb_tp_id = None

