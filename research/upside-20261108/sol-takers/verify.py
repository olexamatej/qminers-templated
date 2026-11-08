"""Scratch-only behavioral checks; no repository or CI changes."""
import ast, sys, unittest
from pathlib import Path
sys.path.insert(0, '/tmp/qminers-clean-round4')
from simulator.main import load_strategy_from_file
from simulator.models import BookOrderView, OrderBookSnapshot, Side
from simulator.strategy import StrategyContext

ROOT=Path(__file__).parent
BASE=Path('/tmp/r4-upside-parent-20261108/baseline.py')

def fixture(path, spread=2, signal=2.0, inv=0, opf=5.0, gated=False,
            since_change=1_000_000, since_take=1_000_000):
    s=load_strategy_from_file(path); sent=[]; canceled=[]
    s._attach_context(StrategyContext(lambda req: sent.append(req) or f't{len(sent)}',
                                     canceled.append,lambda *a:None,lambda:1_000_000))
    s._scan=lambda *a:None;s._features=lambda *a:(signal,0.0)
    s._calib=lambda *a:None;s._vol=lambda *a:None;s._ride=lambda *a:False
    s._side=lambda *a:None;s.inv=inv;s.r3_signal=0;s.fv_signal=0;s.opf=opf
    s.vg_trig=gated;s.cal_r=1;s.last_chg_us=1_000_000-since_change
    s.last_take_us=1_000_000-since_take
    snap=OrderBookSnapshot(1_000_000,
        [BookOrderView('1',Side.BUY,100,200,'market')],
        [BookOrderView('2',Side.SELL,100+spread,200,'market')])
    return s,snap,sent

class Checks(unittest.TestCase):
    def test_reduce_only_cannot_reverse_or_increase_inventory(self):
        from research import DEFAULT, generate
        source=ROOT/'reduce-fixture.py'
        source.write_text(generate(DEFAULT|{'WIDE_REDUCE':True,'WIDE_GATED':True}))
        for inv in range(-100,101,5):
            for sign in (-1,1):
                s,snap,sent=fixture(source,signal=2*sign,inv=inv,opf=5*sign)
                s.on_order_book_change(snap,[])
                if inv*sign>=0:self.assertFalse(sent)
                for req in sent:
                    after=inv+sign*req.quantity
                    self.assertLessEqual(abs(after),abs(inv))
                    self.assertGreaterEqual(after*inv,0)

    def test_causal_confirmation_resets_and_waits_for_elapsed_time(self):
        from research import DEFAULT, generate
        source=ROOT/'confirmation-fixture.py'
        source.write_text(generate(DEFAULT|{'WIDE_CONFIRM_US':10000,'WIDE_TSL':0,'WIDE_GATED':True}))
        for reset in (False,True):
            s,snap,sent=fixture(source)
            now=[1_000_000];signal=[2.]
            s._ctx=StrategyContext(s._ctx.submit_order,s._ctx.cancel_order,s._ctx.modify_order,lambda:now[0])
            s._features=lambda *a:(signal[0],0.)
            s.on_order_book_change(snap,[]);self.assertEqual(len(sent),0)
            if reset:
                now[0]+=5000;snap.timestamp_us=now[0];signal[0]=0
                s.on_order_book_change(snap,[]);self.assertEqual(len(sent),0)
                now[0]+=5000;snap.timestamp_us=now[0];signal[0]=2
                s.on_order_book_change(snap,[]);self.assertEqual(len(sent),0)
            now[0]+=9999;snap.timestamp_us=now[0]
            s.on_order_book_change(snap,[]);self.assertEqual(len(sent),0)
            now[0]+=1;snap.timestamp_us=now[0]
            s.on_order_book_change(snap,[]);self.assertEqual(len(sent),1)

    def test_original_policy_methods_preserved(self):
        def methods(path):
            tree=ast.parse(path.read_text()); cls=next(n for n in tree.body if isinstance(n,ast.ClassDef))
            return {n.name:ast.dump(n) for n in cls.body if isinstance(n,ast.FunctionDef)}
        base=methods(BASE)
        for path in ROOT.glob('w*.py'):
            variant=methods(path)
            for name,body in base.items():
                if name not in ('on_order_book_change','_take'):
                    self.assertEqual(body,variant[name],(path.name,name))

    def test_narrow_callback_order_behavior_matches_baseline(self):
        for path in ROOT.glob('w*.py'):
            for signal in (-2.,0.,2.):
                for inv in (-100,0,100):
                    expected=[];actual=[]
                    for source,target in [(BASE,expected),(path,actual)]:
                        s,snap,sent=fixture(source,1,signal,inv,5.)
                        s.on_order_book_change(snap,[]);target.extend(sent)
                    self.assertEqual(actual,expected,(path.name,signal,inv))

    def test_cost_agreement_and_timing_gates(self):
        path=ROOT/'w2_budget.py'
        for changes,allowed in [({},True),({'spread':1},True),({'spread':3},False),
          ({'signal':1.2},False),({'opf':-5.},False),({'gated':True},False),
          ({'since_change':60000},False),({'since_take':100000},False),
          ({'inv':100},False),({'signal':-2.,'opf':-5.},True)]:
            s,snap,sent=fixture(path,**changes);s.on_order_book_change(snap,[])
            self.assertEqual(bool(sent),allowed,changes)
            for req in sent:self.assertLessEqual(abs(s.inv+(req.quantity if req.side==Side.BUY else -req.quantity)),100)

    def test_band_capacity_and_duplicate_ioc(self):
        for inv in range(-100,101,10):
            for sign in (-1,1):
                s,snap,sent=fixture(ROOT/'w2_budget.py',signal=2*sign,inv=inv,opf=5*sign)
                s.on_order_book_change(snap,[])
                for req in sent:
                    self.assertLessEqual(req.quantity,100)
                    self.assertLessEqual(abs(inv+sign*req.quantity),100)
                n=len(sent);s._take(sign,102 if sign>0 else 100,2_000_000,100)
                if n:self.assertEqual(len(sent),n)

if __name__=='__main__':unittest.main(verbosity=2)
