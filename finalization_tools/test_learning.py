import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np
from finalization_tools.features import Features
from finalization_tools.learn import labels, fit, runtime, h
from simulator.models import BookOrderView, OrderBookSnapshot, Side
from simulator.main import load_strategy_from_file


def snapshot(t, bids=((100,5),), asks=((103,5),)):
    return OrderBookSnapshot(t,
        [BookOrderView('b'+str(i),Side.BUY,p,q,'market') for i,(p,q) in enumerate(bids)],
        [BookOrderView('a'+str(i),Side.SELL,p,q,'market') for i,(p,q) in enumerate(asks)])

class LearningTests(unittest.TestCase):
    def test_ofi_aggregation_signs_and_dt_zero(self):
        f=Features()
        self.assertEqual(f.update(snapshot(0,bids=((100,2),(100,3))),[]),[0,0,0])
        f.update(snapshot(0,asks=((104,5),)),[])
        self.assertEqual(f.ofi,5)
        f.update(snapshot(0,asks=((103,5),)),[])
        self.assertEqual(f.ofi,0)
        f.update(snapshot(1000,bids=()),[])
        self.assertIsNone(f.previous)
        self.assertEqual(f.update(snapshot(1000),[]),[0,0,0])

    def test_mlofi_cutoff_and_rank_shift_reset(self):
        f=Features(3)
        f.update(snapshot(0,bids=((100,5),(81,7))),[])
        x=f.update(snapshot(0,bids=((101,5),(100,4))),[])
        self.assertEqual(x[3:6],[-.2,1,1])
        self.assertEqual(x[6:9],[0,0,0])
        x=f.update(snapshot(0,bids=((100,4),(81,2))),[])
        self.assertEqual(x[3:6],[0,0,19])

    def test_label_boundary_equal_timestamps_staleness_and_empty(self):
        self.assertEqual(labels([0,5000,5000,55000],[100,101,102,105],0,56000)[0],3)
        self.assertIsNone(labels([0,5000,55000],[100,101,105],0,55000)[0])
        self.assertIsNone(labels([0,5000,40000],[100,101,105],0,56000)[0])
        self.assertIsNone(labels([0,5000,55000],[100,None,105],0,56000)[0])

    def test_fit_export_scalar_and_runtime_features(self):
        root=Path(__file__).resolve().parents[1]
        template=root/'experiments/r0-20261107-123500z-linear-l1-alpha/template.py'
        with tempfile.TemporaryDirectory() as tmp:
            tmp=Path(tmp)
            for levels in (1,3):
                n=3+6*(levels-1)
                rng=np.random.default_rng(20)
                x=rng.normal(size=(40,n)); y=x[:,0]*.5+x[:,1]*.2
                f=tmp/f'x{levels}.csv'
                np.savetxt(f,np.column_stack([np.arange(40),y,x]),delimiter=',',header='t,y,'+','.join('x'+str(i) for i in range(n)),comments='')
                meta=dict(segment='train',levels=levels,csv_sha256=h.sha(f))
                Path(str(f)+'.json').write_text(json.dumps(meta))
                m=tmp/f'm{levels}.json'; fit(f,m)
                model=json.loads(m.read_text()); self.assertLess(model['parity_max_abs'],1e-10)
                out=tmp/f'r{levels}.py'; runtime(m,template,out)
                s=load_strategy_from_file(out)
                offline=Features(levels)
                for snap in (snapshot(0),snapshot(0,asks=((104,5),)),snapshot(10000,bids=()),snapshot(11000)):
                    v=offline.update(snap,[])
                    if v is None:
                        s.features.update(snap,[]); continue
                    value=s.alpha(snap,[],100,103,5,5)
                    expected=model['intercept']+sum(c*(v-m)/z for c,v,m,z in zip(model['coefficients'],v,model['mean'],model['scale']))
                    self.assertAlmostEqual(value,max(-2.5,min(2.5,expected)))
                meta['segment']='validation1'; Path(str(f)+'.json').write_text(json.dumps(meta))
                with self.assertRaises(ValueError): fit(f,tmp/'bad.json')

if __name__=='__main__': unittest.main(verbosity=2)
