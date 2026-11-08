import unittest
import numpy as np
from experiment_tools.time_splits import folds, Fold, US, EMBARGO, make_folds

class TimeSplitsTest(unittest.TestCase):
    def test_exact_requested_windows(self):
        fs = folds()
        self.assertEqual(len(fs), 15)
        self.assertEqual([f.validation for f in fs[:5]], [(k*1920*US, (k+1)*1920*US) for k in range(5)])
        for k in range(5):
            self.assertEqual(fs[5+k].training, ((0, (3600+1200*k)*US),))
            self.assertEqual(fs[10+k].training, ((1200*k*US, (3600+1200*k)*US),))
            self.assertEqual(fs[5+k].validation, fs[10+k].validation)
            self.assertLessEqual(fs[5+k].validation[1], 9600*US)

    def test_information_intervals_and_embargo(self):
        f = folds()[2]
        lo, hi = f.validation
        a = np.array([lo-2*US, lo-US, hi+EMBARGO, hi+EMBARGO-1])
        b = np.array([lo-EMBARGO-1, lo, hi+US, hi+US])
        np.testing.assert_array_equal(f.training_mask(a,b), [True,False,True,False])

    def test_component_containment_and_label_endpoint(self):
        f = Fold('rolling', 1, ((1200*US,4800*US),), (4800*US,6000*US))
        a = np.array([1199,1200,1200])*US
        b = np.array([1300,4799,4800])*US
        np.testing.assert_array_equal(f.training_mask(a,b), [False,True,False])

class GenericTimeSplits(unittest.TestCase):
    def test_forward_windows_keep_origin_and_fixed_rolling_width(self):
        expanding = make_folds('expanding', start_us=100, end_us=12100, count=5)
        rolling = make_folds('rolling', start_us=100, end_us=12100, count=5,
                             training_window_us=3000, embargo_us=5)
        self.assertEqual([f.validation for f in expanding], [f.validation for f in rolling])
        self.assertEqual(expanding[0].training, ((100,4600),))
        self.assertEqual(rolling[0].training, ((1595,4595),))
        self.assertEqual(rolling[-1].validation[1],12100)
        for f in rolling:
            self.assertEqual(f.training[0][1]-f.training[0][0],3000)
            self.assertEqual(f.validation[0]-f.training[0][1],5)

    def test_purged_blocks_cover_every_microsecond_and_exclude_embargo(self):
        fs=make_folds('purged_kfold',start_us=100,end_us=1103,count=5,embargo_us=10)
        self.assertEqual(fs[0].validation[0],100)
        self.assertEqual(fs[-1].validation[1],1103)
        self.assertEqual([f.validation[1] for f in fs[:-1]], [f.validation[0] for f in fs[1:]])
        for f in fs:
            lo,hi=f.validation
            for a,b in f.training:
                self.assertTrue(b<=lo-10 or a>=hi+10)
            a=np.arange(100,1103,dtype=np.int64)
            mask=f.training_mask(a-60,a+2)
            self.assertFalse(np.any(mask & (a+2>=lo) & (a-60<hi)))

    def test_invalid_or_impossible_plans_fail(self):
        for kwargs in ({'count':0},{'embargo_us':-1},{'initial_train_fraction':float('nan')},
                       {'training_window_us':1},{'start_us':True},{'count':20000}):
            args={'start_us':0,'end_us':1000,**kwargs}
            with self.assertRaises(ValueError): make_folds('expanding',**args)
        for kwargs in ({'training_window_us':500},{'embargo_us':500}):
            with self.assertRaises(ValueError): make_folds('rolling',start_us=0,end_us=1000,**kwargs)
        with self.assertRaises(ValueError): make_folds('purged_kfold',start_us=0,end_us=1000,count=1)
        with self.assertRaises(ValueError): make_folds('purged_kfold',start_us=0,end_us=1000,embargo_us=1000)

if __name__ == '__main__':
    unittest.main()
