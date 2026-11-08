from pathlib import Path
import json
p=Path('sprint/lane2')
base=Path('sprint/strats/r2regime.py').read_text()
methods='''    def _fv_insert(self, now, sign, offset):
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

'''
init='''        self.fv_maxid = -1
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
'''
base=base.replace('    MAX_POS = 100','    FV_MODE = 0  # 0 off, 1 volatile takes, 3 volatile takes plus passive skew/pull\n    FV_WEIGHT = 1.0\n    FV_FILTER = False\n    FV_COEF = (0.0, 0.0, 0.0, 0.0)\n    MAX_POS = 100',1)
base=base.replace('        self.inv = 0',init+'        self.inv = 0',1)
base=base.replace('    # ----------------------------------------------------------------- features',methods+'    # ----------------------------------------------------------------- features',1)
base=base.replace('        now = snapshot.timestamp_us\n        b1 = 0','        now = snapshot.timestamp_us\n        if self.FV_MODE:\n            self._fv_update(snapshot)\n        b1 = 0',1)
base=base.replace('        fk = self.FAIR_K','        if self.FV_MODE & 2:\n            pred += self.fv_signal\n        fk = self.FAIR_K',1)
base=base.replace('        t_pred = pred','        t_pred = pred - self.fv_signal if self.FV_MODE & 2 else pred',1)
base=base.replace('        if t_th and not (gated','        if gated and self.FV_MODE & 1:\n            t_pred += self.fv_signal\n        if t_th and not (gated',1)
base='# Lane 2: Dominik Huml / gpt-6.1-sol / high. R3 prefix-only fit.\n'+base
(p/'r2regime_fv.py').write_text(base)
grid=[{'cfg':f'{mode}-w{weight:g}-f{int(filt)}','mode':mode,'weight':weight,'filter':filt} for mode in ('take','both') for weight in (0.5,1.0) for filt in (False,True)]
(p/'grid.json').write_text(json.dumps({'attribution':{'member':'Dominik Huml','model':'gpt-6.1-sol','effort':'high'},'fit_end_s':1350,'label_horizon_s':1,'label_activation_s':0.005,'acceptance':'delta H1 > 0 and delta H2 > 0 and penalty <= baseline','grid':grid},indent=2))
print('fixed grid:', [x['cfg'] for x in grid])
