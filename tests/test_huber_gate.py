from math import exp
from pathlib import Path
import unittest
from simulator.main import load_strategy_from_file

ROOT=Path(__file__).resolve().parents[1]
ORIGINAL=ROOT/'strategies/hybrid_mm_hb8.py'
VARIANT=ROOT/'experiments/r2-20261107-214320z-zx9-huber-gate/strategy.py'


class HuberGate(unittest.TestCase):
    def test_inlier_loss_scale_and_tail_influence_are_explicit(self):
        s=load_strategy_from_file(VARIANT)
        for value in [0,.2,-1.,1.5,-1.5]:
            self.assertEqual(s._expert_error_loss(value),value**2)
        self.assertEqual(s._expert_error_loss(8),21.75)
        self.assertEqual(s._expert_error_loss(-8),21.75)
        self.assertEqual(s._expert_error_loss(9)-s._expert_error_loss(8),3)
        s.EXPERT_HUBER=False
        self.assertEqual(s._expert_error_loss(8),64)

    def test_only_matured_labels_update_loss_and_raw_squared_metrics_stay_raw(self):
        original=load_strategy_from_file(ORIGINAL)
        robust=load_strategy_from_file(VARIANT)
        for now,mid in [(0,100),(5000,110),(1005000,120),(1005000,121)]:
            original._transfer(now,mid,3,-1)
            robust._transfer(now,mid,3,-1)
        self.assertEqual(robust.transfer_count,0)
        self.assertEqual(robust.expert_loss0,0)
        original._transfer(1005001,130,3,-1)
        robust._transfer(1005001,130,3,-1)
        weight=1-exp(-.1/120)
        self.assertAlmostEqual(original.expert_loss0,weight*64)
        self.assertAlmostEqual(robust.expert_loss0,weight*21.75)
        self.assertAlmostEqual(robust.expert_loss1,weight*33.75)
        self.assertEqual(robust.transfer_count,1)
        self.assertEqual(robust.base_sse,64)
        self.assertEqual(robust.alt_sse,144)
        self.assertEqual(robust.EXPERT_WARM_SECONDS,original.EXPERT_WARM_SECONDS)
        self.assertEqual(robust.EXPERT_MIN_REL,original.EXPERT_MIN_REL)
        self.assertEqual(robust.EXPERT_TEMPERATURE,original.EXPERT_TEMPERATURE)

    def test_disabled_loss_reproduces_original_gate_through_tail_and_warmup(self):
        original=load_strategy_from_file(ORIGINAL)
        disabled=load_strategy_from_file(VARIANT);disabled.EXPERT_HUBER=False
        for i in range(1000):
            now=i*100000
            mid=100+(i%17)*3
            base,alt=(i%11)-5,(i%3)-1
            self.assertEqual(original._transfer(now,mid,base,alt),disabled._transfer(now,mid,base,alt))
            for name in ['expert_loss0','expert_loss1','expert_weight','transfer_count','transfer_pending','skill_gain']:
                self.assertEqual(getattr(original,name),getattr(disabled,name))


if __name__=='__main__':unittest.main()
