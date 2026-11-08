"""Bounded synthetic consumer checks; no synthetic market-profit claim."""
import ast
import importlib.util
from pathlib import Path
import unittest
from simulator.models import BookOrderView, OrderBookSnapshot, Side, OrderType, PrivateOrderEvent, OrderStatus
from simulator.strategy import StrategyContext
P = Path(__file__).resolve().parent

def load(name):
    spec = importlib.util.spec_from_file_location(name.replace('-', '_'), P / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.InsertFairMM

def snapshot(time=1_000_000, bid=100, ask=101, bid_id='1'):
    return OrderBookSnapshot(time, [BookOrderView(bid_id, Side.BUY, bid, 100, 'market')],
                             [BookOrderView('2', Side.SELL, ask, 100, 'market')])

def consumer(name, pred=0.0, gated=False, elevated=False):
    s = load(name)()
    sent, canceled = [], []
    def submit(request):
        sent.append(request)
        return 'u' + str(len(sent))
    s._attach_context(StrategyContext(submit, canceled.append, lambda *_: None, lambda: 1_000_000))
    # Supply controlled upstream state to exercise the unmodified actual callback/execution consumer.
    def features(*_):
        x = [0.0] * len(s.COEF)
        x[0] = (pred - s.INTERCEPT) / s.COEF[0]
        return x
    s._features = features
    def vol(*_):
        s.gated, s.elev = gated, elevated
    s._vol = vol
    return s, sent, canceled

class Ablations(unittest.TestCase):
    def test_only_declared_literals_change(self):
        import json
        base = ast.parse((P/'baseline.py').read_text())
        for name, changes in json.loads((P/'predeclared.json').read_text()).items():
            tree = ast.parse((P/(name+'.py')).read_text())
            for parsed in (tree, ast.parse((P/'baseline.py').read_text())):
                for node in ast.walk(parsed):
                    if isinstance(node, ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0], ast.Name) and node.targets[0].id in changes:
                        node.value = ast.Constant(None)
                if parsed is tree: actual = ast.dump(parsed)
                else: self.assertEqual(actual, ast.dump(parsed), name)
    def test_confidence_bounds_monotonicity_and_disabled_identity(self):
        s, off = load('baseline')(), load('no-confidence')()
        previous = 0
        for count in range(281):
            s.nb1, s.na1 = count//2, count-count//2
            value = s._confidence([0]*15)
            self.assertTrue(0 <= previous <= value <= 1)
            self.assertEqual(value, min(1, count/28))
            self.assertEqual(off._confidence([0]*15), 1)
            previous = value
    def test_jump_removal_blocks_jump_consumer(self):
        counts=[]
        for name in ('baseline', 'no-jump'):
            s, sent, _ = consumer(name)
            s.on_order_book_change(snapshot(bid=98,ask=101), [])
            s.on_order_book_change(snapshot(time=1_200_000,bid=100,ask=101,bid_id='3'), [])
            counts.append(s.n_impj)
            if name=='baseline': self.assertTrue(any(o.order_type==OrderType.IOC for o in sent))
        self.assertEqual(counts,[1,0])
    def test_confidence_changes_gated_take(self):
        counts=[]
        for name in ('baseline','no-confidence'):
            s, sent, _ = consumer(name,pred=0.8,gated=True)
            s.on_order_book_change(snapshot(),[])
            counts.append(sum(o.order_type==OrderType.IOC for o in sent))
        self.assertEqual(counts,[0,1])
    def test_slow_pull_removal_keeps_opposing_quote(self):
        asks=[]
        for name in ('baseline','no-slow-pull'):
            s, sent, _ = consumer(name,pred=0.45,elevated=True)
            s.on_order_book_change(snapshot(),[])
            asks.append(sum(o.side==Side.SELL and o.order_type==OrderType.LIMIT for o in sent))
        self.assertEqual(asks,[0,1])
    def test_take_only_cancels_once_until_ack_and_keeps_takes(self):
        s, sent, canceled=consumer('take-only',pred=1.2)
        s.orders['old']=[-1,101,50,1,0]
        s.on_order_book_change(snapshot(),[])
        s.on_order_book_change(snapshot(time=1_000_001),[])
        self.assertTrue(any(o.order_type==OrderType.IOC for o in sent))
        self.assertTrue(all(o.order_type==OrderType.IOC for o in sent))
        self.assertEqual(canceled,['old'])
        self.assertIn('old',s.orders)
        s.on_private_order_update(PrivateOrderEvent(timestamp_us=1_005_000,order_id='old',status=OrderStatus.CANCELED))
        self.assertNotIn('old',s.orders)

if __name__=='__main__': unittest.main()
