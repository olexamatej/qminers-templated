import importlib.util
from pathlib import Path
import unittest
from simulator.models import BookOrderView,OrderBookSnapshot,OrderStatus,PrivateOrderEvent,Side
from simulator.strategy import StrategyContext

def load():
    spec=importlib.util.spec_from_file_location('qi_test',Path(__file__).with_name('strategy.py'))
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
class GateTests(unittest.TestCase):
    def setUp(self):
        self.m=load();self.s=self.m.QIMaker();self.sent=[];self.cancels=[]
        def send(req):self.sent.append(req);return f'u{len(self.sent)}'
        self.s._attach_context(StrategyContext(send,self.cancels.append,lambda *a:None,lambda:0))
    def snapshot(self,bq,aq):
        return OrderBookSnapshot(0,[BookOrderView('b',Side.BUY,100,bq,'market')],[BookOrderView('a',Side.SELL,102,aq,'market')])
    def event(self,oid,status,remaining=1,filled=0,price=None):
        self.s.on_private_order_update(PrivateOrderEvent(timestamp_us=0,order_id=oid,status=status,remaining_quantity=remaining,filled_quantity=filled,fill_price=price))
    def test_gate_hysteresis_pending_and_reservation(self):
        self.m.TAU_OFF=-.5;self.m.TAU_ADD=.2
        self.s.on_order_book_change(self.snapshot(30,10),[])
        self.assertEqual(len(self.sent),1);self.assertEqual(self.sent[0].side,Side.BUY)
        self.s.on_order_book_change(self.snapshot(30,10),[]);self.assertEqual(len(self.sent),1)
        self.event('u1',OrderStatus.ACCEPTED)
        self.s.on_order_book_change(self.snapshot(10,10),[])
        self.assertEqual(self.cancels,[]) # band keeps existing, prevents ask join
        self.s.on_order_book_change(self.snapshot(1,10),[])
        self.assertEqual(self.cancels,['u1'])
        self.assertEqual(self.s.reserved(Side.BUY),1)
        self.s.on_order_book_change(self.snapshot(1,10),[]);self.assertEqual(self.cancels,['u1'])
        self.event('u1',OrderStatus.FILLED,0,1,100)
        self.event('u1',OrderStatus.REJECTED)
        self.assertEqual(self.s.inventory,1);self.assertEqual(self.s.cash,-100);self.assertNotIn('u1',self.s.orders)
    def test_own_only_top_does_not_create_pressure(self):
        self.m.TAU_OFF=-.5;self.m.TAU_ADD=.2
        snap=self.snapshot(10,10)
        snap.bids.insert(0,BookOrderView('own',Side.BUY,101,100000,'user'))
        self.s.on_order_book_change(snap,[])
        self.assertEqual(self.sent,[])
    def test_empty_unknown_cancels_and_cap(self):
        self.m.QI_ENABLED=False
        self.s.inventory=90
        self.s.on_order_book_change(self.snapshot(10,10),[])
        self.assertEqual([r.side for r in self.sent],[Side.SELL])
        self.event('u1',OrderStatus.ACCEPTED)
        self.s.on_order_book_change(OrderBookSnapshot(0,[],[]),[])
        self.assertEqual(self.cancels,['u1'])
    def test_partial_fills_rejected_cancel_preserves_residual(self):
        self.m.QI_ENABLED=False;self.s.quantity=3
        self.s.on_order_book_change(self.snapshot(10,10),[])
        self.event('u1',OrderStatus.ACCEPTED,3)
        self.event('u1',OrderStatus.PARTIALLY_FILLED,2,1,100)
        self.event('u1',OrderStatus.PARTIALLY_FILLED,1,1,100)
        self.assertEqual(self.s.inventory,2);self.assertEqual(self.s.cash,-200)
        self.s._cancel('u1',self.s.orders['u1']);self.event('u1',OrderStatus.REJECTED,1)
        self.assertEqual(self.s.reserved(Side.BUY),1);self.assertFalse(self.s.orders['u1']['cancel_pending'])
        self.event('u1',OrderStatus.CANCELED,1)
        self.assertEqual(self.s.reserved(Side.BUY),0)
if __name__=='__main__':unittest.main()
