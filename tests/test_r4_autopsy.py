import random
import unittest
import numpy as np

from tools.r4_autopsy import Ledger, asof, drawdown, ranked_windows


class LedgerTests(unittest.TestCase):
    def test_known_spread_and_inventory_move(self):
        ledger = Ledger()
        ledger.mark(100)
        self.assertEqual(ledger.fill(1, 3, 99), 3)
        self.assertEqual(ledger.mark(110), 30)
        ledger.fill(-1, 3, 111)
        self.assertEqual(ledger.cash, 36)
        self.assertEqual(ledger.spread + ledger.carry, 36)

    def test_generated_books_obey_accounting_identity_after_every_operation(self):
        for seed in range(25):
            rng = random.Random(seed)
            ledger = Ledger()
            ledger.mark(1000)
            for _ in range(200):
                if rng.random() < .5:
                    ledger.mark(ledger.mid + rng.randint(-20,20)/2)
                else:
                    ledger.fill(rng.choice((-1,1)),rng.randint(1,200),ledger.mid+rng.randint(-5,5)/2)
                self.assertAlmostEqual(ledger.cash+ledger.inventory*ledger.mid,ledger.spread+ledger.carry)

    def test_filling_without_reference_is_rejected(self):
        with self.assertRaises(ValueError):
            Ledger().fill(1,1,100)

    def test_asof_preserves_prefix_and_strict_same_timestamp_boundary(self):
        t=np.array([10,20,20,30])
        values=np.array([1,2,3,4])
        np.testing.assert_array_equal(asof(t,values,[0,10,20,25],initial=0),[0,1,3,3])
        np.testing.assert_array_equal(asof(t,values,[0,10,20,25],initial=0,strict=True),[0,0,1,3])

    def test_drawdown_finds_peak_trough_and_recovery(self):
        result=drawdown(np.arange(6)*1e6,np.array([0,10,8,3,9,12]))
        self.assertEqual(result,dict(depth=7,peak_s=1,trough_s=3,recovered_s=5))

    def test_ranked_windows_exclude_irregular_endpoint(self):
        t=np.array([0,1,2,2.9])*1e6
        pnl=np.array([0,5,3,100])
        best=ranked_windows(t,pnl,1,count=1)['best'][0]
        self.assertEqual(best,dict(start_s=0,end_s=1,pnl=5))


if __name__=='__main__':
    unittest.main()
