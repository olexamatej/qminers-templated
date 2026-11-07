"""Generate three independent standalone IFJ variants from the frozen parent."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[3]
CAM=ROOT/'research/ifjm67xx_20261107'
BASE=(CAM/'baseline.py').read_text()
IDS=json.loads((CAM/'runtime.json').read_text())['experiment_ids']

def replace(src,old,new):
    assert src.count(old)==1,(old,src.count(old))
    return src.replace(old,new,1)

def build_inventory():
    s=replace(BASE,'    MAX_POS = 100','    TARGET_K = 1.0\n    TARGET_SKEW = 0.003\n    IOC_RESERVE = 0\n    MAX_POS = 100')
    s=replace(s,'fair = mid + self.FAIR_K * pred - self.INV_SKEW * self.inv','fair = mid + self.FAIR_K * pred - self.INV_SKEW * self.inv\n        fair -= self.TARGET_SKEW * (self.inv - self.MAX_POS * tanh(self.TARGET_K * pred))')
    s=replace(s,'        lim = self.MAX_POS\n        over = sign * self.inv >= lim','        # Passive capacity only: IOC retains the original +/-100 band.\n        lim = self.MAX_POS - self.IOC_RESERVE\n        over = sign * self.inv >= lim')
    return s

def build_momentum():
    s=replace(BASE,'    MAX_POS = 100','    MOMENTUM_GAIN = 0.25\n    MOMENTUM_GATE = 0.0\n    MOMENTUM_FAST_US = 50_000\n    MAX_POS = 100')
    s=replace(s,'        self.pred = pred\n        if self.COEF_T is not None:', '''        fast_b = fast_a = 0.0
        nf_b = nf_a = 0
        i = len(self.in_t) - 1
        while i >= 0 and self.in_t[i] > now - self.MOMENTUM_FAST_US:
            if self.in_s[i] > 0:
                fast_b += self.in_r[i]
                nf_b += 1
            else:
                fast_a += self.in_r[i]
                nf_a += 1
            i -= 1
        # Require fresh observations on both sides; missing data is not reversal evidence.
        valid = nf_b > 0 and nf_a > 0
        fast = ((fast_b / nf_b - self.typ_b) + (fast_a / nf_a - self.typ_a)) * 0.5 if valid else 0.0
        slow = (x[0] + x[1]) * 0.5
        delta = fast - slow if valid else 0.0
        delta = max(-2.0, min(2.0, delta))
        self.momentum_fast = fast
        self.momentum_valid = valid
        self.momentum_slow = (x[2] + x[3]) * 0.5
        pred += self.MOMENTUM_GAIN * delta
        pred = max(-pc, min(pc, pred))
        self.pred = pred
        if self.COEF_T is not None:''')
    s=replace(s,'            if pt > thb and aq >= self.OPPQ_LO:', '            veto_buy = self.MOMENTUM_GATE and valid and fast < -self.MOMENTUM_GATE and self.momentum_slow > 0\n            veto_sell = self.MOMENTUM_GATE and valid and fast > self.MOMENTUM_GATE and self.momentum_slow < 0\n            if not veto_buy and pt > thb and aq >= self.OPPQ_LO:')
    s=replace(s,'            elif pt < -ths and bq >= self.OPPQ_LO:', '            elif not veto_sell and pt < -ths and bq >= self.OPPQ_LO:')
    s=replace(s,'        self._side(1, buy)\n        self._side(-1, sell)\n\n    # ------------------------------------------------------------------ features', '''        if self.MOMENTUM_GATE and valid:
            if fast < -self.MOMENTUM_GATE and self.momentum_slow > 0:
                buy = 0
            if fast > self.MOMENTUM_GATE and self.momentum_slow < 0:
                sell = 0
        self._side(1, buy)
        self._side(-1, sell)

    # ------------------------------------------------------------------ features''')
    return s

def build_toxicity():
    s=replace(BASE,'    MAX_POS = 100','    TOX_MODE = 1\n    TOX_MARGIN = 0.0\n    TOX_STRENGTH = 0.5\n    TOX_MIN_LABELS = 50\n    TOX_LR = 0.03\n    MAX_POS = 100')
    s=replace(s,'        self.inv = 0','''        self.tox_prev = None
        self.tox_ctx = (0.0, 0.0, 0.0, 0.0)
        self.tox_mid = 0.0
        self.tox_now = 0
        self.tox_side_x = {}
        self.tox_order_x = {}
        self.tox_pending = []
        self.tox_pi = 0
        self.tox_n = 0
        self.tox_w = [0.0, 1.0, 0.6, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
        self.tox_blocks = 0
        self.inv = 0''')
    s=replace(s,'        spread = a1 - b1\n        if self.inv >', '        self._tox_observe(now, snapshot, trades, mid, b1, a1, bq, aq, pred)\n        spread = a1 - b1\n        if self.inv >')
    # _side checks every callback, including existing resting orders; gate may cancel them.
    s=replace(s,'        orders = self.orders\n        lim = self.MAX_POS', '''        if self.TOX_MODE and target:
            x = self._tox_features(sign, target)
            self.tox_side_x[sign] = x
            capture = x[1]
            rule = capture + 0.6 * x[2] + self.TOX_STRENGTH * (0.5*x[3] + 0.5*x[4] + 0.25*x[5] + 0.25*x[6])
            estimate = rule
            if self.TOX_MODE == 2 and self.tox_n >= self.TOX_MIN_LABELS:
                estimate = sum(w*v for w,v in zip(self.tox_w, x))
            if estimate < self.TOX_MARGIN:
                self.tox_blocks += 1
                target = 0
        orders = self.orders
        lim = self.MAX_POS''')
    s=replace(s,'        orders[oid] = [sign, target, need, 0, _QUOTE]', '        orders[oid] = [sign, target, need, 0, _QUOTE]\n        if self.TOX_MODE:\n            self.tox_order_x[oid] = (self.tox_now, self.tox_side_x.get(sign))')
    s=replace(s,'        if st is _PART or st is _FILLED:\n            self.inv +=', '''        if st is _PART or st is _FILLED:
            if self.TOX_MODE and o[4] == _QUOTE:
                x = self.tox_side_x.get(o[0])
                if x is not None:
                    # Context uses the last public state; the fill price is observed privately.
                    x = list(x)
                    x[1] = o[0] * (self.tox_mid - event.fill_price)
                    self.tox_pending.append((event.timestamp_us + 1_000_000, o[0], event.fill_price, tuple(x)))
            self.inv +=''')
    s=replace(s,'        elif st is _CANCELED:\n            del self.orders[oid]', '        elif st is _CANCELED:\n            self.tox_order_x.pop(oid, None)\n            del self.orders[oid]')
    s=replace(s,'            if st is _FILLED:\n                del self.orders[oid]', '            if st is _FILLED:\n                self.tox_order_x.pop(oid, None)\n                del self.orders[oid]')
    s=replace(s,'            if o[3] != 1:\n                del self.orders[oid]', '            if o[3] != 1:\n                self.tox_order_x.pop(oid, None)\n                del self.orders[oid]')
    methods='''
    def _tox_observe(self, now, snapshot, trades, mid, bid, ask, bq, aq, pred):
        if not self.TOX_MODE:
            return
        prev = self.tox_prev
        flow = sum((t.quantity if t.book_side == 'ask' else -t.quantity) for t in trades if t.taker_owner == 'market')
        ofi = cancel = velocity = 0.0
        if prev is not None:
            pb, pa, pqb, pqa, pm, pt = prev
            db = bq-pqb if bid == pb else (bq if bid > pb else -pqb)
            da = aq-pqa if ask == pa else (aq if ask < pa else -pqa)
            ofi = tanh((db-da)/300.0)
            cancel = tanh((max(0.0,-da)-max(0.0,-db)+flow)/300.0)
            velocity = tanh((mid-pm)*min(1.0,50_000.0/max(1,now-pt)))
        self.tox_prev = (bid, ask, bq, aq, mid, now)
        # Short causal EMA avoids reacting to a single disappearing order.
        old = self.tox_ctx
        self.tox_ctx = tuple(0.8*a+0.2*b for a,b in zip(old,(tanh(flow/300.0),ofi,cancel,velocity)))
        self.tox_mid = mid
        self.tox_now = now
        self.tox_queue = {}
        for book, sign, touch, total in ((snapshot.bids,1,bid,bq),(snapshot.asks,-1,ask,aq)):
            ahead = 0
            found = False
            for o in book:
                if o.price != touch:
                    break
                if o.owner == 'market':
                    ahead += o.quantity
                elif o.order_id in self.tox_order_x:
                    born = self.tox_order_x[o.order_id][0]
                    self.tox_queue[sign] = (min(1.0,ahead/max(1,total)),min(1.0,(now-born)/1_000_000.0))
                    found = True
                    break
            if not found:
                self.tox_queue[sign] = (1.0,0.0)
        i = self.tox_pi
        while i < len(self.tox_pending) and self.tox_pending[i][0] <= now:
            due, sign, price, x = self.tox_pending[i]
            y = max(-10.0,min(10.0,sign*(mid-price)))
            yhat = sum(w*v for w,v in zip(self.tox_w,x))
            err = max(-5.0,min(5.0,y-yhat))
            rate = self.TOX_LR/(1.0+sum(v*v for v in x))
            for j in range(len(x)):
                self.tox_w[j] += rate*err*x[j]
            self.tox_n += 1
            i += 1
        self.tox_pi = i
        if i > 4096:
            del self.tox_pending[:i]
            self.tox_pi = 0

    def _tox_features(self, sign, target):
        flow,ofi,cancel,velocity = self.tox_ctx
        queue,age = self.tox_queue.get(sign,(1.0,0.0))
        return (1.0,sign*(self.tox_mid-target),max(-3.0,min(3.0,sign*self.pred)),
                sign*flow,sign*ofi,sign*cancel,sign*velocity,queue,age,min(3.0,self.vol))
'''
    return s+methods

if __name__=='__main__':
    for code,fn in [('6701',build_inventory),('6702',build_toxicity),('6703',build_momentum)]:
        s=fn()
        s=s.replace('class InsertFairMM(BaseStrategy):',f'class IFJm{code}(BaseStrategy):')
        target=ROOT/'experiments'/IDS[code]/'strategy.py';target.write_text(s)
        compile(s,str(target),'exec')
        print(code,len(s))
