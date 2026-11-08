from pathlib import Path
import ast
import importlib.util
from simulator.models import BookOrderView,OrderBookSnapshot,Side
spec=importlib.util.spec_from_file_location('lane2','sprint/lane2/r2regime_fv.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def order(oid,side,price,quantity=10,owner='market'):
    return BookOrderView(str(oid),Side.BUY if side==1 else Side.SELL,price,quantity,owner)
def snap(t,*extra):
    return OrderBookSnapshot(t,[order(1,1,99),*[o for o in extra if o.side==Side.BUY]],[order(2,-1,101),*[o for o in extra if o.side==Side.SELL]])
s=m.HybridTakeReplace();s.FV_FILTER=True
s._fv_update(snap(0))
s._fv_update(snap(10000,order(3,1,96)))
s._fv_update(snap(12000,order(3,1,96),order(4,1,95)))
s._fv_update(snap(15000))
assert s.fv_counts==[[0,0],[0,0]],s.fv_counts
s._fv_update(snap(20000,order(5,-1,101,1000)))
s._fv_update(snap(23000))
assert s.fv_counts==[[0,0],[0,0]],s.fv_counts
s._fv_update(snap(30000,order(6,1,99)))
s._fv_update(snap(33000))
assert s.fv_counts==[[1,0],[1,0]],s.fv_counts
s._fv_update(snap(34000,order(3,1,96)))
s._fv_update(snap(37000))
assert s.fv_counts==[[1,0],[1,0]],s.fv_counts
s._fv_update(snap(140000))
assert s.fv_counts==[[0,0],[1,0]],s.fv_counts
s._fv_update(snap(540000))
assert s.fv_counts==[[0,0],[0,0]],s.fv_counts
for path in Path('sprint/lane2').glob('*.py'):
    if path.name in ('build.py','fit.py','check.py','run_grid.py','table.py'):
        continue
    tree=ast.parse(path.read_text())
    for node in ast.walk(tree):
        if isinstance(node,ast.Import):
            assert all(x.name in ('numpy','pandas','scipy','sklearn') for x in node.names)
        if isinstance(node,ast.ImportFrom):
            assert node.module in ('math','simulator.models','simulator.strategy','numpy','pandas','scipy','sklearn'),node.module
        if isinstance(node,ast.Call) and isinstance(node.func,ast.Name):
            assert node.func.id not in ('open','getattr','setattr','eval','exec','compile','__import__')
print('PASS: causal ladder-chain rejection, wall exclusion, valid insert acceptance, old-ID rejection, window expiry, standalone import/API scan')
