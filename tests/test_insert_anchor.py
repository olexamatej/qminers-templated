import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / 'experiments/r2-20261107-223000z-insert-anchor'
spec = importlib.util.spec_from_file_location('anchor_strategy_test',ROOT/'strategy.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class InsertAnchorTests(unittest.TestCase):
    def make(self):
        s=module.InsertFairMM()
        s.info_entries=[[10000,1,-3,97,10,0,0,0,'3']]
        s.nb1=s.nb2=1
        return s

    def test_already_realized_mid_move_reduces_remaining_anchor(self):
        s=self.make()
        before=s._info_features(20000,100)
        after=s._info_features(20000,101)
        self.assertEqual(after[0],before[0]-1)
        self.assertEqual(after[2],before[2]-1)

    def test_common_price_translation_preserves_anchor(self):
        for offset in (1,10,1000):
            s=self.make()
            before=s._info_features(20000,100)
            s.info_entries[0][3]+=offset
            self.assertEqual(before,s._info_features(20000,100+offset))

    def test_exact_expiry(self):
        s=self.make()
        short=s._info_features(110000,100)
        self.assertEqual(short[:2],[0,0])
        self.assertNotEqual(short[2],0)
        self.assertEqual(s._info_features(510000,100),[0]*4)


if __name__=='__main__':
    unittest.main()
