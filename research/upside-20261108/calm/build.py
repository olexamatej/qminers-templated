from pathlib import Path
import json,hashlib,datetime
D=Path('/tmp/r4-upside-calm-20261108')
s=(D/'baseline.py').read_text()
def patch(s,old,new):
 assert s.count(old)==1,old
 return s.replace(old,new)
close=patch(s,'        self._side(1, buy, b1)\n        self._side(-1, sell, a1)', '''        close_buy = close_sell = None
        if not gated and spread >= 2:
            if self.inv < 0 and pred >= -self.PULL_TH:
                closing = min(a1 - 1, b1 + 1, floor(fair))
                if closing > buy:
                    buy, close_buy = closing, -self.inv
            elif self.inv > 0 and pred <= self.PULL_TH:
                closing = max(b1 + 1, a1 - 1, ceil(fair))
                if not sell or closing < sell:
                    sell, close_sell = closing, self.inv
        self._side(1, buy, b1, close_buy)
        self._side(-1, sell, a1, close_sell)''')
close=patch(close,'    def _side(self, sign, target, touch):','    def _side(self, sign, target, touch, closing_cap=None):')
close=patch(close,'        qty = self.ORDER_SIZE if self.ORDER_SIZE < cap else cap', '''        if closing_cap is not None:
            pending = sum(o[2] for o in self.orders.values() if o[0] == sign)
            cap = min(cap, closing_cap - pending)
        qty = self.ORDER_SIZE if self.ORDER_SIZE < cap else cap''')
recovery=patch(s,'            buy = sell = 0\n        else:\n            self.vg_on = False', '''            if spread == 1 and now - self.last_chg_us >= 200_000:
                if pred > 0.0:
                    lb = self.MAX_POS
                    sell = 0
                elif pred < 0.0:
                    ls = self.MAX_POS
                    buy = 0
                else:
                    buy = sell = 0
            else:
                buy = sell = 0
        else:
            self.vg_on = False''')
calibration=patch(s,'        self._calib(now, mid, spread, pred)', '        self._calib(now, mid, spread, pred + self.CT_FV * self.fv_signal)')
for name,source in [('closing',close),('recovery',recovery),('aligned_calibration',calibration)]:
 compile(source,name,'exec')
 path=D/f'{name}.py'
 if path.exists():
  assert path.read_text()==source, 'Generated source differs from frozen measured source: '+name
 else:
  path.write_text(source)
 print(name,hashlib.sha256(source.encode()).hexdigest())
