"""IFJ v2: insert-price fair-value maker-taker with forecast-conditioned inventory reload,
post-latency MBO v2 linear forecast, and passive queue/cascade microstructure guards.

Experiment r2-20261107-213100z-ifj-reload-and-mbo-v2 (Padias / gemini-4-argon / low).
Parent: r2-20261107-205200z-insert-fair-jump-mm (LufyCZ).

With all v2 flags at their default off values, behavior is bit-for-bit identical to
ifj_submit_r2.py (and with TAKE_SLIP_TH = 1.5, identical to s5_SLIP1.5).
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


class InsertFairMMV2(BaseStrategy):
    # ---- risk / sizing
    MAX_POS = 100
    ORDER_SIZE = 200
    UNWIND_SLIP = 1
    FILL_GUARD = 1
    CAP_EXTRA = 0
    MIN_ADD = 1
    MIN_TOPUP = 20
    # ---- forecast (order of FEATURE_NAMES); literals fitted strictly on R2 [60, 1350) s
    V2_FEAT = 0
    FEATURE_NAMES = ('ib1', 'ia1', 'ib2', 'ia2', 'icnt', 'qi', 'qi2', 'qis', 'f100', 'f1s',
                     'dm100', 'dm1s', 'dm10s', 'half', 'sp2')
    V2_FEATURE_NAMES = ('ib1', 'ia1', 'ib2', 'ia2', 'icnt', 'qi', 'qi2', 'qis', 'f100', 'f1s',
                        'dm100', 'dm1s', 'dm10s', 'half', 'sp2',
                        'ib0', 'ia0', 'wb1', 'wa1', 'imp1', 'join1', 'cxv50', 'cxt50', 'cxv200', 'dimb')
    COEF = (0.435258, 0.501816, 0.131635, -0.20362, -0.013393, 0.163929, -0.05156, -0.11485,
            0.400293, 0.019527, -0.142691, 0.019071, 0.002751, -0.053276, -0.009895)
    INTERCEPT = -0.047524
    INS_CLIP = 10.0
    INS_W0 = 25_000
    INS_W1 = 100_000
    INS_W2 = 500_000
    INS_PRIOR = 0.0           # Bayesian count shrinkage on insert centers (0.0 = exact v1)
    INS_WPRIOR = 3.0          # Bayesian log-qty weight shrinkage for wb1/wa1
    TYP_B0 = -1.07
    TYP_A0 = 1.04
    TYP_ALPHA = 0.0002
    PRED_CLIP = 6.0
    # ---- quoting & Family A passive inventory reload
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
    EDGE_RED_PMAX = None      # only apply EDGE_RED when sign(inv)*pred <= EDGE_RED_PMAX (None = always)
    VG_RED = 0                # unconditional reduce-only while gated (v1 flag)
    VG_RED_PMAX = None        # Family A1: while gated & inv!=0, quote reduce-only when sign(inv)*pred <= VG_RED_PMAX
    VG_RED_EDGE = None        # optional override edge during gated reduce-only quoting
    IMP_RED = 0               # Family A2: max spread improvement on reducing side when spread >= 2
    IMP_RED_MIN = 50          # minimum |inv| to enable IMP_RED
    IMP_RED_PMAX = 0.0        # require sign(inv)*pred <= IMP_RED_PMAX to step inside spread on reducing side
    IMP_RED_RO = 1            # when stepped strictly inside touch via IMP_RED, cap order size to |inv|
    THIN_D = 0                # pull passive quotes when visible market depth on a side < THIN_D (0 = off)
    THIN_MODE = 2             # 1: pull the thin side only, 2: pull both sides
    # ---- Family C microstructure guards
    QUOTE_HYST = 0.0          # passive quote hysteresis in ticks around integer boundary (0.0 = off)
    CASC_FRAC = 0.0           # touch queue drop ratio (bq <= CASC_FRAC * prev_bq at same touch) to pull side (0.0 = off)
    CASC_MINQ = 80            # minimum prior touch queue to trigger CASC_FRAC
    CASC_PMAX = 0.0           # require opposing/neutral forecast (sign*pred <= CASC_PMAX) for cascade pull
    CASC_HOLD_US = 150_000    # hold duration in us for defensive cascade pull
    # ---- takes & Family A3 active inventory reload
    TAKE_TH = 0.4
    TAKE_MAX = 200
    TAKE_TH_G = 0.1           # take margin while volatility-gated (None = TAKE_TH)
    TAKE_TH_RED = None        # take margin when the take reduces |inventory| (None = no special case)
    TAKE_TH_G_RED = None      # gated take margin when the take reduces |inventory| (None = fallback to TAKE_TH_RED/tm)
    TAKE_RED_MIN = 1          # minimum |inv| required to use TAKE_TH_RED / TAKE_TH_G_RED
    TAKE_RED_CAP = 0          # 1: cap sub-initiating reducing takes to |inv| - TAKE_RED_KEEP (flatten, don't flip!)
    TAKE_RED_KEEP = 0         # target residual inventory when TAKE_RED_CAP = 1 (0 = flatten to zero)
    TAKE_RED_MAXSP = 2        # max spread at which sub-initiating reducing takes may fire
    TAKE_SLIP_TH = 0.0        # |take pred| beyond this -> IOC limit one tick through the touch (0 = off)
    TAKE_COOL_US = 50_000
    TAKE_MAX_SPREAD = 2
    OPPQ_LO = 1
    COEF_T = None             # optional separate take forecast
    INTERCEPT_T = 0.0
    # ---- volatility gate (passive quotes only)
    VG_WIN_US = 2_000_000
    VG_TH = 1.5
    VG_HOLD_US = 0
    # ---- jump sniper (kept off; preserved for parity)
    SNIPE = 0
    SN_DROP = 0.3
    SN_MINQ = 50
    SN_QTY = 500
    SN_PRED = 1.0
    SN_HOLD_US = 300_000
    # ---- research only
    REC_GAP_US = 50_000

    def __init__(self):
        super().__init__()
        self.inv = 0
        self.orders = {}          # id -> [sign, price, remaining, state(0 sent,1 live,2 cancel sent), kind]
        self.unwind_id = None
        self.prev_ids = set()
        self.prev_mkt = {}        # oid -> (sign, price, qty) when V2_FEAT = 1
        self.max_id = -1
        self.last_mid = 0.0
        self.pred = 0.0
        self.b1 = 0
        self.a1 = 0
        # inserts: parallel lists with window pointers
        self.in_t = []
        self.in_s = []
        self.in_r = []
        self.in_w = []
        self.in_f = []            # 1: improving, 2: joining, 0: deeper
        self.p0 = 0
        self.p1 = 0
        self.p2 = 0
        self.sb0 = self.sa0 = 0.0
        self.nb0 = self.na0 = 0
        self.sb1 = self.sa1 = self.sb2 = self.sa2 = 0.0
        self.nb1 = self.na1 = self.nb2 = self.na2 = 0
        self.swb1 = self.swa1 = 0.0
        self.wb1_sum = self.wa1_sum = 0.0
        self.imp_b1 = self.imp_a1 = 0
        self.join_b1 = self.join_a1 = 0
        self.typ_b = self.TYP_B0
        self.typ_a = self.TYP_A0
        # explicit cancels (V2_FEAT = 1)
        self.cx_t = []
        self.cx_s = []
        self.cx_q = []
        self.cx_tc = []
        self.cp50 = 0
        self.cp200 = 0
        self.cb_v50 = self.ca_v50 = 0
        self.cb_t50 = self.ca_t50 = 0
        self.cb_v200 = self.ca_v200 = 0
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
        self.imp_ro_b = False
        self.imp_ro_s = False
        self.casc_b_until = -1
        self.casc_s_until = -1
        self.last_take = -10**18
        self.last_sn = -10**18
        self.prev_bq = 0
        self.prev_aq = 0
        self.n_take = 0
        self.n_take_red = 0
        self.n_unwind = 0
        self.n_snipe = 0
        self.rec = None
        self.rec_mid = None
        self.rec_last = -10**18

    # ------------------------------------------------------------------ public feed
    def on_order_book_change(self, snapshot, trades):
        now = snapshot.timestamp_us
        v2 = self.V2_FEAT
        b1 = a1 = 0
        bq = aq = bq2 = aq2 = 0
        dbv = dav = 0
        new = None

        if not v2:
            prev = self.prev_ids
            ids = set()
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
                    new.append((1, p, oid, o.quantity))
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
                    new.append((-1, p, oid, o.quantity))
            self.prev_ids = ids
        else:
            prev_mkt = self.prev_mkt
            curr_mkt = {}
            b_lo = 10**18
            a_hi = 0
            for o in snapshot.bids:
                if o.owner != 'market':
                    continue
                oid = o.order_id
                p = o.price
                q = o.quantity
                curr_mkt[oid] = (1, p, q)
                dbv += q
                if b1 == 0:
                    b1 = p
                if p < b_lo:
                    b_lo = p
                if p == b1:
                    bq += q
                elif p == b1 - 1:
                    bq2 += q
                if oid not in prev_mkt:
                    if new is None:
                        new = []
                    new.append((1, p, oid, q))
            for o in snapshot.asks:
                if o.owner != 'market':
                    continue
                oid = o.order_id
                p = o.price
                q = o.quantity
                curr_mkt[oid] = (-1, p, q)
                dav += q
                if a1 == 0:
                    a1 = p
                if p > a_hi:
                    a_hi = p
                if p == a1:
                    aq += q
                elif p == a1 + 1:
                    aq2 += q
                if oid not in prev_mkt:
                    if new is None:
                        new = []
                    new.append((-1, p, oid, q))
            if prev_mkt and b1 > 0 and a1 > 0:
                filled_mkt = None
                for t in trades:
                    if t.maker_owner == 'market' and t.maker_order_id:
                        if filled_mkt is None:
                            filled_mkt = {}
                        moid = t.maker_order_id
                        filled_mkt[moid] = filled_mkt.get(moid, 0) + t.quantity
                pb0 = self.b1
                pa0 = self.a1
                vis_b_lo = b1 - 19
                if b_lo < vis_b_lo:
                    vis_b_lo = b_lo
                vis_a_hi = a1 + 19
                if a_hi > vis_a_hi:
                    vis_a_hi = a_hi
                for oid, (ps, pp, pq) in prev_mkt.items():
                    if ps > 0:
                        if pp < vis_b_lo:
                            continue
                    else:
                        if pp > vis_a_hi:
                            continue
                    cm = curr_mkt.get(oid)
                    cq = cm[2] if cm is not None else 0
                    fq = filled_mkt.get(oid, 0) if filled_mkt is not None else 0
                    rem = pq - cq - fq
                    if rem > 0:
                        tc = 1 if ((ps > 0 and pb0 and pp >= pb0 - 1) or (ps < 0 and pa0 and pp <= pa0 + 1)) else 0
                        self._can(now, ps, rem, tc)
            self.prev_mkt = curr_mkt

        pm = self.last_mid
        pb1 = self.b1
        pa1 = self.a1
        if new is not None and pm:
            mx = self.max_id
            clip = self.INS_CLIP
            for s, p, oid, q in new:
                try:
                    k = int(oid)
                except ValueError:
                    k = mx + 1
                if k <= mx:
                    continue
                self.max_id = k
                r = p - pm
                r = clip if r > clip else (-clip if r < -clip else r)
                if not v2:
                    self._ins(now, s, r)
                else:
                    fl = 0
                    if s > 0 and pb1:
                        if p > pb1:
                            fl = 1
                        elif p == pb1:
                            fl = 2
                    elif s < 0 and pa1:
                        if p < pa1:
                            fl = 1
                        elif p == pa1:
                            fl = 2
                    self._ins_v2(now, s, r, log1p(q), fl)
        elif new is not None:
            for s, p, oid, q in new:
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

        if not v2:
            x = self._features(now, mid, b1, a1, bq, aq, bq2, aq2)
        else:
            x = self._features_v2(now, mid, b1, a1, bq, aq, bq2, aq2, dbv, dav)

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
            pt = pc if pt > pc else (-pc if pt < -pc else pt)
        else:
            pt = pred

        self.last_mid = mid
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
        if self.inv > self.MAX_POS or -self.inv > self.MAX_POS:
            self._unwind()
        if self.SNIPE:
            self._snipe(now, b1, a1, bq, aq, pred, pb1, pa1)

        # Family C2: defensive touch-cancel cascade guard
        cf_drop = self.CASC_FRAC
        if cf_drop > 0.0:
            if b1 == pb1 and self.prev_bq >= self.CASC_MINQ and bq <= cf_drop * self.prev_bq and pred <= self.CASC_PMAX:
                self.casc_b_until = now + self.CASC_HOLD_US
            if a1 == pa1 and self.prev_aq >= self.CASC_MINQ and aq <= cf_drop * self.prev_aq and -pred <= self.CASC_PMAX:
                self.casc_s_until = now + self.CASC_HOLD_US

        self.prev_bq = bq
        self.prev_aq = aq

        # ---- takes (with Family A3 reducing reload support)
        if self.TAKE_TH and self.unwind_id is None and spread <= self.TAKE_MAX_SPREAD \
                and now - self.last_take >= self.TAKE_COOL_US:
            tm = self.TAKE_TH if (self.TAKE_TH_G is None or not self.gated) else self.TAKE_TH_G
            th = spread * 0.5 + tm
            thb = ths = th
            tr = self.TAKE_TH_G_RED if (self.gated and self.TAKE_TH_G_RED is not None) else self.TAKE_TH_RED
            if tr is not None and spread <= self.TAKE_RED_MAXSP:
                if -self.inv >= self.TAKE_RED_MIN:
                    thb = spread * 0.5 + (tr if tr < tm else tm)
                elif self.inv >= self.TAKE_RED_MIN:
                    ths = spread * 0.5 + (tr if tr < tm else tm)
            sl = self.TAKE_SLIP_TH
            if pt > thb and aq >= self.OPPQ_LO:
                red_cap = (self.TAKE_RED_CAP and pt <= th and self.inv < 0)
                self._take(1, a1 + (1 if sl and pt > sl else 0), now, red_cap)
            elif pt < -ths and bq >= self.OPPQ_LO:
                red_cap = (self.TAKE_RED_CAP and -pt <= th and self.inv > 0)
                self._take(-1, b1 - (1 if sl and -pt > sl else 0), now, red_cap)

        # ---- passive quotes (with Family A1/A2 & Family C1/C2)
        if not self.QUOTE:
            self._cancel_quotes()
            return
        red_only = False
        if self.gated:
            if self.VG_RED:
                red_only = True
            elif self.VG_RED_PMAX is not None and self.inv != 0:
                s_inv = 1 if self.inv > 0 else -1
                if s_inv * pred <= self.VG_RED_PMAX:
                    red_only = True
                else:
                    self._cancel_quotes()
                    return
            else:
                self._cancel_quotes()
                return

        fair = mid + self.FAIR_K * pred - self.INV_SKEW * self.inv
        edge = self.EDGE1 if spread == 1 else self.EDGE2
        eb = es = edge
        if self.EDGE_RED is not None:
            pmax = self.EDGE_RED_PMAX
            if self.inv < 0 and (pmax is None or -pred <= pmax):
                eb = self.EDGE_RED
            elif self.inv > 0 and (pmax is None or pred <= pmax):
                es = self.EDGE_RED
        if red_only and self.VG_RED_EDGE is not None:
            if self.inv < 0:
                eb = self.VG_RED_EDGE
            elif self.inv > 0:
                es = self.VG_RED_EDGE

        imp_b = self.MAX_IMPROVE
        imp_s = self.MAX_IMPROVE
        if self.IMP_RED > imp_b and spread >= 2:
            if -self.inv >= self.IMP_RED_MIN and -pred <= self.IMP_RED_PMAX:
                imp_b = self.IMP_RED
            elif self.inv >= self.IMP_RED_MIN and pred <= self.IMP_RED_PMAX:
                imp_s = self.IMP_RED

        raw_b = fair - eb
        buy = floor(raw_b)
        lim_b = a1 - 1
        if b1 + imp_b < lim_b:
            lim_b = b1 + imp_b

        raw_s = fair + es
        sell = ceil(raw_s)
        lim_s = b1 + 1
        if a1 - imp_s > lim_s:
            lim_s = a1 - imp_s

        # Family C1: passive quote hysteresis around integer rounding boundaries
        hyst = self.QUOTE_HYST
        if hyst > 0.0:
            cur_b = 0
            cur_s = 0
            for o in self.orders.values():
                if o[3] != 2 and o[4] == _QUOTE:
                    if o[0] > 0 and o[1] > cur_b:
                        cur_b = o[1]
                    elif o[0] < 0 and (cur_s == 0 or o[1] < cur_s):
                        cur_s = o[1]
            if cur_b and b1 - self.MAX_DEPTH <= cur_b <= lim_b:
                if cur_b - hyst <= raw_b < cur_b + 1.0 + hyst:
                    buy = cur_b
            if cur_s and lim_s <= cur_s <= a1 + self.MAX_DEPTH:
                if cur_s - 1.0 - hyst < raw_s <= cur_s + hyst:
                    sell = cur_s

        if buy > lim_b:
            buy = lim_b
        if buy < b1 - self.MAX_DEPTH:
            buy = 0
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

        if cf_drop > 0.0:
            if now < self.casc_b_until:
                buy = 0
            if now < self.casc_s_until:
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

        self.imp_ro_b = bool(self.IMP_RED_RO and buy > b1 and self.MAX_IMPROVE == 0 and self.inv < 0)
        self.imp_ro_s = bool(self.IMP_RED_RO and sell > 0 and sell < a1 and self.MAX_IMPROVE == 0 and self.inv > 0)
        self._side(1, buy)
        self._side(-1, sell)

    # ------------------------------------------------------------------ features (v1 exact + v2 enriched)
    def _ins(self, now, s, r):
        self.in_t.append(now)
        self.in_s.append(s)
        self.in_r.append(r)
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

    def _ins_v2(self, now, s, r, w, fl):
        self.in_t.append(now)
        self.in_s.append(s)
        self.in_r.append(r)
        self.in_w.append(w)
        self.in_f.append(fl)
        a = self.TYP_ALPHA
        if s > 0:
            self.sb0 += r
            self.nb0 += 1
            self.sb1 += r
            self.sb2 += r
            self.nb1 += 1
            self.nb2 += 1
            self.swb1 += w * r
            self.wb1_sum += w
            if fl == 1:
                self.imp_b1 += 1
            elif fl == 2:
                self.join_b1 += 1
            self.typ_b += a * (r - self.typ_b)
        else:
            self.sa0 += r
            self.na0 += 1
            self.sa1 += r
            self.sa2 += r
            self.na1 += 1
            self.na2 += 1
            self.swa1 += w * r
            self.wa1_sum += w
            if fl == 1:
                self.imp_a1 += 1
            elif fl == 2:
                self.join_a1 += 1
            self.typ_a += a * (r - self.typ_a)

    def _can(self, now, s, q, tc):
        self.cx_t.append(now)
        self.cx_s.append(s)
        self.cx_q.append(q)
        self.cx_tc.append(tc)
        if s > 0:
            self.cb_v50 += q
            self.cb_v200 += q
            if tc:
                self.cb_t50 += q
        else:
            self.ca_v50 += q
            self.ca_v200 += q
            if tc:
                self.ca_t50 += q

    def _flow_and_lags(self, now, mid):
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
        return f100, f1s, lags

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
        if j > 20000:
            del in_t[:j]
            del in_s[:j]
            del in_r[:j]
            self.p1 -= j
            self.p2 = 0
        tb = self.typ_b
        ta = self.typ_a
        pr = self.INS_PRIOR
        if pr == 0.0:
            ib1 = self.sb1 / self.nb1 - tb if self.nb1 > 0 else 0.0
            ia1 = self.sa1 / self.na1 - ta if self.na1 > 0 else 0.0
            ib2 = self.sb2 / self.nb2 - tb if self.nb2 > 0 else 0.0
            ia2 = self.sa2 / self.na2 - ta if self.na2 > 0 else 0.0
        else:
            ib1 = (self.sb1 - self.nb1 * tb) / (self.nb1 + pr) if self.nb1 > 0 else 0.0
            ia1 = (self.sa1 - self.na1 * ta) / (self.na1 + pr) if self.na1 > 0 else 0.0
            ib2 = (self.sb2 - self.nb2 * tb) / (self.nb2 + pr) if self.nb2 > 0 else 0.0
            ia2 = (self.sa2 - self.na2 * ta) / (self.na2 + pr) if self.na2 > 0 else 0.0
        icnt = tanh((self.nb1 - self.na1) * 0.2)
        f100, f1s, lags = self._flow_and_lags(now, mid)
        spread = a1 - b1
        qi = (bq - aq) / (bq + aq)
        qi2 = (bq2 - aq2) / (bq2 + aq2 + 1)
        sq = 1.0 if qi > 0 else (-1.0 if qi < 0 else 0.0)
        return (ib1, ia1, ib2, ia2, icnt, qi, qi2, qi * spread, tanh(f100 / 300.0), tanh(f1s / 1000.0),
                lags[0], lags[1], lags[2], sq if spread % 2 == 1 else 0.0, 1.0 if spread > 1 else 0.0)

    def _features_v2(self, now, mid, b1, a1, bq, aq, bq2, aq2, dbv, dav):
        in_t = self.in_t
        in_s = self.in_s
        in_r = self.in_r
        in_w = self.in_w
        in_f = self.in_f
        n = len(in_t)
        cut0 = now - self.INS_W0
        i0 = self.p0
        while i0 < n and in_t[i0] <= cut0:
            if in_s[i0] > 0:
                self.sb0 -= in_r[i0]
                self.nb0 -= 1
            else:
                self.sa0 -= in_r[i0]
                self.na0 -= 1
            i0 += 1
        self.p0 = i0

        cut1 = now - self.INS_W1
        i1 = self.p1
        while i1 < n and in_t[i1] <= cut1:
            r = in_r[i1]
            w = in_w[i1]
            fl = in_f[i1]
            if in_s[i1] > 0:
                self.sb1 -= r
                self.nb1 -= 1
                self.swb1 -= w * r
                self.wb1_sum -= w
                if fl == 1:
                    self.imp_b1 -= 1
                elif fl == 2:
                    self.join_b1 -= 1
            else:
                self.sa1 -= r
                self.na1 -= 1
                self.swa1 -= w * r
                self.wa1_sum -= w
                if fl == 1:
                    self.imp_a1 -= 1
                elif fl == 2:
                    self.join_a1 -= 1
            i1 += 1
        self.p1 = i1

        cut2 = now - self.INS_W2
        j = self.p2
        while j < n and in_t[j] <= cut2:
            if in_s[j] > 0:
                self.sb2 -= in_r[j]
                self.nb2 -= 1
            else:
                self.sa2 -= in_r[j]
                self.na2 -= 1
            j += 1
        self.p2 = j
        if j > 20000:
            del in_t[:j]
            del in_s[:j]
            del in_r[:j]
            del in_w[:j]
            del in_f[:j]
            self.p0 -= j
            self.p1 -= j
            self.p2 = 0

        # cancel windows 50 ms, 200 ms
        cx_t = self.cx_t
        cx_s = self.cx_s
        cx_q = self.cx_q
        cx_tc = self.cx_tc
        nc = len(cx_t)
        ccut50 = now - 50_000
        ci = self.cp50
        while ci < nc and cx_t[ci] <= ccut50:
            q = cx_q[ci]
            if cx_s[ci] > 0:
                self.cb_v50 -= q
                if cx_tc[ci]:
                    self.cb_t50 -= q
            else:
                self.ca_v50 -= q
                if cx_tc[ci]:
                    self.ca_t50 -= q
            ci += 1
        self.cp50 = ci

        ccut200 = now - 200_000
        cj = self.cp200
        while cj < nc and cx_t[cj] <= ccut200:
            q = cx_q[cj]
            if cx_s[cj] > 0:
                self.cb_v200 -= q
            else:
                self.ca_v200 -= q
            cj += 1
        self.cp200 = cj
        if cj > 20000:
            del cx_t[:cj]
            del cx_s[:cj]
            del cx_q[:cj]
            del cx_tc[:cj]
            self.cp50 -= cj
            self.cp200 = 0

        tb = self.typ_b
        ta = self.typ_a
        pr = self.INS_PRIOR
        wpr = self.INS_WPRIOR
        ib0 = (self.sb0 - self.nb0 * tb) / (self.nb0 + pr) if self.nb0 > 0 else 0.0
        ia0 = (self.sa0 - self.na0 * ta) / (self.na0 + pr) if self.na0 > 0 else 0.0
        ib1 = (self.sb1 - self.nb1 * tb) / (self.nb1 + pr) if self.nb1 > 0 else 0.0
        ia1 = (self.sa1 - self.na1 * ta) / (self.na1 + pr) if self.na1 > 0 else 0.0
        ib2 = (self.sb2 - self.nb2 * tb) / (self.nb2 + pr) if self.nb2 > 0 else 0.0
        ia2 = (self.sa2 - self.na2 * ta) / (self.na2 + pr) if self.na2 > 0 else 0.0
        wb1 = (self.swb1 - self.wb1_sum * tb) / (self.wb1_sum + wpr) if self.nb1 > 0 else 0.0
        wa1 = (self.swa1 - self.wa1_sum * ta) / (self.wa1_sum + wpr) if self.na1 > 0 else 0.0
        icnt = tanh((self.nb1 - self.na1) * 0.2)
        imp1 = tanh((self.imp_b1 - self.imp_a1) * 0.5)
        join1 = tanh((self.join_b1 - self.join_a1) * 0.25)
        cxv50 = tanh((self.ca_v50 - self.cb_v50) / 400.0)
        cxt50 = tanh((self.ca_t50 - self.cb_t50) / 250.0)
        cxv200 = tanh((self.ca_v200 - self.cb_v200) / 800.0)
        dimb = (dbv - dav) / (dbv + dav + 1.0)

        f100, f1s, lags = self._flow_and_lags(now, mid)
        spread = a1 - b1
        qi = (bq - aq) / (bq + aq)
        qi2 = (bq2 - aq2) / (bq2 + aq2 + 1)
        sq = 1.0 if qi > 0 else (-1.0 if qi < 0 else 0.0)
        return (ib1, ia1, ib2, ia2, icnt, qi, qi2, qi * spread, tanh(f100 / 300.0), tanh(f1s / 1000.0),
                lags[0], lags[1], lags[2], sq if spread % 2 == 1 else 0.0, 1.0 if spread > 1 else 0.0,
                ib0, ia0, wb1, wa1, imp1, join1, cxv50, cxt50, cxv200, dimb)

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
        imp_ro = self.imp_ro_b if sign > 0 else self.imp_ro_s
        if self.ro or imp_ro:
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

    def _take(self, sign, price, now, red_cap=False):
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
        if red_cap:
            qty = -sign * self.inv - self.TAKE_RED_KEEP - expo
        else:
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
        if red_cap:
            self.n_take_red += 1

    def _snipe(self, now, b1, a1, bq, aq, pred, pb1, pa1):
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
        return {'takes': self.n_take, 'takes_red': self.n_take_red, 'unwinds': self.n_unwind,
                'snipes': self.n_snipe, 'inv': self.inv, 'open': len(self.orders),
                'typ_b': round(self.typ_b, 3), 'typ_a': round(self.typ_a, 3)}
