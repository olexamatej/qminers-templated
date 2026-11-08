from pathlib import Path
import ast,importlib.util,json
from simulator.models import BookOrderView,OrderBookSnapshot,Side,Trade
p=Path('sprint/betA')
spec=importlib.util.spec_from_file_location('betA_check',p/'strategy_base.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def order(k,s,price,q=10,owner='market'):
    return BookOrderView(str(k),Side.BUY if s==1 else Side.SELL,price,q,owner)
def snap(t,extra=(),b=100,a=102):
    return OrderBookSnapshot(t,[order(1,1,b),*[o for o in extra if o.side==Side.BUY]],[order(2,-1,a),*[o for o in extra if o.side==Side.SELL]])
s=m.HybridTakeReplace();s._r3_update(snap(0),[])
s._r3_update(snap(10000,[order(3,1,90)]),[])
assert s.r3_x[3:6]==[-10.0]*3,s.r3_x
s._r3_update(snap(20000,[order(3,1,90),order(4,-1,112)]),[])
assert s.r3_x[3:6]==[0.0]*3,s.r3_x
s._r3_update(snap(30000,[order(5,1,90,1000)]),[])
assert s.r3_x[3:6]==[0.0]*3
s._r3_update(snap(1100000),[])
assert s.r3_x[3:6]==[0.0]*3
s=m.HybridTakeReplace();s._r3_update(snap(0),[])
s._r3_update(snap(10000,[order(3,1,97)]),[])
s._r3_update(snap(12000,[order(3,1,97),order(4,1,96)]),[])
assert s.r3_x[6]>0,s.r3_x
s._r3_update(snap(600000),[])
assert s.r3_x[6:8]==[0.,0.]
s=m.HybridTakeReplace();s._r3_update(snap(0,[order(3,1,99,50)]),[])
trade=Trade(timestamp_us=10000,price=99,quantity=50,taker_order_id='8',maker_order_id='3',taker_owner='market',maker_owner='market',book_side='bid')
s._r3_update(snap(10000),[trade])
assert s.r3_x[8:10]==[0.,0.],s.r3_x
assert s.r3_x[10]<0
s._r3_update(snap(20000,b=103,a=105),[])
assert s.r3_x[:3]==[3.,3.,3.],s.r3_x
s._r3_update(snap(11000000,b=103,a=105),[])
assert s.r3_x[:3]==[0.,0.,0.],s.r3_x
for path in [p/'strategy_base.py',*p.glob('*-w*.py')]:
    assert path.stat().st_size<1048576
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node,ast.Import):assert all(x.name in ('numpy','pandas','scipy','sklearn') for x in node.names)
        if isinstance(node,ast.ImportFrom):assert node.module in ('math','simulator.models','simulator.strategy','numpy','pandas','scipy','sklearn'),node.module
        if isinstance(node,ast.Attribute):assert not node.attr.startswith('__') or node.attr=='__init__'
        if isinstance(node,ast.Call) and isinstance(node.func,ast.Name):assert node.func.id not in ('open','getattr','setattr','eval','exec','compile','__import__','type')
print('PASS: deep direction and expiry; wall exclusion; causal 2ms ladder; fill/cancel separation; trade direction; momentum and expiry; standalone submission AST scan')
