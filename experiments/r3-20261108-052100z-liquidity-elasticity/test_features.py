import unittest
import numpy as np
import pandas as pd
from features import book_state


class ElasticityTest(unittest.TestCase):
    def test_depletion_replenishment_and_prefix(self):
        f = pd.DataFrame({'timestamp_us':[0,1_000_000,2_000_000,3_000_000],
            'valid_book':[1,1,1,1], 'segment_id':[0,0,0,0],
            'bid_visible':[500,100,100,500], 'ask_visible':[500,100,100,500],
            'delta_mid_ticks':[0.,1.,-2.,0.]})
        multiplier, depth, vol = book_state(f)
        np.testing.assert_allclose(multiplier, [np.nan,5/3,1.,1/3], equal_nan=True)
        np.testing.assert_allclose(vol, [0.,np.sqrt(.2),1.,1.])
        for before, after in zip(book_state(f.iloc[:3]), (multiplier,depth,vol)):
            np.testing.assert_array_equal(before, after[:3])
        f.loc[2,'segment_id']=1
        self.assertTrue(np.isnan(book_state(f)[0][2]))
        f.loc[1,'valid_book']=0
        self.assertTrue(np.isnan(book_state(f)[0][1]))


if __name__ == '__main__':
    unittest.main()
