import ast,importlib.util,json
from pathlib import Path
D=Path('/tmp/r4-upside-calm-20261108')
def load(name):
 sp=importlib.util.spec_from_file_location(name,D/f'{name}.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m.Round4Synthesis
B=load('baseline');C=load('closing');R=load('recovery')
def methods(n):
 t=ast.parse((D/f'{n}.py').read_text());c=next(x for x in t.body if isinstance(x,ast.ClassDef));return {f.name:ast.dump(f) for f in c.body if isinstance(f,ast.FunctionDef)}
b=methods('baseline')
for n in ['closing','recovery']:
 m=methods(n)
 for f in ['_ride','_ride_ioc','_take','_unwind','on_private_order_update']:
  assert m[f]==b[f],(n,f)
# Closing-only new orders consume current inventory minus *all* pending same-side exposure.
s=C();s.inv=-100;s.lim=(100,100);s.orders={'old':[1,99,30,2,0]};sent=[]
s.send_order=lambda req:(sent.append(req) or 'new');s.cancel_order=lambda oid:None
s._side(1,100,99,100)
assert len(sent)==1 and sent[0].quantity==70,sent
s=C();s.inv=-100;s.lim=(100,100);s.orders={'old':[1,99,100,2,0]};sent=[]
s.send_order=lambda req:(sent.append(req) or 'new');s.cancel_order=lambda oid:None
s._side(1,100,99,100)
assert not sent,sent
print('PASS: rider/taker/unwind/private-event AST unchanged; closing quantity 70 when 30 pending and 0 when 100 pending')
from simulator.models import BookOrderView,OrderBookSnapshot,Side

def quotes(cls,pred,age,spread=1):
 s=cls();s._scan=lambda *a:None;s._features=lambda *a:(pred,0.0);s._calib=lambda *a:None;s._vol=lambda *a:None;s.vg_trig=True;s._ride=lambda *a:False
 s.last_chg_us=0;sent=[];s.send_order=lambda req:(sent.append(req) or str(len(sent)));s.cancel_order=lambda oid:None
 snap=OrderBookSnapshot(age,[BookOrderView('b',Side.BUY,100,100,'market')],[BookOrderView('a',Side.SELL,100+spread,100,'market')]);s.on_order_book_change(snap,[]);return sent
assert not quotes(B,.3,300000)
assert [x.side for x in quotes(R,.3,300000)]==[Side.BUY]
assert [x.side for x in quotes(R,-.3,300000)]==[Side.SELL]
assert not quotes(R,.3,100000)
assert not quotes(R,.3,300000,2)
assert not quotes(R,0.,300000)
print('PASS: recovery quotes only forecast side after 200ms, blocks unstable/wide/zero forecast; baseline gate stays empty')
A=load('aligned_calibration')
for f in ['_ride','_ride_ioc','_take','_unwind','on_private_order_update','_side','_calib']:
 assert methods('aligned_calibration')[f]==b[f]
s=A();s._scan=lambda *a:None;s._features=lambda *a:(.3,0.0);s.fv_signal=.4;s._vol=lambda *a:None;s._ride=lambda *a:True
seen=[];s._calib=lambda *args:seen.append(args[-1])
s.on_order_book_change(OrderBookSnapshot(300000,[BookOrderView('b',Side.BUY,100,100,'market')],[BookOrderView('a',Side.SELL,101,100,'market')]),[])
assert seen==[.4],seen
print('PASS: calibration sees .3 + CT_FV(.25)*FV(.4) = .4; all execution/calibration method bodies unchanged')
