import unittest
from types import SimpleNamespace as N
from shadow import Probe

def book(bids=(),asks=()):
 def orders(rows):return [N(order_id=k,price=p,quantity=q,owner='market') for k,p,q in rows]
 return N(bids=orders(bids),asks=orders(asks))
class ShadowTests(unittest.TestCase):
 def test_fifo_cancel_partial_and_cancel_flight(self):
  p=Probe(1,100,0);s=book([('old',100,50)])
  p.activate(s);p.event(6000,'Insert','sell',-1,100,60,s)
  self.assertEqual(p.quantity,90)
  p.event(259999,'Insert','late',-1,100,20,s)
  self.assertEqual(p.quantity,70)
  p.event(260000,'Insert','too-late',-1,100,100,s)
  self.assertEqual(p.quantity,70);self.assertEqual(p.value(102),60)
 def test_cancel_removes_only_ahead_and_same_price_joins_behind(self):
  p=Probe(1,100,0);s=book([('a',100,60)])
  p.activate(s);p.event(6000,'Cancel','a',0,0,0,s)
  p.event(7000,'Insert','new',1,100,999,book([('new',100,999)]))
  p.event(8000,'Insert','hit',-1,100,30,s)
  self.assertEqual(p.quantity,70)
 def test_better_price_arrival_is_ahead(self):
  p=Probe(-1,102,0);p.activate(book())
  p.event(6000,'Insert','a',-1,101,40,book(asks=[('a',101,40)]))
  p.event(7000,'Insert','buy',1,102,50,book())
  self.assertEqual(p.quantity,90);self.assertEqual(p.value(100),20)
 def test_improved_probe_fills_on_previously_unexecuted_ioc(self):
  touch=Probe(1,100,0);improve=Probe(1,101,0);s=book([('a',100,50)],[('b',103,100)])
  for p in (touch,improve):p.activate(s);p.event(6000,'Insert','ioc',-1,101,20,s)
  self.assertEqual(touch.quantity,100);self.assertEqual(improve.quantity,80)
 def test_activation_crosses_at_resting_price(self):
  p=Probe(1,102,0);p.activate(book(asks=[('a',101,20),('b',102,40)]))
  self.assertEqual(p.quantity,40);self.assertEqual(p.value(103),80)
 def test_unfilled_is_zero(self):
  p=Probe(1,100,0);p.activate(book());self.assertEqual(p.value(20),0)

class NativeParityTests(unittest.TestCase):
 def test_touch_and_improve_match_native_fills_with_latency_and_cancel(self):
  import tempfile
  from pathlib import Path
  from simulator.strategy import BaseStrategy
  from simulator.models import OrderRequest,Side,OrderType
  from simulator.simulator import ExchangeSimulator,SimulationConfig
  self.assertEqual(ExchangeSimulator.__module__,'simulator._engine_native')
  class Actual(BaseStrategy):
   def __init__(self,price):super().__init__();self.price=price;self.oid=None;self.cancelled=False;self.fills=[]
   def on_order_book_change(self,s,trades):
    if s.timestamp_us==10000:
     self.oid=self.send_order(OrderRequest(side=Side.BUY,price=self.price,quantity=100,order_type=OrderType.LIMIT))
    if s.timestamp_us==265000 and not self.cancelled:
     self.cancel_order(self.oid);self.cancelled=True
   def on_private_order_update(self,e):
    if e.filled_quantity:self.fills.append((e.timestamp_us,e.fill_price,e.filled_quantity))
  tape='Time,Operation,OrderId,Side,Volume,Price,Lifespan\n0,Insert,1,B,50,100,G\n0,Insert,2,A,100,103,G\n.01,Insert,3,B,1,90,G\n.015,Insert,4,A,20,101,F\n.02,Cancel,1,,,,\n.03,Insert,5,A,10,100,F\n.265,Insert,6,B,1,90,G\n.269,Insert,7,A,10,100,F\n.270,Insert,8,A,100,100,F\n.3,Insert,9,B,1,90,G\n'
  config=SimulationConfig(public_depth=20,max_position=100,max_potential_position=1000,position_breach_penalty_per_second=10000,order_accept_delay_ms=5)
  with tempfile.TemporaryDirectory() as d:
   path=Path(d)/'tape.csv';path.write_text(tape)
   for price in (100,101):
    actual=Actual(price);ExchangeSimulator(actual,config).run(path)
    p=Probe(1,price,10000);s=book([('1',100,50)],[('2',103,100)])
    p.activate(s)
    for t,op,oid,side,px,q in [(15000,'Insert','4',-1,101,20),(20000,'Cancel','1',0,0,0),(30000,'Insert','5',-1,100,10),(269000,'Insert','7',-1,100,10),(270000,'Insert','8',-1,100,100)]:
     p.event(t,op,oid,side,px,q,s)
    self.assertEqual(p.fills,actual.fills)

if __name__=='__main__':unittest.main()
