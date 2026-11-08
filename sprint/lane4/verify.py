import ast, importlib.util, sys
from pathlib import Path
from types import SimpleNamespace as N
sys.path.insert(0, str(Path.cwd()))
from simulator.strategy import StrategyContext
from simulator.models import Side, OrderType

def load(path):
    spec=importlib.util.spec_from_file_location("guard",path)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    return mod.HybridTakeReplace

def setup(cfg="b8-500-ioc"):
    C=load("sprint/lane4/"+cfg+".py");s=C();sent=[];cancels=[]
    def send(req):
        sent.append(req);return "user"+str(len(sent))
    s._attach_context(StrategyContext(send,cancels.append,lambda *a:None,lambda:0))
    return s,sent,cancels

def order(i,p):return N(owner="market",order_id=str(i),price=p)
def snap(b,a):return N(bids=b,asks=a)
s,sent,cancels=setup();s.guard_high_id=100
s.orders={"u":[-1,101,20,1,0],"b":[1,100,20,1,0]}
s._guard_signal(snap([order(99,100)],[order(100,101),order(101,109)]),100,101,1000000)
assert s.guard_sign==1 and s.guard_pull_sell_until==1500000 and cancels==["u"]
s._guard_signal(snap([order(99,100)],[order(100,101),order(101,109)]),100,101,1100000)
assert s.guard_sign==0 and s.guard_signals==1
s._guard_signal(snap([order(99,100),order(102,92)],[order(100,101)]),100,101,1200000)
assert s.guard_sign==-1 and s.guard_pull_buy_until==1700000 and cancels==["u","b"]
s,sent,cancels=setup();s.inv=60;s.orders={"cancel_pending":[1,100,25,2,0]}
s._guard_ioc(1,101,1000000)
assert len(sent)==1 and sent[0].quantity==15 and sent[0].order_type is OrderType.IOC
s._guard_ioc(1,101,1000001);assert len(sent)==1
s,sent,cancels=setup("a100");s.guard_active_a=True;s.lim=(100,100);s.inv=0
s.orders={"deep":[1,99,20,1,-1],"large":[1,100,100,1,0]}
s._side(1,100,100,98,101)
assert set(cancels)=={"deep","large"} and sent[0].price==100 and sent[0].quantity==50
s,sent,cancels=setup("off");assert not s.GUARD_A_VOL and not s.GUARD_B_TICKS
for path in Path("sprint/lane4").glob("*.py"):
    if path.name in {"verify.py","run.py","summarize.py"}:continue
    tree=ast.parse(path.read_text())
    for node in ast.walk(tree):
        if isinstance(node,(ast.Import,ast.ImportFrom)):
            names=[node.module] if isinstance(node,ast.ImportFrom) else [a.name for a in node.names]
            assert all(n in {"numpy","pandas","scipy","sklearn","simulator.models","simulator.strategy"} for n in names), (path,names)
        if isinstance(node,ast.Name):assert node.id not in {"open","eval","exec","getattr","setattr","globals","locals","__import__"},(path,node.id)
        if isinstance(node,ast.Attribute):assert not node.attr.startswith("__") or node.attr=="__init__",(path,node.attr)
    assert path.stat().st_size < 1024*1024
print("PASS: directional pull, no repeated trigger, pending-inclusive IOC sizing, cooldown, touch-only 50-lot cap, disabled flags, submission import/AST scan")
