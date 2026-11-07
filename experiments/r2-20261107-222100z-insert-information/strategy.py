"""IFJ: insert-price fair-value maker-taker with volatility / jump protection.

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


class InsertFairMM(BaseStrategy):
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
    FAIR_K = 0.7
    EDGE1 = 0.15
    EDGE2 = 0.5
    MAX_IMPROVE = 0
    MAX_DEPTH = 2
    KEEP_DEEP = 0
    PULL_TH = 0.6
    QUOTE = 1
    INV_SKEW = 0.0            # fair -= INV_SKEW * inventory (ticks per lot)
    EDGE_RED = None           # edge for the side that reduces |inventory| (None = same as EDGE1/EDGE2)
    VG_RED = 0                # while gated: keep reduce-only passive quotes instead of pulling all
    VG_WIDE = 0               # while gated: quote VG_WIDE ticks outside the touch instead of pulling (0 = off)
    THIN_D = 0                # pull passive quotes when visible market depth on a side < THIN_D (0 = off)
    THIN_MODE = 2             # 1: pull the thin side only, 2: pull both sides
    # ---- takes
    TAKE_TH = 0.4
    TAKE_MAX = 200
    TAKE_TH_G = 0.1           # take margin while volatility-gated (None = TAKE_TH)
    TAKE_TH_RED = None        # take margin when the take reduces |inventory| (None = no special case)
    TAKE_SLIP_TH = 1.5
    TAKE_COOL_US = 50_000
    # ---- forecast confidence (r2-20261107-215000z-ifj-forecast-confidence; frozen: mode 1 takes while gated)
    CF_MODE = 1         # 0 off | 1 insert count c=min(1,cnt/CF_N) | 2 horizon agreement | 3 component agreement
    CF_SKEW = 0         # 1: fair skew scale = CF_FLOOR + (1-CF_FLOOR)*c applied to FAIR_K*pred
    CF_TAKE = 1         # 1: take margin tm /= max(c, CF_MINC); skip takes when c < CF_TAKE_MIN
    CF_N = 28           # mode 1: insert count in the 100 ms window that saturates confidence at 1
    CF_LO = 0.3         # modes 2/3: confidence assigned when horizons/components disagree
    CF_FLOOR = 0.0      # minimum skew scale at c = 0
    CF_MINC = 0.2       # lower bound on c used in the take-threshold division
    CF_TAKE_MIN = 0.0   # skip takes entirely when c is below this (0 = never skip)
    CF_TAKE_G = 1       # take confidence scope: 0 always | 1 only while volatility-gated | 2 only while not gated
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
    INFO_MODE = 0
    INFO_COEF = ()
    # ---- research only
    REC_GAP_US = 50_000

    def __init__(self):
        super().__init__()
        self.info_entries = []
        self.info_seen = set()
        self.info_anchors = (None, None)
        self.info_visible = {}
        self.info_origin = {}
        self.info_x = [0.0] * 12
        self.info_journal = []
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
        self.cf_c = 1.0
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
        now = snapshot.timestamp_us
        if self.INFO_MODE:
            self._info_snapshot(snapshot, trades)
        prev = self.prev_ids
        ids = set()
        new = None
        b1 = a1 = 0
        bq = aq = bq2 = aq2 = 0
        dbv = dav = 0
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
                if self.INFO_MODE:
                    self._info_insert(now, s, r, oid)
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
        if self.INFO_MODE:
            info = self._info_features(now)
            if self.INFO_COEF:
                for c, xi in zip(self.INFO_COEF, tuple(x) + tuple(info) + (1.0,)):
                    p += c * xi
        pc = self.PRED_CLIP
        pred = pc if p > pc else (-pc if p < -pc else p)
        self.pred = pred
        self.cf_c = self._confidence(x)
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
        spread = a1 - b1
        self.now_cb = now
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
        if self.TAKE_TH and self.unwind_id is None and spread <= self.TAKE_MAX_SPREAD \
                and now - self.last_take >= self.TAKE_COOL_US:
            tm = self.TAKE_TH if (self.TAKE_TH_G is None or not self.gated) else self.TAKE_TH_G
            if self.CF_MODE and self.CF_TAKE and (not self.CF_TAKE_G or (self.CF_TAKE_G == 1) == self.gated):
                c = self.cf_c
                if c < self.CF_TAKE_MIN:
                    tm = None
                else:
                    mc = self.CF_MINC
                    tm = tm / (c if c > mc else mc)
            if tm is not None:
                th = spread * 0.5 + tm
                thb = ths = th
                tr = self.TAKE_TH_RED
                if tr is not None:
                    if self.inv < 0:
                        thb = spread * 0.5 + (tr if tr < tm else tm)
                    elif self.inv > 0:
                        ths = spread * 0.5 + (tr if tr < tm else tm)
                sl = self.TAKE_SLIP_TH
                if pt > thb and aq >= self.OPPQ_LO:
                    self._take(1, a1 + (1 if sl and pt > sl else 0), now)
                elif pt < -ths and bq >= self.OPPQ_LO:
                    self._take(-1, b1 - (1 if sl and -pt > sl else 0), now)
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
        ks = 1.0
        if self.CF_MODE and self.CF_SKEW:
            fl = self.CF_FLOOR
            ks = fl + (1.0 - fl) * self.cf_c
        fair = mid + self.FAIR_K * ks * pred - self.INV_SKEW * self.inv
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

    # ------------------------------------------------------------------ confidence
    def _confidence(self, x):
        """c in [0, 1] from quantities the forecast already computes; 1 = full confidence. Modes 2/3 assume
        FSET 1 feature layout (x[0:4] = insert centres 100/500 ms, x[5:10] = imbalance/flow components)."""
        m = self.CF_MODE
        if not m or (m >= 2 and self.FSET != 1):
            return 1.0
        if m == 1:
            cnt = self.nb1 + self.na1          # visible inserts in the 100 ms window
            n = self.CF_N
            return 1.0 if cnt >= n else cnt / n
        if m == 2:
            s1 = x[0] + x[1]                   # 100 ms insert centre (bid + ask side, signed)
            s2 = x[2] + x[3]                   # 500 ms insert centre
            return 1.0 if (s1 > 0) == (s2 > 0) and s1 != 0.0 else self.CF_LO
        co = self.COEF                         # component agreement: insert vs imbalance/flow contribution
        ins = co[0] * x[0] + co[1] * x[1] + co[2] * x[2] + co[3] * x[3] + co[4] * x[4]
        flo = co[5] * x[5] + co[6] * x[6] + co[7] * x[7] + co[8] * x[8] + co[9] * x[9]
        return 1.0 if (ins > 0) == (flo > 0) and ins != 0.0 else self.CF_LO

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
        orders = self.orders
        lim = self.MAX_POS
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
        cap = lim + self.CAP_EXTRA - sign * self.inv - expo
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
            if o[0] == sign and (o[4] == _TAKE or o[4] == _SNIPE):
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
        qty = self.MAX_POS - sign * self.inv - expo
        if qty > self.TAKE_MAX:
            qty = self.TAKE_MAX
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
        qty = self.MAX_POS - sign * self.inv - expo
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
    def on_private_order_update(self, event):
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
        return {'takes': self.n_take, 'unwinds': self.n_unwind, 'snipes': self.n_snipe, 'impj': self.n_impj, 'inv': self.inv,
                'open': len(self.orders), 'typ_b': round(self.typ_b, 3), 'typ_a': round(self.typ_a, 3)}

    def _info_snapshot(self, snapshot, trades):
        now = snapshot.timestamp_us
        visible = {}
        for o in snapshot.bids + snapshot.asks:
            if o.owner == 'market':
                visible[o.order_id] = o
        anchors = (snapshot.bids[0].price if snapshot.bids else None,
                   snapshot.asks[0].price if snapshot.asks else None)
        prior = self.info_anchors
        origin = {}
        for oid, o in visible.items():
            if oid not in self.prev_ids:
                best = prior[0] if o.side == _BUY else prior[1]
                origin[oid] = 1 if (oid in self.info_seen or best is None or abs(o.price - best) >= 20) else 0
        self.info_seen.update(visible)
        self.info_origin = origin
        self.info_visible = visible
        self.info_anchors = anchors
        fills = {}
        for trade in trades:
            oid = trade.maker_order_id
            fills[oid] = fills.get(oid, 0) + trade.quantity
        live = []
        for row in self.info_entries:
            if now - row[0] >= self.INS_W2:
                continue
            oid = row[8]
            row[5] += fills.get(oid, 0)
            if oid in visible:
                row[6] = 0
            elif row[5] >= row[4]:
                row[6] = 1
            elif row[6] != 2:
                best = anchors[0] if row[1] > 0 else anchors[1]
                row[6] = 3 if best is None or abs(row[3] - best) >= 20 else 2
            live.append(row)
        self.info_entries = live

    def _info_insert(self, now, side, mark, oid):
        o = self.info_visible[oid]
        origin = self.info_origin.get(oid, 1)
        self.info_entries.append([now, side, mark, o.price, o.quantity, 0, 0, origin, oid])
        if self.rec is not None:
            self.info_journal.append((now, oid, side, mark, origin))

    def _info_features(self, now):
        sums = [0.0] * 12
        for row in self.info_entries:
            age = now - row[0]
            side = 0 if row[1] > 0 else 1
            centered = row[2] - (self.typ_b if side == 0 else self.typ_a)
            for wi, window in enumerate((self.INS_W1, self.INS_W2)):
                if age >= window:
                    continue
                if row[6] in (1, 2):
                    sums[wi * 4 + (row[6] - 1) * 2 + side] += centered
                if row[7]:
                    sums[8 + wi * 2 + side] += centered
        denoms = (self.nb1, self.na1, self.nb2, self.na2)
        for wi in range(2):
            for side in range(2):
                n = denoms[wi * 2 + side]
                if n:
                    for state in range(2):
                        sums[wi * 4 + state * 2 + side] /= n
                    sums[8 + wi * 2 + side] /= n
        self.info_x = sums
        return sums
