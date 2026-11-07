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
    FAIR_K = 0.6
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
    # ---- research only
    REC_GAP_US = 50_000
    # ---- r2-20261107-211500z-mechanism-stack ports (all off -> IFJ unchanged) ----
    # Shock guard from experiments/r2-20261107-201000z-shock-guard (111129 on the HB5/r2vol baseline):
    # after a directional 1 s mid jump, keep passive quotes off the run-over side (or both sides) for a
    # cooldown. Computed in the quoting path from a ring buffer of sampled mids, never in the forecast.
    SG_TICKS = 0.0            # |mid change over SG_WIN_US| >= this (ticks) -> shock (0 = off)
    SG_WIN_US = 1_000_000     # causal jump window
    SG_STEP_US = 50_000       # sample the mid at most every this many us for the jump reference
    SG_LVLS = 0               # one callback's trades across >= this many prices on one side -> shock (0 = off)
    SG_LOTS = 0               # ... or >= this many lots on one side (0 = off)
    SG_COOL_US = 2_000_000    # block for this long after a shock
    SG_BOTH = 1               # 1 = block both sides during cooldown, 0 = only the side run over
    # Market-by-order fair-value terms from experiments/r2-20261107-201000z-mbo-order-signals (107536 on
    # HB5/r2vol): relative age and large-order share of the visible touch queues, demeaned online.
    MBO_AGE_W = 0.0           # ticks per tanh unit of demeaned (mean ask age - bid age) at the touch
    MBO_AGE_K = 0.10          # scale of that age difference, seconds
    MBO_SH_W = 0.0            # ticks per tanh unit of demeaned (large share of ask queue - bid queue)
    MBO_SH_K = 0.15           # scale of that share difference
    MBO_EMA_US = 120_000_000  # EMA time constant for the online feature means subtracted before tanh
    MBO_LARGE = 100           # lots; a resting order at least this big counts as large
    MBO_SH_DEN = 50           # share denominator floor: large_qty / (best_queue + this)
    MBO_SEEN_MAX = 400_000    # first-seen map pruning bound (never hit inside a 450 s fold)

    def __init__(self):
        super().__init__()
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
        self.sg_q = []            # (ts, mid) samples used by the causal jump detector
        self.sg_i = 0
        self.sg_dir = 0
        self.sg_until = -10**18
        self.n_sg = 0
        self.mbo_seen = {}        # market order id -> first visible timestamp_us
        self.mbo_ema_age = 0.0
        self.mbo_ema_sh = 0.0
        self.mbo_ema_t = 0

    # ------------------------------------------------------------------ public feed
    def on_order_book_change(self, snapshot, trades):
        now = snapshot.timestamp_us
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
                else:
                    kd = 1 if p < self.a1 else (0 if p == self.a1 else -1)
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
        sg_off = False
        if self.SG_TICKS or self.SG_LVLS or self.SG_LOTS:
            self._shock(now, mid, trades)
            sg_off = now < self.sg_until
        spread = a1 - b1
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
            if sg_off:
                buy, sell = self._sg_pull(buy, sell)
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
        if self.MBO_AGE_W or self.MBO_SH_W:
            fair += self._mbo_shift(snapshot, now, b1, a1, bq, aq)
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
        if sg_off:
            buy, sell = self._sg_pull(buy, sell)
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
    def _shock(self, now, mid, trades):
        """Causal shock detector: a large mid jump in SG_WIN_US (or a one-sided trade sweep).

        Arms sg_dir/sg_until; while now < sg_until the passive quotes stay off the blocked side(s).
        Same detector as the HB5 shock-guard port (ring buffer of sampled mids, quoting path only).
        """
        q = self.sg_q
        if not q or now - q[-1][0] >= self.SG_STEP_US:
            q.append((now, mid))
        i = self.sg_i
        cut = now - self.SG_WIN_US
        n = len(q)
        while i < n and q[i][0] <= cut:
            i += 1
        if i > 5000:
            del q[:i]
            i = 0
        self.sg_i = i
        dirn = 0
        if self.SG_TICKS and q:
            jump = mid - q[i][1] if i < n else mid - q[0][1]
            if jump >= self.SG_TICKS:
                dirn = 1
            elif jump <= -self.SG_TICKS:
                dirn = -1
        if (self.SG_LVLS or self.SG_LOTS) and dirn == 0:
            lv = {}
            lots = {}
            for t in trades:
                side = 1 if t.book_side == 'ask' else -1
                got = lv.get(side)
                if got is None:
                    lv[side] = {t.price}
                    lots[side] = t.quantity
                else:
                    got.add(t.price)
                    lots[side] += t.quantity
            for side in (-1, 1):
                got = lv.get(side)
                if got is None:
                    continue
                if (self.SG_LVLS and len(got) >= self.SG_LVLS) or (self.SG_LOTS and lots[side] >= self.SG_LOTS):
                    dirn = side
                    break
        if dirn == 0:
            return
        self.sg_dir = dirn
        self.sg_until = now + self.SG_COOL_US
        self.n_sg += 1

    def _sg_pull(self, buy, sell):
        """Passive quote pair during a shock cooldown: drop the blocked side(s)."""
        if self.SG_BOTH:
            return 0, 0
        if self.sg_dir > 0:
            return buy, 0
        return 0, sell

    def _mbo_shift(self, snapshot, now, b1, a1, bq, aq):
        """Fair-value shift (ticks) from individual orders at the touch: relative queue age and large share.

        Age is measured from when an order id first appeared in the public feed; orders that leave and
        re-enter restart their age. Both raw features are demeaned by a causal EMA (MBO_EMA_US) and
        tanh-scaled, so only the online deviation drives the quote. Reads only current+past snapshots.
        """
        seen = self.mbo_seen
        if len(seen) > self.MBO_SEEN_MAX:
            seen.clear()
        age_b = age_s = lg_b = lg_s = nb_n = ns_n = 0
        for book, price0, sign in ((snapshot.bids, b1, 1), (snapshot.asks, a1, -1)):
            for o in book:
                if o.owner != 'market' or o.price != price0:
                    continue
                fs = seen.get(o.order_id)
                if fs is None:
                    seen[o.order_id] = now
                    fs = now
                d = now - fs
                if sign > 0:
                    age_b += d
                    nb_n += 1
                    if o.quantity >= self.MBO_LARGE:
                        lg_b += o.quantity
                else:
                    age_s += d
                    ns_n += 1
                    if o.quantity >= self.MBO_LARGE:
                        lg_s += o.quantity
        raw_age = (age_s / ns_n - age_b / nb_n) / 1e6 if nb_n and ns_n else 0.0
        sh_b = lg_b / (bq + self.MBO_SH_DEN) if bq else 0.0
        sh_s = lg_s / (aq + self.MBO_SH_DEN) if aq else 0.0
        raw_sh = sh_s - sh_b
        dt = now - self.mbo_ema_t
        al = dt / (dt + self.MBO_EMA_US) if self.mbo_ema_t else 1.0
        self.mbo_ema_t = now
        self.mbo_ema_age += al * (raw_age - self.mbo_ema_age)
        self.mbo_ema_sh += al * (raw_sh - self.mbo_ema_sh)
        da = raw_age - self.mbo_ema_age
        ds = raw_sh - self.mbo_ema_sh
        return self.MBO_AGE_W * tanh(da / self.MBO_AGE_K) + self.MBO_SH_W * tanh(ds / self.MBO_SH_K)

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
        return {'takes': self.n_take, 'unwinds': self.n_unwind, 'snipes': self.n_snipe, 'inv': self.inv,
                'open': len(self.orders), 'typ_b': round(self.typ_b, 3), 'typ_a': round(self.typ_a, 3),
                'shocks': self.n_sg}
