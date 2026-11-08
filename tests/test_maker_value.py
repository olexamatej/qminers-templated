from pathlib import Path
from types import SimpleNamespace as N
import tempfile,unittest
import numpy as np
from simulator.main import load_strategy_from_file
from experiment_tools.maker_value import fit,apply
from experiment_tools.time_splits import make_folds
ROOT=Path(__file__).resolve().parents[1]
D=ROOT/'experiments/r3-20261108-034000z-M03-maker-economics'
DATA='experiments/r3-20261108-033000z-M01-maker-value/dataset.npz'
class MakerValueTests(unittest.TestCase):
 def load(self,mode=1):
  self.sent=[];self.cancels=[]
  s=load_strategy_from_file(D/'strategy.py',parameters={'MAKER_MODE':mode})
  s.send_order=lambda o:self.sent.append(o) or str(len(self.sent))
  s.cancel_order=self.cancels.append;s.inv=-100;s.lim=(100,100);s.b1=100;s.a1=103;s.pred=0;s.flow_sums=[0]*5;s.maker_bq=s.maker_aq=100
  return s
 def test_close_parent_price_open_touch(self):
  s=self.load();s._maker_action=lambda *a:1;s._side(1,101,100,101,101)
  self.assertEqual([(o.price,o.quantity) for o in self.sent],[(101,100),(100,100)])
 def test_wait_keeps_closing(self):
  s=self.load();s._maker_action=lambda *a:0;s._side(1,101,100,101,101)
  self.assertEqual([(o.price,o.quantity) for o in self.sent],[(101,100)])
 def test_symmetry(self):
  s=self.load();s.inv=100;s._maker_action=lambda *a:1;s._side(-1,102,103,102,102)
  self.assertEqual([(o.price,o.quantity) for o in self.sent],[(102,100),(103,100)])
 def test_pending_cancels_reserve_closing(self):
  s=self.load();s.orders={'old':[1,99,70,2,0]};s._maker_action=lambda *a:0;s._side(1,101,100,101,101)
  self.assertEqual(self.sent[0].quantity,30)
 def test_existing_selected_touch_not_pulled_for_improve(self):
  s=self.load();s.orders={'old':[1,100,100,1,0]};s.maker_open_ids.add('old');s._maker_action=lambda *a:0;s._side(1,101,100,101,101)
  self.assertEqual(self.cancels,[])
 def test_off_does_not_split(self):
  s=self.load(0);s._side(1,101,100,101,101)
  self.assertEqual([(o.price,o.quantity) for o in self.sent],[(101,200)])
 def test_reverse_preserves_wait(self):
  s=self.load();s.maker_mu=(0,)*6;s.maker_scale=(1,)*6
  s.maker_beta=((10,5),)+((0,0),)*6
  self.assertEqual(s._maker_action(1,100),2);s.MAKER_MODE=-1;self.assertEqual(s._maker_action(1,100),1)
  s.maker_beta=((-10,0),)+((0,0),)*6
  self.assertEqual(s._maker_action(1,100),0)
 def test_slot_limit_prefers_closing(self):
  s=self.load();s.MAX_ORDERS=1;s._maker_action=lambda *a:2;s._side(1,101,100,101,101)
  self.assertEqual(len(self.sent),1);self.assertEqual(self.sent[0].quantity,100)
 def test_queue_input_includes_own_ahead_but_touch_volume_does_not(self):
  from math import log1p
  s=self.load();s.maker_mu=(0,)*6;s.maker_scale=(1,)*6
  # Value Touch = log(queue)-log(market volume)-.1: Wait without own queue.
  s.maker_beta=((-0.1,-10), (0,0), (0,0), (0,0), (1,0), (-1,0), (0,0))
  self.assertEqual(s._maker_action(1,100),0)
  s.orders={'closing':[1,101,100,0,1]}
  self.assertEqual(s._maker_action(1,100),1)
 def test_prefix_fit_has_no_future_labels(self):
  folds=make_folds('expanding',start_us=1095,end_us=3600000000,count=5,initial_train_fraction=.375,embargo_us=0)
  with tempfile.TemporaryDirectory() as tmp:
   for f in folds:
    target=Path(tmp)/str(f.fold);target.mkdir()
    fitted=fit(f,N(artifacts=[DATA]),target)
    self.assertLess(fitted['last_label_us'],f.validation[0]);self.assertTrue(np.isfinite(fitted['beta']).all())
if __name__=='__main__':unittest.main()
