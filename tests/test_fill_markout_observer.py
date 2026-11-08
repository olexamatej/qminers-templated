from types import SimpleNamespace
import unittest
from experiment_tools.execution_observer import ExecutionObserver
from simulator.models import BookOrderView, OrderBookSnapshot, Side, OrderType, OrderRequest, PrivateOrderEvent, OrderStatus


class FillMarkout(unittest.TestCase):
    def test_same_timestamp_endpoints_volume_weighting_and_eof_exclusion(self):
        now=[0];identifiers=iter(['buy','sell','eof','missing'])
        context=SimpleNamespace(now_us=lambda:now[0],submit_order=lambda order:next(identifiers),
                                cancel_order=lambda identifier:None,modify_order=lambda identifier,qty:None)
        strategy=SimpleNamespace(_ctx=context,on_private_order_update=lambda event:None,
                                 on_order_book_change=lambda snapshot,trades:None)
        observer=ExecutionObserver(strategy)
        def public(ts,bid):
            now[0]=ts
            book=OrderBookSnapshot(ts,[BookOrderView('b',Side.BUY,bid,200,'market')],
                                   [BookOrderView('a',Side.SELL,bid+1,200,'market')])
            strategy.on_order_book_change(book,[])
        def submit(side,qty):
            return context.submit_order(OrderRequest(side=side,price=100,quantity=qty,order_type=OrderType.IOC))
        def fill(identifier,ts,qty,remaining,price):
            now[0]=ts
            strategy.on_private_order_update(PrivateOrderEvent(timestamp_us=ts,order_id=identifier,
                status=OrderStatus.PARTIALLY_FILLED if remaining else OrderStatus.FILLED,
                filled_quantity=qty,remaining_quantity=remaining,fill_price=price))
        public(0,99)
        buy=submit(Side.BUY,10);sell=submit(Side.SELL,20)
        fill(buy,1000,2,8,100);fill(buy,1000,8,0,100);fill(sell,1000,20,0,103)
        public(1001000,103);public(1001000,104)
        self.assertEqual(observer.result()['fill_markout_1s']['ioc']['events'],0)
        public(1001001,130)
        metrics=observer.result()['fill_markout_1s']['ioc']
        self.assertEqual(metrics['events'],3)
        self.assertEqual(metrics['lots'],30)
        self.assertEqual(metrics['volume_weighted_ticks'],.5)
        self.assertEqual(metrics['event_weighted_ticks'],2.5)
        eof=submit(Side.BUY,4);fill(eof,2000000,4,0,100)
        missing=submit(Side.BUY,3);fill(missing,2000000,3,0,None)
        metrics=observer.result()['fill_markout_1s']['ioc']
        self.assertEqual(metrics['unmatured_events'],1)
        self.assertEqual(metrics['unmatured_lots'],4)
        self.assertEqual(metrics['missing_price_lots'],3)
        self.assertEqual(metrics['lots'],30)
        self.assertIsNone(observer.result()['fill_markout_1s']['limit']['volume_weighted_ticks'])


if __name__=='__main__':unittest.main()
