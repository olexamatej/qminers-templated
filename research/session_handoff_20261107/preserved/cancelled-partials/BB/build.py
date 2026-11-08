from pathlib import Path
O=Path('/tmp/push1m/BB')
s=(O/'hb8_frozen.py').read_text()
s=s.replace('class HybridTakeReplace(BaseStrategy):','''class HybridTakeReplace(BaseStrategy):
    BB_MODE = 0              # 0: exact HB8; 1: tail gate; 2: skipped-touch value; 3: global slope
    BB_RECORD = False
    BB_FULL_QUEUE = True
    BB_GATE_LO = 0.75
    BB_GATE_HI = 0.9
    BB_TAU_US = 60_000_000
    BB_WARM_US = 60_000_000
    BB_VALUE_LO = 0.0
    BB_VALUE_HI = 0.1
    BB_SAMPLE_US = 100_000
    BB_HORIZON_US = 1_000_000
    BB_PRIOR_VALUE = -0.1
    BB_MIN_OBS = 100
    BB_DISABLE_TAKE = True
''')
s=s.replace('        self.transfer_pending = []','''        self.bb_records = []
        self.bb_last_record = -10**18
        self.bb_first = -1
        self.bb_prev = -1
        self.bb_gain = 1.0
        self.bb_gain_us = 0.0
        self.bb_elapsed_us = 0
        self.bb_min_gain = 1.0
        self.bb_metric = 1.0
        self.bb_q = []
        self.bb_i = 0
        self.bb_next_sample = 0
        self.bb_value = self.BB_PRIOR_VALUE
        self.bb_value_n = 0
        self.bb_value_t = -1
        self.transfer_pending = []''')
s=s.replace('        fair = mid\n','''        if self.BB_MODE:
            self._bb_update(now, mid)
        fair = mid
''',1)
s=s.replace('        if fk:\n            fair += fk * pred','''        bb_base_fair = fair
        if fk:
            fair += fk * pred''')
s=s.replace('        buy = min(a1 - 1, b1 + self.MAX_IMPROVE, floor(fair + ub - eb))','''        if self.BB_MODE:
            if self.BB_MODE == 2 and spread == 1 and now >= self.bb_next_sample:
                hb_buy = floor(fair + ub - eb)
                hb_sell = ceil(fair - us + es)
                if hb_buy < b1 and floor(bb_base_fair - 0.2) >= b1:
                    self.bb_q.append((now + self.BB_HORIZON_US, 1, b1))
                if hb_sell > a1 and ceil(bb_base_fair + 0.2) <= a1:
                    self.bb_q.append((now + self.BB_HORIZON_US, -1, a1))
                self.bb_next_sample = now + self.BB_SAMPLE_US
            g = self.bb_gain
            fair = bb_base_fair + g * (fair - bb_base_fair)
            ub *= g
            us *= g
            if self.BB_FULL_QUEUE:
                qe = 0.2 if spread == 1 else 0.6
                eb = qe + g * (eb - qe)
                es = qe + g * (es - qe)
        buy = min(a1 - 1, b1 + self.MAX_IMPROVE, floor(fair + ub - eb))''')
s=s.replace('        mp = self.MAX_POS','''        if self.BB_RECORD and now - self.bb_last_record >= 100_000:
            self.bb_records.append((now, b1, a1, bq, aq, nb, na, pred, qi, self.inv,
                                    buy, sell, self.cal_r, self.expert_weight,
                                    self.bb_gain, self.bb_metric, self.bb_value, self.bb_value_n))
            self.bb_last_record = now
        mp = self.MAX_POS''',1)
s=s.replace('        if active_th and self.unwind_id is None','''        if self.BB_MODE and self.BB_DISABLE_TAKE and self.bb_gain < 0.999:
            active_th = 0.0
        if active_th and self.unwind_id is None''')
s=s.replace('    def _best(self, sign):','''    def _bb_update(self, now, mid):
        if self.bb_first < 0:
            self.bb_first = now
        dt = max(0, now - self.bb_prev) if self.bb_prev >= 0 else 0
        self.bb_prev = now
        if self.BB_MODE == 2:
            q = self.bb_q
            i = self.bb_i
            while i < len(q) and q[i][0] < now:
                due, side, price = q[i]
                value = side * (mid - price)
                # Every sampled decision receives equal weight; the horizon is always mature.
                alpha = min(1.0, self.BB_SAMPLE_US / max(1, self.BB_TAU_US))
                self.bb_value += alpha * (value - self.bb_value)
                self.bb_value_n += 1
                i += 1
            if i > 1024:
                del q[:i]
                i = 0
            self.bb_i = i
            self.bb_metric = self.bb_value
            gain = max(0.0, min(1.0, (self.BB_VALUE_HI - self.bb_value) / max(0.000001, self.BB_VALUE_HI - self.BB_VALUE_LO)))
            if self.bb_value_n < self.BB_MIN_OBS:
                gain = 1.0
            self.bb_gain = gain
        else:
            if self.BB_MODE == 1:
                metric = self.cal_r
            else:
                metric = self.skill_xy / max(0.000001, self.skill_xx)
            alpha = 1.0 - exp(-dt / max(1, self.BB_TAU_US))
            self.bb_metric += alpha * (metric - self.bb_metric)
            self.bb_gain = max(0.0, min(1.0, (self.bb_metric - self.BB_GATE_LO) / max(0.000001, self.BB_GATE_HI - self.BB_GATE_LO)))
        if now - self.bb_first < self.BB_WARM_US:
            self.bb_gain = 1.0
        self.bb_gain_us += dt * self.bb_gain
        self.bb_elapsed_us += dt
        self.bb_min_gain = min(self.bb_min_gain, self.bb_gain)

    def _best(self, sign):''')
s=s.replace("return {'expert_weight':", "return {'bb_gain': self.bb_gain, 'bb_min_gain': self.bb_min_gain, 'bb_mean_gain': self.bb_gain_us / max(1, self.bb_elapsed_us), 'bb_metric': self.bb_metric, 'bb_value': self.bb_value, 'bb_value_n': self.bb_value_n, 'expert_weight':")
(O/'bb01.py').write_text(s)
