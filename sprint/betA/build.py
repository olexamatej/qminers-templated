from pathlib import Path
import json
p=Path('sprint/betA')
base=Path('sprint/lane2/both-w0.5-f1.py').read_text()
init='''        self.r3_maxid = -1
        self.r3_b = self.r3_a = 0
        self.r3_prev = {}
        self.r3_last_insert = {}
        self.r3_events = []
        self.r3_ep = [0, 0, 0]
        self.r3_sums = [[0.0] * 4 for _ in range(3)]
        self.r3_mt = []
        self.r3_mv = []
        self.r3_mp = [0, 0, 0]
        self.r3_rv = []
        self.r3_ri = 0
        self.r3_var = 0.0
        self.r3_x = [0.0] * 17
        self.r3_signal = 0.0
'''
methods='''    def _r3_update(self, snapshot, trades):
        now = snapshot.timestamp_us
        current = {}
        new = []
        b = a = 0
        for sign, book in ((1, snapshot.bids), (-1, snapshot.asks)):
            for o in book:
                if o.owner != 'market':
                    continue
                if sign > 0 and not b:
                    b = o.price
                elif sign < 0 and not a:
                    a = o.price
                k = int(o.order_id)
                current[k] = (sign, o.price, o.quantity)
                if k > self.r3_maxid:
                    new.append((k, sign, o.price, o.quantity))
        deep = ladder = cancel = flow = 0.0
        new.sort()
        for k, sign, price, quantity in new:
            self.r3_maxid = k
            if not self.r3_b or not self.r3_a or quantity >= 1000:
                continue
            dist = self.r3_b - price if sign > 0 else price - self.r3_a
            if dist >= 8:
                deep -= sign * min(20.0, dist)
            if 2 <= dist <= 7:
                prior = self.r3_last_insert.get(sign)
                if prior is not None and now - prior[0] == 2000:
                    ladder += sign
                self.r3_last_insert[sign] = (now, price)
        filled = {}
        for t in trades:
            if t.taker_owner == 'market':
                flow += t.quantity if t.book_side == 'ask' else -t.quantity
                # Match disappearance of visible market maker orders against fills.
                if t.maker_owner == 'market':
                    k = int(t.maker_order_id)
                    filled[k] = filled.get(k, 0) + t.quantity
        for k, (sign, price, quantity) in self.r3_prev.items():
            if quantity >= 1000:
                continue
            remain = current[k][2] if k in current else 0
            removed = max(0, quantity - remain - filled.get(k, 0))
            # Orders crossing the 20-tick visibility boundary are not cancels.
            if removed and b and a and (price >= b - 19 if sign > 0 else price <= a + 19):
                cancel -= sign * min(100, removed)
        self.r3_prev = current
        self.r3_b, self.r3_a = b, a
        if deep or ladder or cancel or flow:
            self.r3_events.append((now, deep, ladder, cancel, flow))
            for sums in self.r3_sums:
                for j, value in enumerate((deep, ladder, cancel, flow)):
                    sums[j] += value
        for w, window in enumerate((100000, 500000, 1000000)):
            i = self.r3_ep[w]
            while i < len(self.r3_events) and self.r3_events[i][0] <= now - window:
                e = self.r3_events[i]
                for j in range(4):
                    self.r3_sums[w][j] -= e[j + 1]
                i += 1
            self.r3_ep[w] = i
        cut = self.r3_ep[2]
        if cut > 2000:
            del self.r3_events[:cut]
            self.r3_ep = [i - cut for i in self.r3_ep]
        if not b or not a or a <= b:
            return
        mid = (b + a) * 0.5
        if not self.r3_mt or mid != self.r3_mv[-1]:
            if self.r3_mt:
                d = mid - self.r3_mv[-1]
                self.r3_rv.append((now, d * d))
                self.r3_var += d * d
            self.r3_mt.append(now)
            self.r3_mv.append(mid)
        i = self.r3_ri
        while i < len(self.r3_rv) and self.r3_rv[i][0] <= now - 10000000:
            self.r3_var -= self.r3_rv[i][1]
            i += 1
        self.r3_ri = i
        if i > 2000:
            del self.r3_rv[:i]
            self.r3_ri = 0
        mom = []
        for w, window in enumerate((1000000, 5000000, 10000000)):
            i = self.r3_mp[w]
            while i + 1 < len(self.r3_mt) and self.r3_mt[i + 1] <= now - window:
                i += 1
            self.r3_mp[w] = i
            mom.append(max(-30.0, min(30.0, mid - self.r3_mv[i])))
        cut = self.r3_mp[2]
        if cut > 2000:
            del self.r3_mt[:cut]
            del self.r3_mv[:cut]
            self.r3_mp = [i - cut for i in self.r3_mp]
        hot = min(2.0, sqrt(max(0.0, self.r3_var) / 10.0) / 3.0)
        s = self.r3_sums
        self.r3_x = mom + [max(-30.0, min(30.0, s[w][0])) for w in range(3)] + \\
            [tanh(s[w][1] / 3.0) for w in (0, 1)] + \\
            [tanh(s[w][2] / 1000.0) for w in (0, 2)] + \\
            [tanh(s[2][3] / 1000.0)] + [v * hot for v in mom] + \\
            [max(-30.0, min(30.0, s[w][0])) * hot for w in range(3)]
        self.r3_signal = max(-6.0, min(6.0, sum(c * x for c, x in zip(self.R3_COEF, self.r3_x)))) * self.R3_WEIGHT

'''
base=base.replace('    FV_MODE = 3','    R3_ENABLED = False\n    R3_WEIGHT = 1.0\n    R3_COEF = (0.0,) * 17\n    FV_MODE = 3',1)
base=base.replace('        self.inv = 0',init+'        self.inv = 0',1)
base=base.replace('    def _fv_insert(',methods+'    def _fv_insert(',1)
base=base.replace('        if self.FV_MODE:\n            self._fv_update(snapshot)','        if self.R3_ENABLED:\n            self._r3_update(snapshot, trades)\n        if self.FV_MODE:\n            self._fv_update(snapshot)',1)
base=base.replace('        cpred = pred','        if self.R3_ENABLED:\n            pred += self.r3_signal\n        cpred = pred',1)
base='# betA: Dominik Huml · gpt-6.1-sol · high. C003 plus prefix-fitted residual.\n'+base
(p/'strategy_base.py').write_text(base)
names=['mom1','mom5','mom10','deep100','deep500','deep1s','ladder100','ladder500','cancel100','cancel1s','flow1s','mom1_hot','mom5_hot','mom10_hot','deep100_hot','deep500_hot','deep1s_hot']
(p/'features.json').write_text(json.dumps(names))
print('built',len(base),'bytes')
