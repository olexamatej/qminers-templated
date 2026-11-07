"""Causal markout maturity and execution-feedback checks without tape measurements."""
import importlib.util
from pathlib import Path
import unittest

from experiment_tools.evaluation import EvaluationSpec, resolve_fit
from simulator.models import PrivateOrderEvent, OrderStatus

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('fill_feedback', HERE/'strategy.py')
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def policy():
    s=module.HybridTakeReplace()
    s.FB_GAIN=1.0
    s.FB_MEMORY_LOTS=500
    return s


class FeedbackTests(unittest.TestCase):
    def test_feature_contract(self):
        self.assertEqual(resolve_fit((HERE/'strategy.py').read_text(),EvaluationSpec()),'hb25-ols-v1')
        self.assertEqual(module.HybridTakeReplace.FB_GAIN,0.0)

    def test_label_never_used_before_maturity(self):
        s=policy()
        s._feedback_update(0,100)
        s._feedback_fill(0,1,101,500)
        s._feedback_update(999_999,98)
        self.assertEqual(s.fb_lots,[0,0])
        s._feedback_update(1_000_001,200)
        # Target was before this callback; the 200-tick endpoint must not leak backward.
        self.assertEqual(s.fb_lots,[500,0])
        self.assertEqual(s.fb_mean,[-1.5,0])
        self.assertEqual(s._feedback_edge(1),1.0)

    def test_exact_boundary_uses_current_observation_and_sell_sign(self):
        s=policy()
        s._feedback_update(0,100)
        s._feedback_fill(0,-1,100,500)
        s._feedback_update(1_000_000,102)
        self.assertEqual(s.fb_mean,[0,-1])
        self.assertEqual(s._feedback_edge(-1),1.0)

    def test_evidence_threshold_reduction_scope_and_cap(self):
        s=policy()
        s.fb_mean=[-10,-10]
        s.fb_lots=[499,500]
        self.assertEqual(s._feedback_edge(1),0)
        self.assertEqual(s._feedback_edge(-1),1)
        s.inv=20
        self.assertEqual(s._feedback_edge(-1),0)
        s.FB_INCREASING_ONLY=False
        self.assertEqual(s._feedback_edge(-1),1)

    def test_queue_is_bounded_and_compaction_keeps_pending(self):
        s=policy()
        s.FB_MAX_PENDING=2
        for _ in range(3):s._feedback_fill(0,1,100,1)
        self.assertEqual(len(s.fb_queue),2)
        self.assertEqual(s.fb_dropped,1)
        s.FB_MAX_PENDING=8192
        for _ in range(1030):s._feedback_fill(0,1,100,1)
        s._feedback_fill(2_000_000,1,100,1)
        s._feedback_update(1_000_000,100)
        self.assertEqual(len(s.fb_queue),1)
        self.assertEqual(s.fb_queue[0][0],3_000_000)

    def test_private_partial_fill_preserves_inventory_and_ignores_takes(self):
        s=policy();s.FILL_GUARD=False
        s.orders['quote']=[1,100,10,1,0]
        s.orders['take']=[-1,101,10,1,module._TAKE]
        for oid in ('quote','take'):
            s.on_private_order_update(PrivateOrderEvent(order_id=oid,status=OrderStatus.PARTIALLY_FILLED,
                timestamp_us=1,filled_quantity=2,remaining_quantity=8,fill_price=100))
        self.assertEqual(s.inv,0)
        self.assertEqual(s.orders['quote'][2],8)
        self.assertEqual(s.orders['take'][2],8)
        self.assertEqual(s.fb_queue,[(1_000_001,1,100,2)])

if __name__=='__main__':unittest.main()
