"""Engine contracts and causal calibration boundaries, no alpha claim."""
import ast
import importlib.util
from pathlib import Path
import tempfile
import unittest
from types import SimpleNamespace

from simulator.models import OrderRequest, OrderStatus, OrderType, Side
from simulator.simulator import ExchangeSimulator, SimulationConfig

HERE=Path(__file__).resolve().parent


def load(name):
    spec=importlib.util.spec_from_file_location('ioc_'+name,HERE/(name+'.py'))
    m=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


m=load('strategy')
c=load('calibrate')
HEADER='Time,Operation,OrderId,Side,Volume,Price,Lifespan\n'


def replay(tape, script=None, configure=None):
    strategy=m.CostGatedIOC()
    if configure:
        configure(strategy)
    trace=[]
    public,private=strategy.on_order_book_change,strategy.on_private_order_update
    engine=ExchangeSimulator(strategy,SimulationConfig(order_accept_delay_ms=5,public_depth=20,
        max_position=100,max_potential_position=1000,position_breach_penalty_per_second=10000))

    def check():
        assert (strategy.inventory,strategy.cash)==(engine._inventory,engine._cash)
        assert len(strategy.orders)<=1
        assert strategy.inventory+strategy.reserved(Side.BUY)<=strategy.hard_limit
        assert strategy.inventory-strategy.reserved(Side.SELL)>=-strategy.hard_limit

    def on_public(snapshot,trades):
        if script:
            script(strategy,engine,snapshot)
        else:
            public(snapshot,trades)
        check()

    def on_private(event):
        trace.append((event.timestamp_us,event.status,event.filled_quantity,event.remaining_quantity))
        private(event)
        check()

    strategy.on_order_book_change=on_public
    strategy.on_private_order_update=on_private
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'tape.csv'
        path.write_text(HEADER+tape)
        result=engine.run(path)
    check()
    assert result.breach_penalty==0
    return strategy,engine,result,trace


class EngineContracts(unittest.TestCase):
    def test_partial_cancel_residual_then_new_order_no_deadlock(self):
        def script(s,e,b):
            if b.timestamp_us==1000:
                s.submit(Side.BUY,102,5,'entry')
                self.assertIsNone(s.submit(Side.SELL,100,1,'entry'))
                self.assertEqual(s.reserved(Side.BUY),5)
            if b.timestamp_us==20000:
                self.assertFalse(s.orders)
                self.assertEqual(s.inventory,3)
                s.submit(Side.SELL,100,3,'exit')
        s,e,r,trace=replay('0,Insert,b,B,10,100,G\n0.001,Insert,a,A,3,102,G\n0.020,Cancel,x,,,,\n0.030,Cancel,x,,,,\n',script)
        self.assertEqual((r.inventory,r.cash),(0,-6))
        self.assertEqual([x[1] for x in trace],[OrderStatus.ACCEPTED,OrderStatus.PARTIALLY_FILLED,
            OrderStatus.CANCELED,OrderStatus.ACCEPTED,OrderStatus.FILLED])
        self.assertFalse(s.orders)

    def test_unfilled_and_rejected_release_reservations(self):
        def script(s,e,b):
            if b.timestamp_us==1000:
                s.submit(Side.BUY,101,1,'entry')
            if b.timestamp_us==20000:
                self.assertFalse(s.orders)
                s.hard_limit=1100  # rejection-only test, no fill above H=90
                s.submit(Side.BUY,102,1001,'entry')
        s,e,r,trace=replay('0,Insert,b,B,10,100,G\n0.001,Insert,a,A,3,102,G\n0.020,Cancel,x,,,,\n0.030,Cancel,x,,,,\n',script)
        self.assertEqual([x[1] for x in trace],[OrderStatus.ACCEPTED,OrderStatus.CANCELED,OrderStatus.REJECTED])
        self.assertFalse(s.orders)
        self.assertEqual((r.pnl,r.traded_volume),(0,0))

    def test_price_drift_during_latency_no_assumed_fill(self):
        def script(s,e,b):
            if b.timestamp_us==1000:
                s.submit(Side.BUY,102,1,'entry')
        s,e,r,trace=replay('0,Insert,b,B,10,100,G\n0.001,Insert,a,A,1,102,G\n0.002,Cancel,a,,,,\n0.003,Insert,new,A,1,104,G\n0.010,Cancel,x,,,,\n',script)
        self.assertEqual((r.inventory,r.traded_volume),(0,0))
        self.assertEqual(trace[-1][1],OrderStatus.CANCELED)

    def test_own_opposite_is_skipped(self):
        def script(s,e,b):
            if b.timestamp_us==1000:
                e.submit_order(OrderRequest(side=Side.SELL,price=101,quantity=2,order_type=OrderType.LIMIT))
            if b.timestamp_us==10000:
                s.submit(Side.BUY,102,1,'entry')
        s,e,r,trace=replay('0,Insert,b,B,10,100,G\n0.001,Insert,a,A,3,102,G\n0.010,Cancel,x,,,,\n0.020,Cancel,x,,,,\n',script)
        self.assertEqual((r.inventory,r.cash),(1,-102))
        self.assertEqual(e.book.resting_user_quantity(Side.SELL),2)

    def test_sparse_callbacks_fill_before_public_and_eof_drain(self):
        def script(s,e,b):
            if b.timestamp_us==1000:
                s.submit(Side.BUY,102,1,'entry')
                self.assertEqual(s.reserved(Side.BUY),1)
        s,e,r,trace=replay('0,Insert,b,B,10,100,G\n0.001,Insert,a,A,3,102,G\n',script)
        self.assertEqual(trace[0][0],6000)
        self.assertEqual(trace[-1][0],6000)
        self.assertEqual((r.inventory,r.pnl),(1,-2))
        self.assertEqual(s.opened_us,6000)
        self.assertFalse(s.orders)

    def test_fixed_horizon_exit_first_available_callback(self):
        def configure(s):
            s.enabled=True
            s.mapping=(None,None,None,None,(10,0,2,100))
        s,e,r,trace=replay('0,Insert,b,B,20,100,G\n0.001,Insert,a,A,1,102,G\n0.010,Cancel,x,,,,\n0.100,Cancel,x,,,,\n0.300,Cancel,x,,,,\n',configure=configure)
        self.assertEqual((r.inventory,r.cash,r.pnl),(0,-2,-2))
        self.assertEqual([x[0] for x in trace if x[1]==OrderStatus.FILLED],[6000,305000])
        self.assertEqual(s.stats['exit_sends'],1)
        self.assertIsNone(s.opened_us)

    def test_failed_exit_retries_without_new_speculation(self):
        def configure(s):
            s.enabled=True
            s.mapping=(None,None,None,None,(10,0,2,100))
        s,e,r,trace=replay('0,Insert,b,B,20,100,G\n0.001,Insert,a,A,1,102,G\n0.010,Cancel,x,,,,\n0.300,Cancel,x,,,,\n0.301,Cancel,b,,,,\n0.302,Insert,lower,B,20,99,G\n0.310,Cancel,x,,,,\n',configure=configure)
        self.assertEqual((r.inventory,r.cash),(0,-3))
        self.assertEqual(s.stats['entry_sends'],1)
        self.assertEqual(s.stats['exit_sends'],2)
        self.assertEqual(s.stats['canceled'],1)
        self.assertFalse(s.orders)

    def test_sell_accounting_and_capacity(self):
        def script(s,e,b):
            if b.timestamp_us==1000:
                s.hard_limit=1
                s.submit(Side.SELL,100,4,'entry')
                self.assertEqual(s.reserved(Side.SELL),1)
                self.assertEqual(s.capacity(Side.SELL),0)
        s,e,r,trace=replay('0,Insert,b,B,10,100,G\n0.001,Insert,a,A,3,102,G\n',script)
        self.assertEqual((r.inventory,r.cash),(-1,100))

    def test_empty_book_abstains_and_default_disabled(self):
        s,e,r,trace=replay('0,Insert,b,B,10,100,G\n0.001,Insert,a,A,1,102,G\n0.100,Cancel,b,,,,\n')
        self.assertEqual((r.traded_volume,s.stats['sends']),(0,0))


class CalibrationContracts(unittest.TestCase):
    def test_tick_units_and_spread_cost_counted_once(self):
        s=m.CostGatedIOC()
        s.mapping=(None,None,None,None,(3,2,2,100))
        self.assertEqual(s.predicted_edge(0.9,2),1)
        self.assertEqual(s.predicted_edge(0.9,3),0)
        self.assertIsNone(s.predicted_edge(0,2))
        self.assertEqual([m.bucket(x) for x in [-1,-0.6,-0.2,0.2,0.6,1]],[0,1,2,3,4,4])

    def test_labels_purge_missing_and_no_future_mid(self):
        # The quote at exactly activation time changes AFTER the action.
        o=SimpleNamespace(times=[0,5000,10000,255000,260000,300000],
            bids=[100,101,101,104,104,999],asks=[102,103,103,106,106,1001],
            scores=[0.8]*6)
        report=c.summarize(o,0,260000)
        row=report['buckets'][4]
        self.assertEqual(row['prospective_sides'],1)
        self.assertEqual(row['entry_fillable'],1)
        self.assertEqual(row['post_latency_mid_ticks'],3)
        self.assertEqual(row['executable_return_ticks'],2)
        self.assertEqual(row['paired_cost_ticks'],1)
        self.assertFalse(report['pass_train_gate'])  # fewer than 100 labels
        self.assertEqual(c.summarize(o,0,259999)['sampled_decisions'],0)
        o.bids[2]=float('nan')
        # At horizon a fresh valid book exists; no fabricated interpolation needed.
        self.assertEqual(c.summarize(o,0,260000)['buckets'][4]['entry_fillable'],1)
        o.bids[3]=float('nan')
        self.assertEqual(c.summarize(o,0,260000)['missing_or_purged_labels'],1)

    def test_submission_shape_and_allowed_imports(self):
        tree=ast.parse((HERE/'strategy.py').read_text())
        classes=[n for n in tree.body if isinstance(n,ast.ClassDef)]
        self.assertEqual(len(classes),1)
        for node in ast.walk(tree):
            if isinstance(node,ast.Import):
                self.fail('Unexpected import')
            if isinstance(node,ast.ImportFrom):
                self.assertIn(node.module,('simulator.models','simulator.strategy'))
        self.assertLess((HERE/'strategy.py').stat().st_size,1024*1024)


if __name__=='__main__':
    unittest.main(verbosity=2)
