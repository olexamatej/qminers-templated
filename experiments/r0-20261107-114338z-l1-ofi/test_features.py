import math
import unittest
from types import SimpleNamespace as N
from features import FlowFeature, market_top


def snap(t=0,b=100,B=10,a=102,A=20,own=False):
    bids=[] if b is None else [N(price=b,quantity=B//2,owner='market'),N(price=b,quantity=B-B//2,owner='market')]
    asks=[] if a is None else [N(price=a,quantity=A,owner='market')]
    if own: bids.insert(0,N(price=101,quantity=999,owner='user'))
    return N(timestamp_us=t,bids=bids,asks=asks)


def trade(side,q=4,maker='market',taker='market'):
    return N(book_side=side,quantity=q,maker_owner=maker,taker_owner=taker)


class FeaturesTest(unittest.TestCase):
    def test_all_bid_ask_directions_and_same_price(self):
        cases=[(dict(b=101,B=12),12),(dict(b=99,B=12),-10),(dict(B=12),2),
               (dict(a=103,A=25),20),(dict(a=101,A=25),-25),(dict(A=25),-5)]
        for args,expected in cases:
            with self.subTest(args=args):
                f=FlowFeature(); f.update(snap(),[]); f.update(snap(**args),[])
                self.assertEqual(f.impulse,expected)

    def test_level_aggregation_own_filter_and_zero_dt(self):
        f=FlowFeature();f.update(snap(),[])
        self.assertEqual(market_top(snap(own=True).bids),(100,10))
        f.update(snap(own=True),[]);self.assertEqual(f.impulse,0)
        f.update(snap(B=13),[]);self.assertEqual(f.total,3)
        self.assertEqual(f.depth,15) # no synthetic 1ms decay
        f.update(snap(B=15),[]);self.assertEqual(f.total,5)

    def test_empty_reset_recovery_and_aging(self):
        f=FlowFeature(tau_us=1000000);f.update(snap(),[]);f.update(snap(B=15),[])
        self.assertEqual(f.total,5)
        f.update(snap(t=1000000,b=None),[])
        self.assertAlmostEqual(f.total,5/math.e);self.assertIsNone(f.previous)
        f.update(snap(t=2000000,b=99,B=8),[])
        self.assertEqual(f.impulse,0);self.assertAlmostEqual(f.total,5/math.e**2)

    def test_trade_signs_multimatch_and_both_owner_filters(self):
        f=FlowFeature('trade',1000000)
        f.update(snap(),[trade('ask',7),trade('ask',3),trade('bid',4),
                         trade('ask',999,maker='user'),trade('bid',999,taker='user')])
        self.assertEqual(f.impulse,6);self.assertEqual(f.total,6)
        f.update(snap(t=1000000),[]);self.assertAlmostEqual(f.total,6/math.e)
        f.update(snap(t=1000000),[trade('bid',2)]);self.assertAlmostEqual(f.total,6/math.e-2)

    def test_trade_impulse_on_empty_side_and_clip(self):
        f=FlowFeature('trade');f.update(snap(b=None),[trade('ask',999)])
        self.assertEqual(f.total,999);self.assertEqual(f.value,0)
        self.assertEqual(f.update(snap(),[]),10)


if __name__=='__main__': unittest.main()
