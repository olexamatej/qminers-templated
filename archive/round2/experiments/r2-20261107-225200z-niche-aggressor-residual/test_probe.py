import tempfile
import unittest
from pathlib import Path
from simulator.models import BookOrderView, OrderBookSnapshot, Side, Trade, OrderRequest, OrderType
from simulator.strategy import BaseStrategy
from simulator.simulator import ExchangeSimulator, SimulationConfig
from probe import detect


class PublicJoinTests(unittest.TestCase):
    def test_passive_reveal_and_ioc_are_not_residual(self):
        bid = BookOrderView('8', Side.BUY, 100, 20, 'market')
        ask = BookOrderView('3', Side.SELL, 102, 10, 'market')
        snapshot = OrderBookSnapshot(1000, [bid], [ask])
        trade = Trade(timestamp_us=1000, price=101, quantity=10, taker_order_id='9',
                      maker_order_id='2', taker_owner='market', maker_owner='market', book_side='ask')
        rows, ids, mx = detect(snapshot, [trade], set(), 7)
        self.assertEqual([r[1] for r in rows], [0,2])
        self.assertFalse(any(r[1] == 1 for r in rows))
        self.assertEqual(detect(snapshot,[trade],ids,mx)[0], [])

    def test_native_match_then_rest_same_callback(self):
        class Observe(BaseStrategy):
            def __init__(self):
                super().__init__()
                self.prev=set()
                self.mx=-1
                self.rows=[]
                self.matches=[]
            def on_order_book_change(self,snapshot,trades):
                rows,self.prev,self.mx=detect(snapshot,trades,self.prev,self.mx)
                self.rows.extend((snapshot.timestamp_us,)+r for r in rows)
                self.matches.extend(trades)
            def on_private_order_update(self,event):
                raise AssertionError('no actions')
        with tempfile.TemporaryDirectory(prefix='aggressor-synthetic-') as d:
            p=Path(d)/'tiny.csv'
            p.write_text('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n'
                         '0.001,Insert,1,B,100,99,G\n'
                         '0.002,Insert,2,A,10,101,G\n'
                         '0.003,Insert,3,A,100,103,G\n'
                         '0.004,Insert,4,B,25,101,G\n'
                         '0.005,Insert,5,A,30,101,F\n')
            s=Observe()
            result=ExchangeSimulator(s,SimulationConfig(public_depth=20)).run(p)
            sweeps=[r for r in s.rows if r[2]==1]
            self.assertEqual(sweeps,[(4000,1,1,101,15,10)])
            self.assertEqual(s.matches[0].taker_order_id,'4')
            self.assertEqual(s.matches[0].maker_order_id,'2')
            self.assertEqual(result.fills,0)
            self.assertFalse(any(r[0]==5000 and r[2]==1 for r in s.rows))

    def test_own_quote_can_create_residual_absent_in_no_action_book(self):
        class Quoter(BaseStrategy):
            def __init__(self):
                super().__init__()
                self.sent=False
                self.prev=set()
                self.mx=-1
                self.rows=[]
                self.matches=[]
            def on_order_book_change(self,snapshot,trades):
                rows,self.prev,self.mx=detect(snapshot,trades,self.prev,self.mx)
                self.rows.extend(rows)
                self.matches.extend(trades)
                if snapshot.bids and snapshot.asks and not self.sent:
                    self.sent=True
                    self.send_order(OrderRequest(side=Side.SELL,price=101,quantity=10,order_type=OrderType.LIMIT))
            def on_private_order_update(self,event):
                pass
        with tempfile.TemporaryDirectory(prefix='aggressor-own-maker-') as d:
            p=Path(d)/'tiny.csv'
            p.write_text('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n'
                         '0.001,Insert,1,B,100,99,G\n'
                         '0.002,Insert,2,A,100,103,G\n'
                         '0.008,Insert,3,B,25,101,G\n')
            s=Quoter()
            ExchangeSimulator(s,SimulationConfig(public_depth=20,order_accept_delay_ms=5)).run(p)
            self.assertEqual([r for r in s.rows if r[1]==1],[(1,1,101,15,10)])
            self.assertEqual(s.matches[0].maker_owner,'user')
            self.assertEqual(s.matches[0].taker_owner,'market')

if __name__=='__main__':
    unittest.main()
