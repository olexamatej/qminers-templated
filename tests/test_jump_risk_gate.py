"""Behavioral checks for research jump gate and its causalfit contract."""
import importlib.util
from pathlib import Path
from types import SimpleNamespace as NS
import unittest

import numpy as np

from experiment_tools.evaluation import resolve_fit, EvaluationSpec
from simulator.main import load_strategy_from_file
from simulator.models import OrderType, Side

ROOT = Path(__file__).resolve().parents[1]
VARIANTS = ROOT/'experiments/r2-20261107-211500z-jump-risk/variants'


def callback(name, flow=0, now=1_000_000, seed=None):
    s = load_strategy_from_file(VARIANTS/(name+'.py'))
    s.COEF = (0.,)*25
    s.INTERCEPT = 0.
    s.CAL_MODE = 0
    s.TAKE_TH = 0
    if seed is not None:
        s.JUMP_NULL_SEED = seed
    sent=[]
    s.send_order=lambda o: (sent.append(o) or str(len(sent)))
    s.cancel_order=lambda oid: None
    book=NS(timestamp_us=now,
            bids=[NS(owner='market',price=100,quantity=1000)],
            asks=[NS(owner='market',price=101,quantity=1000)])
    trades=[] if not flow else [NS(taker_owner='market',book_side='ask' if flow>0 else 'bid',quantity=abs(flow))]
    s.on_order_book_change(book,trades)
    return s,{o.side:o.price for o in sent if o.order_type==OrderType.LIMIT}


class JumpRiskGateTest(unittest.TestCase):
    def test_same_policy_below_threshold(self):
        _, base=callback('baseline',506)
        _, gate=callback('flow-edge',506)
        self.assertEqual(base,gate)

    def test_gate_moves_only_vulnerable_quote_one_tick(self):
        for flow,side in [(507,Side.SELL),(-507,Side.BUY)]:
            _,base=callback('baseline',flow)
            _,gate=callback('flow-edge',flow)
            self.assertEqual(gate[side],base[side]+(1 if side==Side.SELL else -1))
            other=Side.BUY if side==Side.SELL else Side.SELL
            self.assertEqual(gate[other],base[other])

    def test_alarm_expires_at_100ms_boundary(self):
        s,_=callback('flow-edge',507)
        sent=[]
        s.send_order=lambda o:(sent.append(o) or 'new'+str(len(sent)))
        book=NS(timestamp_us=1_100_000,bids=[NS(owner='market',price=100,quantity=1000)],
                asks=[NS(owner='market',price=101,quantity=1000)])
        s.on_order_book_change(book,[])
        self.assertEqual(s.cf-s.ev_f[s.fp[0]-1],0)
        self.assertTrue(any(o.side==Side.SELL and o.price==101 for o in sent))

    def test_hb25_refit_contract_is_preserved(self):
        for name in ['baseline','flow-edge','same-time-null']:
            self.assertEqual(resolve_fit((VARIANTS/(name+'.py')).read_text(),EvaluationSpec()),'hb25-ols-v1')

    def test_null_seed_changes_real_quoted_side(self):
        a=[callback('same-time-null',600,1_000_000+k*100_000,73129)[1] for k in range(20)]
        b=[callback('same-time-null',600,1_000_000+k*100_000,73130)[1] for k in range(20)]
        self.assertNotEqual(a,b)
        self.assertEqual(a,[callback('same-time-null',600,1_000_000+k*100_000,73129)[1] for k in range(20)])

    def test_trailing_index_does_not_read_future_duplicate(self):
        path=ROOT/'research/r2_jump_risk_20261107/diagnose.py'
        spec=importlib.util.spec_from_file_location('jump_diagnose',path)
        module=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        t=np.array([0,100_000,100_000,200_000])
        self.assertEqual(module.past_indices(t,100_000).tolist(),[-1,0,0,2])


if __name__=='__main__':
    unittest.main()
