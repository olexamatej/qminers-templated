import unittest
import numpy as np
from experiment_tools.time_splits import folds, Fold, US, EMBARGO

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

if __name__ == '__main__':
    unittest.main()
