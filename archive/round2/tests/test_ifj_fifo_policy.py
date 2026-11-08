import ast
from pathlib import Path
from types import SimpleNamespace as NS
import unittest

from simulator.main import load_strategy_from_file

ROOT=Path(__file__).resolve().parents[1]/'experiments/r2-20261107-214000z-ifj-fifo/variants'


def strategy(name='q25-p0p0-g100',sign=1):
    s=load_strategy_from_file(ROOT/(name+'.py'))
    s.inv=0;s.pred=.3*sign;s.b1=101;s.a1=102
    old=100 if sign>0 else 103
    s.orders={'ours':[sign,old,50,1,0]}
    s.fifo_visible={'ours':(old,50,5)}
    s.fifo_now=1_000_000
    sent=[];canceled=[]
    s.send_order=lambda o:(sent.append(o) or 'new'+str(len(sent)))
    s.cancel_order=lambda oid:canceled.append(oid)
    return s,sent,canceled


class FifoPolicy(unittest.TestCase):
    def test_both_sides_keep_existing_id_without_replacement(self):
        for sign,target in [(1,101),(-1,102)]:
            s,sent,canceled=strategy(sign=sign)
            s._side(sign,target)
            self.assertEqual((sent,canceled),([],[]))
            self.assertEqual(s.orders['ours'][3],1)

    def test_disabled_reproduces_parent_actions(self):
        a,sa,ca=strategy('disabled');b,sb,cb=strategy('baseline')
        a._side(1,101);b._side(1,101)
        self.assertEqual(sa,sb);self.assertEqual(ca,cb);self.assertEqual(a.orders,b.orders)

    def test_unknown_queue_and_remaining_mismatch_do_not_retain(self):
        for visible in [{},{'ours':(100,49,0)},{'ours':(99,50,0)}]:
            s,_,c=strategy();s.fifo_visible=visible;s._side(1,101)
            self.assertEqual(c,['ours'])

    def test_queue_limit_and_toxic_forecast_cancel(self):
        for attr,value in [('fifo_visible',{'ours':(100,50,26)}),('pred',-.01)]:
            s,_,c=strategy();setattr(s,attr,value);s._side(1,101)
            self.assertEqual(c,['ours'])

    def test_expiry_is_not_renewed(self):
        s,sent,c=strategy();s._side(1,101)
        s.fifo_now+=100_001;s._side(1,101)
        self.assertEqual(c,['ours']);self.assertEqual(s.orders['ours'][3],2)
        self.assertEqual(s.fifo_since['ours'],1_000_000)
        self.assertTrue(sent)

    def test_zero_target_gate_ro_unwind_or_risk_cancel(self):
        for field,value in [('gated',True),('ro',True),('unwind_id','u'),('inv',60),('inv',100),('QUOTE',0)]:
            s,_,c=strategy();setattr(s,field,value);s._side(1,101)
            self.assertEqual(c,['ours'],field)
        s,sent,c=strategy();s._side(1,0)
        self.assertEqual(c,['ours']);self.assertEqual(sent,[])

    def test_pending_or_cancel_sent_are_never_revived(self):
        s,_,c=strategy();s.orders['ours'][3]=0;s._side(1,101)
        self.assertEqual(c,['ours'])
        s,_,c=strategy();s.orders['ours'][3]=2;s._side(1,101)
        self.assertEqual(s.orders['ours'][3],2);self.assertNotIn('ours',c)

    def test_other_same_side_order_disables_retention(self):
        s,_,c=strategy();s.orders['pending']=[1,99,1,2,0];s._side(1,101)
        self.assertEqual(c,['ours'])

    def test_only_one_conservative_tick_and_original_depth(self):
        for target,best in [(102,101),(99,101),(101,103)]:
            s,_,c=strategy();s.b1=best;s._side(1,target)
            self.assertEqual(c,['ours'])

    def test_visible_fifo_excludes_better_prices_and_includes_earlier_own(self):
        s,_,_=strategy();s.QUOTE=0;s.TAKE_TH=0
        book=NS(timestamp_us=1_000_000,
                bids=[NS(order_id='10',owner='market',price=101,quantity=999),
                      NS(order_id='11',owner='market',price=100,quantity=20),
                      NS(order_id='earlier',owner='user',price=100,quantity=10),
                      NS(order_id='ours',owner='user',price=100,quantity=50),
                      NS(order_id='12',owner='market',price=100,quantity=500)],
                asks=[NS(order_id='13',owner='market',price=102,quantity=999)])
        s.on_order_book_change(book,[])
        self.assertEqual(s.fifo_visible['ours'],(100,50,30))

    def test_forecast_gate_ioc_and_private_lifecycle_are_unchanged(self):
        def methods(name):
            tree=ast.parse((ROOT/(name+'.py')).read_text())
            return {n.name:ast.dump(n,include_attributes=False) for n in ast.walk(tree) if isinstance(n,ast.FunctionDef)}
        a,b=methods('baseline'),methods('q25-p0p0-g100')
        for name in ['_features','_vol','_take','_snipe','_guard','_unwind','on_private_order_update']:
            self.assertEqual(a[name],b[name],name)


if __name__=='__main__':unittest.main()
