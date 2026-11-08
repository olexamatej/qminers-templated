import itertools
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest

from diagnose import center, shape, load
from simulator.simulator import ExchangeSimulator, SimulationConfig

class PlacementTests(unittest.TestCase):
    def test_equal_mean_distinct_shape(self):
        self.assertEqual(sum([-2,0,2]),sum([-1,-1,2]))
        self.assertEqual(center([-2,0,2]),0)
        self.assertEqual(center([-1,-1,2]),-1)

    def test_translation_and_reflection(self):
        for values in itertools.product((-2,0,1),repeat=4):
            self.assertAlmostEqual(center(values),center([v+13 for v in values]))
            self.assertAlmostEqual(center(values),-center([-v for v in values]))
            self.assertEqual(center(values),center(list(reversed(values))))

    def test_window_and_side_separation(self):
        s=SimpleNamespace(in_r=[-1,-1,2,-2,0,2],in_s=[1,1,1,-1,-1,-1],p1=3,p2=0)
        self.assertEqual(shape(s),[0,0,-1,0])

    def test_exact_expiry_uses_parent(self):
        s=load()()
        for now,r in [(0,-1),(1,-1),(2,2)]:
            s._ins(now,1,r)
        s._features(100000,100.5,100,101,10,10,0,0)
        self.assertEqual(s.nb1,2)
        self.assertEqual(shape(s),[0,0,-1,0])
        s._features(500002,100.5,100,101,10,10,0,0)
        self.assertEqual(shape(s),[0,0,0,0])

    def test_native_public_censoring_invariance(self):
        traces=[]
        cls=load()
        for hidden in (79,50):
            class Recorder(cls):
                def __init__(self):
                    super().__init__()
                    self.QUOTE=self.TAKE_TH=self.SNIPE=self.IMPJ_K=0
                    self.trace=[]
                def send_order(self,request):
                    raise AssertionError('send')
                def cancel_order(self,oid):
                    raise AssertionError('cancel')
                def modify_order(self,oid,quantity):
                    raise AssertionError('modify')
                def on_order_book_change(self,snapshot,trades):
                    super().on_order_book_change(snapshot,trades)
                    self.trace.append(([o.price for o in snapshot.bids],shape(self)))
            with TemporaryDirectory(prefix='niche-latent-placement-') as temp:
                path=Path(temp)/'synthetic.csv'
                path.write_text('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n'
                    '0.001,Insert,1,B,10,100,G\n0.002,Insert,2,A,10,102,G\n'
                    f'0.003,Insert,3,B,10,{hidden},G\n'
                    '0.004,Insert,4,B,10,81,G\n0.005,Insert,5,B,10,80,G\n')
                s=Recorder()
                result=ExchangeSimulator(s,SimulationConfig(public_depth=20,max_position=100,max_potential_position=1000,position_breach_penalty_per_second=10000,order_accept_delay_ms=5)).run(path)
                self.assertEqual(result.traded_volume,0)
                self.assertIn(81,s.trace[-1][0])
                self.assertNotIn(80,s.trace[-1][0])
                self.assertNotIn(hidden,s.trace[-1][0])
                traces.append(s.trace)
        self.assertEqual(traces[0],traces[1])

if __name__=='__main__':
    unittest.main()
