import unittest
import numpy as np
from strategy import HybridTakeReplace
from simulator.models import BookOrderView,OrderBookSnapshot,Side


class BookModelTest(unittest.TestCase):
    def test_symmetric_shape_own_exclusion_and_ordering(self):
        s=HybridTakeReplace(BOOK_OBSERVE=True)
        s.flow_sums=[0]*5
        bids=[BookOrderView('1',Side.BUY,100,10,'market'),BookOrderView('2',Side.BUY,99,20,'market')]
        asks=[BookOrderView('3',Side.SELL,101,10,'market'),BookOrderView('4',Side.SELL,102,20,'market')]
        x=s._book_inputs(OrderBookSnapshot(10000,bids,asks),.3)
        self.assertEqual(len(x),28)
        self.assertTrue(np.isfinite(x).all())
        self.assertEqual(x[0],.3)
        self.assertAlmostEqual(x[10],np.log1p(20))
        self.assertEqual(x[11:13],[0.,0.])
        self.assertAlmostEqual(x[13],np.log1p(60))
        self.assertEqual(x[-3:],[0.,0.,0.])
        asks.insert(0,BookOrderView('own',Side.SELL,100,10000,'user'))
        self.assertEqual(x,s._book_inputs(OrderBookSnapshot(10000,bids,asks),.3))
        bids.pop()
        self.assertEqual(s._book_inputs(OrderBookSnapshot(10000,bids,asks),.3)[-3],-19)

    def test_tree_inference_threshold_and_missing_direction(self):
        s=HybridTakeReplace()
        s.BOOK_MODELS=[(1.,[[[0.,0,.5,1,2,1,0],[2.,0,0,0,0,0,1],[-2.,0,0,0,0,0,1]]])]
        self.assertEqual(s._book_predict([.5],0),3.)
        self.assertEqual(s._book_predict([.6],0),-1.)
        self.assertEqual(s._book_predict([np.nan],0),3.)


if __name__ == '__main__':
    unittest.main()
