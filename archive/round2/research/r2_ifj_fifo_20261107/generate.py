"""Generate the preregistered bounded FIFO family from exact IFJ submission bytes."""
import hashlib
import itertools
import json
from pathlib import Path

ROOT=Path('experiments/r2-20261107-214000z-ifj-fifo')
parent=(ROOT/'variants/baseline.py').read_text()
assert hashlib.sha256(parent.encode()).hexdigest()=='e5e5fe0247820c6b0b024f9adc86bbb18ed76bf516287ef3b1188d7001ef058b'
source=parent.replace('    # ---- risk / sizing','    FIFO_ON = 0\n    FIFO_Q = 25\n    FIFO_PRED = 0.0\n    FIFO_GRACE_US = 100_000\n    # ---- risk / sizing',1)
source=source.replace('        self.pred = 0.0','        self.pred = 0.0\n        self.fifo_visible = {}\n        self.fifo_since = {}\n        self.fifo_now = 0',1)
source=source.replace('        now = snapshot.timestamp_us','''        now = snapshot.timestamp_us
        if self.FIFO_ON:
            self.fifo_now = now
            visible = {}
            for book in (snapshot.bids, snapshot.asks):
                price = 0
                ahead = 0
                for view in book:
                    if view.price != price:
                        price = view.price
                        ahead = 0
                    if view.owner == 'user':
                        visible[view.order_id] = (price, view.quantity, ahead)
                    ahead += view.quantity
            self.fifo_visible = visible
            self.fifo_since = {oid: born for oid, born in self.fifo_since.items() if oid in self.orders}''',1)
marker='    def _side(self, sign, target):\n'
helper='''    def _fifo_keep(self, sign, target):
        same = [(oid, o) for oid, o in self.orders.items() if o[0] == sign]
        if len(same) != 1:
            return False
        oid, o = same[0]
        if sign * (target - o[1]) != 1:
            self.fifo_since.pop(oid, None)
            return False
        if not target or self.gated or self.ro or self.unwind_id is not None or not self.QUOTE:
            return False
        if o[3] != 1 or o[4] != _QUOTE or o[2] <= 0:
            return False
        if sign * self.inv >= self.MAX_POS or o[2] > self.MAX_POS + self.CAP_EXTRA - sign * self.inv:
            return False
        touch = self.b1 if sign > 0 else self.a1
        if sign * (touch - o[1]) > self.MAX_DEPTH or sign * (touch - o[1]) < -self.MAX_IMPROVE:
            return False
        if sign * self.pred < self.FIFO_PRED:
            return False
        seen = self.fifo_visible.get(oid)
        if seen is None or seen[0] != o[1] or seen[1] != o[2] or seen[2] > self.FIFO_Q:
            return False
        born = self.fifo_since.get(oid)
        if born is None:
            born = self.fifo_now
            self.fifo_since[oid] = born
        return self.fifo_now - born <= self.FIFO_GRACE_US

'''
assert source.count(marker)==1
source=source.replace(marker,helper+marker,1)
source=source.replace('        orders = self.orders\n        lim = self.MAX_POS','        if self.FIFO_ON and self._fifo_keep(sign, target):\n            return\n        orders = self.orders\n        lim = self.MAX_POS',1)
assert source!=parent
entries=[]
for name,params,wave in [('baseline',{},0),('disabled',{'FIFO_ON':0},0)]+[
    (f'q{q}-p{str(p).replace(".","p")}-g{g//1000}',{'FIFO_ON':1,'FIFO_Q':q,'FIFO_PRED':p,'FIFO_GRACE_US':g},1 if g==100_000 else 2)
    for q,p,g in itertools.product([0,25,100],[0.,.2],[25_000,100_000,250_000,500_000])]:
    content=parent if name=='baseline' else source
    for key,value in params.items():
        import re
        content,n=re.subn(r'^    '+key+r' = .+$','    '+key+' = '+repr(value),content,count=1,flags=re.MULTILINE)
        assert n==1
    path=ROOT/'variants'/(name+'.py')
    if path.exists():
        assert path.read_text()==content
    else:
        path.write_text(content)
    entries.append({'name':name,'params':params,'wave':wave,'source':str(path),'sha256':hashlib.sha256(content.encode()).hexdigest()})
(ROOT/'manifest.json').write_text(json.dumps(entries,indent=2)+'\n')
(ROOT/'hypothesis.json').write_text(json.dumps({'id':ROOT.name,'revision':1,
    'claim':'Conditional retention of one visible accepted quote one conservative tick behind target, when exact same-price FIFO ahead is small and forecast non-toxic, improves exact IFJ passive execution.',
    'rationale':'Frozen IFJ e5e5fe...058b. Keep existing forecast/gate/IOC/risk; disable must match baseline curve hashes. Engine FIFO proven on synthetic native/reference traces. Max24 variants; first6 at100ms grace.',
    'success_criterion':'First6 stop unless >=1% total gain and >=3/5 paired wins, pen<=baseline+250, DD<=1.25baseline. Final >=2% total and >=4/5 paired, worst fold>=baseline-1000, penalty<=baseline+250, DD<=1.25baseline. No follow-up grid if weak.'},indent=2)+'\n')
print(json.dumps({'variants':len(entries),'first_wave':[e['name'] for e in entries if e['wave']==1]},indent=2))
