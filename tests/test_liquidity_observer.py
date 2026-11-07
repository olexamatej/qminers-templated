from types import SimpleNamespace
import unittest
from experiment_tools.execution_observer import ExecutionObserver
from simulator.models import BookOrderView, OrderBookSnapshot, Side, OrderType, OrderRequest, PrivateOrderEvent, OrderStatus, Trade

class LiquidityObserver(unittest.TestCase):
    def test_actual_roles_modify_retains_age_partial_fill_and_eof_censoring(self):
        now=[0];ids=iter(['rest','cross','live','eof'])
        ctx=SimpleNamespace(now_us=lambda:now[0],submit_order=lambda order:next(ids),
            cancel_order=lambda identifier:None,modify_order=lambda identifier,q:None)
        s=SimpleNamespace(_ctx=ctx,on_private_order_update=lambda event:None,on_order_book_change=lambda book,trades:None)
        observer=ExecutionObserver(s)
        def public(ts,bid,trades=()):
            now[0]=ts
            s.on_order_book_change(OrderBookSnapshot(ts,[BookOrderView('b',Side.BUY,bid,200,'market')],
                [BookOrderView('a',Side.SELL,bid+1,200,'market')]),trades)
        def event(identifier,ts,status,qty=0,remaining=0,price=None):
            now[0]=ts
            s.on_private_order_update(PrivateOrderEvent(timestamp_us=ts,order_id=identifier,status=status,
                filled_quantity=qty,remaining_quantity=remaining,fill_price=price))
        def submit():return ctx.submit_order(OrderRequest(side=Side.BUY,price=100,quantity=10,order_type=OrderType.LIMIT))
        public(0,99)
        rest=submit();cross=submit();live=submit();eof=submit()
        for identifier in [rest,cross,live,eof]:event(identifier,100,OrderStatus.ACCEPTED,remaining=10)
        event(rest,200,OrderStatus.MODIFIED,remaining=8)
        event(rest,300,OrderStatus.PARTIALLY_FILLED,2,6,100)
        event(cross,400,OrderStatus.FILLED,10,0,101)
        event(rest,500,OrderStatus.CANCELED,remaining=6)
        trades=[Trade(timestamp_us=300,price=100,quantity=2,taker_order_id='market-t',maker_order_id=rest,
            taker_owner='market',maker_owner='user',book_side='bid'),
            Trade(timestamp_us=400,price=101,quantity=10,taker_order_id=cross,maker_order_id='market-a',
            taker_owner='user',maker_owner='market',book_side='ask')]
        public(600,102,trades)
        public(1000300,103)
        public(1000301,104)
        public(1000401,105)
        event(eof,2000000,OrderStatus.FILLED,10,0,100)
        data=observer.result()
        self.assertEqual(data['liquidity_markout_1s']['maker']['lots'],2)
        self.assertEqual(data['liquidity_markout_1s']['maker']['volume_weighted_ticks'],3.5)
        self.assertEqual(data['liquidity_markout_1s']['taker']['volume_weighted_ticks'],3.5)
        self.assertEqual(data['fill_markout_1s']['limit']['lots'],12)
        self.assertEqual(data['liquidity_unobserved_lots'],10)
        age=data['queue_residence']
        self.assertEqual(age['maker_fill_age_volume_weighted_us'],200)
        self.assertEqual(age['completed_limit_orders'],3)
        self.assertEqual(age['censored_limit_orders'],1)
        self.assertEqual(age['censored_elapsed_us'],1999900)
        self.assertEqual(age['maker_missing_origin_lots'],0)

if __name__=='__main__':unittest.main()
