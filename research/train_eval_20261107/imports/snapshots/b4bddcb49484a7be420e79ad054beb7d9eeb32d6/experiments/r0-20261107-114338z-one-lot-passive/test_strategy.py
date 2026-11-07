import importlib.util
from pathlib import Path
import tempfile
import unittest
from simulator.main import load_strategy_from_file
from simulator.models import BookOrderView, OrderBookSnapshot, PrivateOrderEvent, OrderStatus, Side
from simulator.strategy import StrategyContext
from simulator.simulator import ExchangeSimulator, SimulationConfig
from harness import SETTINGS, gated_source

ROOT=Path(__file__).resolve().parent

class Tests(unittest.TestCase):
    def setUp(self):
        self.s=load_strategy_from_file(ROOT/'strategy.py')
        self.sent=[];self.cancels=[]
        def send(order):
            self.sent.append(order);return 'u'+str(len(self.sent))
        self.s._attach_context(StrategyContext(send,self.cancels.append,lambda *a:None,lambda:0))
    def book(self,bid=100,ask=102):
        return OrderBookSnapshot(0,[BookOrderView('b',Side.BUY,bid,2,'market')] if bid else [],
                                  [BookOrderView('a',Side.SELL,ask,2,'market')] if ask else [])
    def event(self,oid,status,remaining=1,qty=0,price=None):
        self.s.on_private_order_update(PrivateOrderEvent(timestamp_us=5000,order_id=oid,status=status,
            remaining_quantity=remaining,filled_quantity=qty,fill_price=price))
    def test_pending_same_price_keep_and_cancel_reservation(self):
        self.s.on_order_book_change(self.book(),[])
        self.s.on_order_book_change(self.book(),[])
        self.assertEqual(len(self.sent),2)
        self.assertEqual(self.s.reserved(Side.BUY),1)
        self.event('u1',OrderStatus.ACCEPTED)
        self.s.on_order_book_change(self.book(99,102),[])
        self.assertEqual(self.cancels,['u1'])
        self.assertEqual(self.s.reserved(Side.BUY),1)
        self.s.on_order_book_change(self.book(99,102),[])
        self.assertEqual(len(self.sent),2)
        self.event('u1',OrderStatus.CANCELED)
        self.s.on_order_book_change(self.book(99,102),[])
        self.assertEqual(len(self.sent),3)
    def test_fill_during_cancel_and_late_reject(self):
        self.s.on_order_book_change(self.book(),[]);self.event('u1',OrderStatus.ACCEPTED)
        self.s.on_order_book_change(self.book(None,102),[])
        self.event('u1',OrderStatus.FILLED,remaining=0,qty=1,price=100)
        self.event('u1',OrderStatus.REJECTED,remaining=0)
        self.assertEqual((self.s.inventory,self.s.cash),(1,-100))
        self.assertEqual(self.s.reserved(Side.BUY),0)
    def test_rejected_send_hard_guard_soft_gate_and_crossed(self):
        self.s.inventory=90
        self.s.on_order_book_change(self.book(),[])
        self.assertEqual([o.side for o in self.sent],[Side.SELL])
        self.event('u1',OrderStatus.REJECTED)
        self.assertFalse(self.s.orders)
        self.s.inventory=25;self.s.soft_cap=25
        self.s.on_order_book_change(self.book(),[])
        self.assertEqual(len(self.sent),2)
        self.assertEqual(self.sent[-1].side,Side.SELL)
        self.event('u2',OrderStatus.ACCEPTED)
        self.s.on_order_book_change(self.book(102,100),[])
        self.assertEqual(self.cancels,['u2'])
    def test_fifo_and_real_private_ledger_eof(self):
        tape='''Time,Operation,OrderId,Side,Volume,Price,Lifespan
0,Insert,b,B,2,100,G
0,Insert,a,A,2,102,G
0.006,Cancel,absent,,,,
0.007,Insert,s,A,2,100,F
0.008,Insert,s2,A,1,100,F
'''
        with tempfile.TemporaryDirectory() as d:
            d=Path(d);(d/'t.csv').write_text(tape)
            s=load_strategy_from_file(ROOT/'strategy.py');e=ExchangeSimulator(s,SimulationConfig(**SETTINGS))
            result=e.run(d/'t.csv')
            self.assertEqual(result.inventory,1) # market two-lot queue filled first
            self.assertEqual((s.inventory,s.cash),(result.inventory,result.cash))
            self.assertEqual(result.breach_penalty,0)
    def test_warmup_orders_guard(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'g.py';p.write_text(gated_source((ROOT/'strategy.py').read_text(),10000))
            s=load_strategy_from_file(p)
            s._attach_context(self.s._ctx)
            s.on_order_book_change(self.book(),[])
            self.assertFalse(self.sent)

if __name__=='__main__':unittest.main()
