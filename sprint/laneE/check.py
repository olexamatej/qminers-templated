from pathlib import Path
from types import SimpleNamespace as NS
from simulator.main import load_strategy_from_file
import ast, json, math
root=Path('sprint/laneE')
def strategy(name): return load_strategy_from_file(root/f'{name}.py')
def order(k,p,q): return NS(order_id=str(k),price=p,quantity=q,owner='market')
def snap(t,bs,aa): return NS(timestamp_us=t,bids=bs,asks=aa)
checks=[]
s=strategy('w1000')
a=snap(1000,[order(1,100,1500),order(2,100,30),order(3,99,40)],[order(4,101,20),order(5,102,1100)])
assert s._hb_book(a,100,101)==(30,20,40,0,1,1)
checks.append('Wall threshold 1000 excludes only matching quantities at raw BBO/next tick')
s=strategy('w500')
b=snap(1000,[order(1,100,600),order(2,100,30)],[order(3,101,20)])
assert s._hb_book(b,100,101)==(30,20,0,0,1,1)
checks.append('Wall threshold 500 boundary operates independently')
s=strategy('wl1000')
bid=[order(1,100,10),order(3,96,30)]
ask=[order(2,101,20)]
s._hb_book(snap(1000,bid,ask),100,101)
assert not s.hb_blocked
s._hb_book(snap(3000,bid+[order(4,95,40)],ask),100,101)
assert s.hb_blocked=={3,4}
assert s._hb_book(snap(3500,[order(3,96,30),order(4,95,40)],ask),96,101)==(0,20,0,0,0,1)
checks.append('Ladder blocks first and second member only once second arrives; moved-to-touch orders remain blocked')
s._hb_book(snap(6000,[order(8,96,50)],ask),96,101)
assert not s.hb_blocked
checks.append('Ladder ids and recent detection history expire from active snapshot')
s=strategy('wl1000-reg'); s.regime=1
assert s._hb_book(a,100,101) is None
s.regime=0
assert s._hb_book(a,100,101)==(30,20,40,0,1,1)
checks.append('Regular/volatile gate uses completed causal regime')
parent=strategy('parent'); off=strategy('off')
for j in range(40):
    args=(1000+j*10000,100+(j%3),101+(j%3),40+j*20,50+j,20,10,3,4,[])
    assert parent._features(*args)==off._features(*args)
checks.append('Off forecast exactly equals parent for 40 successive synthetic callbacks')
s=strategy('wl1000'); raw=(1000,100,101,1530,20,40,1100,2,1,[])
p,qi=s._features(*raw,clean=(0,0,0,0,0,0))
assert math.isfinite(p) and qi==(1530-20)/(1530+20)
checks.append('Fully removed book yields finite neutral forecast features and preserves raw QMM qi')
flow=strategy('wl1000-noflow'); norm=strategy('wl1000')
t=NS(taker_owner='market',quantity=300,book_side='ask')
args=(1000,100,101,40,50,20,10,3,4,[t])
x=norm._features(*args)[0]; z=flow._features(*args)[0]
qi=(40-50)/(40+50)
expected=sum(norm.COEF[i]*math.tanh(300/d) for i,d in ((4,300),(5,1000),(6,3000),(13,500),(14,2000)))+norm.COEF[19]*qi*math.tanh(.3)
assert abs((x-z)-expected)<1e-12
assert flow.cv==norm.cv==300
checks.append('Noflow removes exactly five signed flow terms and qi_f1s; preserves traded volume')
for row in json.loads((root/'manifest.json').read_text())['variants']:
    path=root/f"{row['cfg']}.py"
    tree=ast.parse(path.read_text())
    assert path.stat().st_size < 1024*1024
    for node in ast.walk(tree):
        if isinstance(node,ast.Import): assert all(a.name=='math' for a in node.names)
        if isinstance(node,ast.ImportFrom): assert node.module in ('math','simulator.models','simulator.strategy')
        if isinstance(node,ast.Name): assert node.id not in ('os','sys','open','getattr','eval','exec','type','__import__')
        if isinstance(node,ast.Attribute): assert not node.attr.startswith('__') or node.attr=='__init__'
checks.append('All 8 single files parse, import only public simulator/math, no prohibited names/dunder access, <1MiB')
(root/'verification.json').write_text(json.dumps(dict(passed=len(checks),checks=checks),indent=2))
print(json.dumps(dict(passed=len(checks),checks=checks),indent=2))
