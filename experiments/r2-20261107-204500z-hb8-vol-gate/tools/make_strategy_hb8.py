"""Build hb8_vol.py = unchanged HB8 + the same volatility-regime controls as hb5_vol.py (all off -> HB8).

Derived from r2-20261107-202500z-hb5-vol-extension/tools/make_strategy.py; only HB8-specific anchors differ.
usage: make_strategy_hb8.py <strategies/hybrid_mm_hb8.py> <out hb8_vol.py>
Every edit is an exact, asserted replacement; `_features` and FEATS are untouched (HB25 fit-adapter contract).
"""
import hashlib
import sys

src_path, out_path = sys.argv[1:3]
src = open(src_path).read()
assert hashlib.sha256(src.encode()).hexdigest().startswith('e1cfb6f5'), 'unexpected HB8 source'


def rep(old, new):
    global src
    assert src.count(old) == 1, old
    src = src.replace(old, new)


rep('from math import ceil, floor, log1p, tanh, exp\n', 'from math import ceil, floor, log1p, sqrt, tanh, exp\n')
rep("    FAIR_KF = 0.0             # fair += FAIR_KF * fast\n", """    FAIR_KF = 0.0             # fair += FAIR_KF * fast
    # ---- R2 volatility regime controls (all 0/False -> HB5-R2 unchanged) ----
    VG_WIN_US = 30_000_000    # trailing window of the realized-variance estimate (us)
    VG_TH = 0.0               # gate when sqrt(sum dmid^2 / window_s) exceeds this (ticks/sqrt(s)); 0 = off
    VG_JUMP = 0.0             # gate when one update moves the mid by >= this many ticks; 0 = off
    VG_HOLD_US = 0            # keep the gate on this long after the last trigger
    VG_CAP = 0                # per-side inventory limit while gated (0 = reduce-only passive)
    VG_PULL_ALL = False       # while gated: no passive quotes at all
    VG_NOTAKE = False         # while gated: no forecast IOC takes
    VG_FLAT = False           # while gated: IOC at the touch for inventory above VG_CAP
    VG_FLAT_MIN = 5           # ... only when the excess is at least this many lots
    VG_FLAT_COOL_US = 200_000  # ... and at most once per this interval
    VS_REF = 0.0              # continuous: per-side limit *= min(1, VS_REF / vol); 0 = off
    VE_K = 0.0                # continuous: edges += VE_K * max(0, vol - VE_REF); 0 = off
    VE_REF = 2.0
""")
rep("        self.cal_r = 1.0\n\n", """        self.cal_r = 1.0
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

""")
rep("            self._calib(now, mid, spread, pred)\n", """            self._calib(now, mid, spread, pred)
        if self.VG_TH or self.VG_JUMP or self.VS_REF or self.VE_K:
            self._vol(now, mid)
""")
rep("        ub = us = 0.0\n", """        if self.VE_K:
            x = self.VE_K * (self.vol - self.VE_REF)
            if x > 0:
                eb += x
                es += x
        ub = us = 0.0
""")
rep("        self.lim = (lb, ls)\n        self.b1 = b1\n", """        if self.VS_REF and self.vol > self.VS_REF:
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
""")
rep("            self._unwind()\n        if self.TAKE_SLOW_TH", """            self._unwind()
        if gated and self.VG_FLAT:
            self._flat(now)
        if self.TAKE_SLOW_TH""")
rep("        if active_th and self.unwind_id is None and now - self.last_take_us >= self.TAKE_COOLDOWN_US \\\n",
    "        if active_th and not (gated and self.VG_NOTAKE) and self.unwind_id is None \\\n"
    "                and now - self.last_take_us >= self.TAKE_COOLDOWN_US \\\n")
rep("    def _best(self, sign):\n", """    def _vol(self, now, mid):
        \"\"\"Causal realized variance of market-mid changes over the trailing window; sets gate trigger.\"\"\"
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
        \"\"\"While gated: IOC at the touch for inventory above the gated limit.\"\"\"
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
""")
rep("'open_orders': len(self.orders), 'inventory': self.inv, 'cal_r': round(self.cal_r, 3)}",
    "'open_orders': len(self.orders), 'inventory': self.inv, 'cal_r': round(self.cal_r, 3),\n"
    "                'gate_activations': self.n_vg, 'flattens': self.n_flat}")
src = ('# HB8 volatility extension (r2-20261107-204500z-hb8-vol-gate): unchanged HB8 + causal realized-volatility /\n'
       '# jump gate and continuous volatility scaling (same controls as hb5_vol.py). All controls off = HB8.\n' + src)
open(out_path, 'w').write(src)
print(hashlib.sha256(src.encode()).hexdigest())
