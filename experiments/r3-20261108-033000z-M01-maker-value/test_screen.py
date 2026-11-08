import unittest
import json
from pathlib import Path
import numpy as np
from screen import fit,block_stats
HERE=Path(__file__).resolve().parent
class ScreenTests(unittest.TestCase):
 def test_saved_fits_reproduce_using_only_matured_prefixes(self):
  a=np.load(HERE/'dataset.npz')['rows'];r=json.loads((HERE/'screen.json').read_text())
  self.assertTrue(np.all(a[:,12]<=a[:,0]+1000000))
  self.assertTrue(np.all(a[:,0]+1000000<3600000000))
  for f in r['folds']:
   lo,hi=f['test_interval'];train=a[:,0]+1000000<lo
   self.assertLess(f['last_train_label_us'],lo)
   y=np.column_stack([a[train,8],a[train,9]-a[train,8]])
   mu,scale,beta=fit(a[train,2:8],y)
   np.testing.assert_allclose(beta,f['beta']);np.testing.assert_allclose(mu,f['mu']);np.testing.assert_allclose(scale,f['scale'])
   self.assertEqual(int(train.sum()),f['train_rows'])
 def test_cumulative_zero_blocks_and_fold_resets_are_included(self):
  stats=block_stats(np.array([1350000000,1800000000]),np.array([1.,-1.]),np.array([1,2]))
  self.assertEqual(stats['delta'],0);self.assertEqual(len(stats['blocks_30s']),75)
  self.assertGreater(stats['se'],0)
if __name__=='__main__':unittest.main()
