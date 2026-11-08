import copy
import importlib.util
import tempfile
import unittest
from pathlib import Path
from simulator.simulator import ExchangeSimulator,SimulationConfig

ROOT=Path(__file__).resolve().parents[1]/'experiments/r2-20261107-230500z-burst-quote-pause/uploads'


def load(name):
    spec=importlib.util.spec_from_file_location('burst_'+name,ROOT/(name+'.py'))
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module.InsertFairMM


BASE=load('baseline');OFF=load('disabled');ON=load('burst20');LATE=load('delayed100')


def recorder(cls):
    class Recorder(cls):
        def __init__(self):
            super().__init__();self.trace=[]
        def send_order(self,request):
            self.trace.append(('send',request.side,request.price,request.quantity,request.order_type));return 'user-'+str(len(self.trace))
        def cancel_order(self,oid):
            self.trace.append(('cancel',oid))
    return Recorder()


class BurstQuotes(unittest.TestCase):
    def test_disabled_preserves_side_orders(self):
        for inv in (-100,-50,0,50,100):
            for sign in (-1,1):
                old,new=recorder(BASE),recorder(OFF)
                for s in (old,new):s.inv=inv;s.now_cb=100;s.orders={'old':[sign,98,10,1,0]};s._side(sign,100)
                self.assertEqual(old.trace,new.trace)
                self.assertEqual(old.orders,new.orders)

    def test_pause_boundaries_and_delayed_control(self):
        for cls,cases in ((ON,[(0,0),(19999,0),(20000,1)]),(LATE,[(99999,1),(100000,0),(119999,0),(120000,1)])):
            for age,expected in cases:
                s=recorder(cls);s.now_cb=age;s.burst_changed_at=[0,0];s._side(1,99)
                self.assertEqual(len(s.trace),expected,(age,cls))

    def test_reducing_part_is_preserved_without_new_opening(self):
        for inv,sign in ((50,-1),(-50,1)):
            s=recorder(ON);s.inv=inv;s.now_cb=1;s.burst_changed_at=[0,0];s._side(sign,100)
            self.assertEqual(s.trace[0][3],50)

    def test_stale_cancel_still_occurs(self):
        s=recorder(ON);s.now_cb=1;s.burst_changed_at=[0,0];s.orders={'old':[1,98,10,1,0]};s._side(1,100)
        self.assertEqual(s.trace,[('cancel','old')]);self.assertEqual(s.orders['old'][3],2)

    def test_cold_start_does_not_pause(self):
        s=recorder(ON);s.now_cb=0;s._side(1,99)
        self.assertEqual(len(s.trace),1)

    def test_disabled_preserves_native_replay_orders_and_account(self):
        observations=[]
        for cls in (BASE,OFF):
            class Trace(cls):
                def __init__(self):super().__init__();self.trace=[]
                def send_order(self,request):
                    self.trace.append(('send',request.side,request.price,request.quantity,request.order_type));return super().send_order(request)
                def cancel_order(self,oid):self.trace.append(('cancel',oid));return super().cancel_order(oid)
            with tempfile.TemporaryDirectory() as d:
                p=Path(d)/'fixture.csv';p.write_text('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n0,Insert,1,B,100,99,G\n0.001,Insert,2,A,100,101,G\n0.003,Insert,3,B,100,100,G\n0.01,Insert,4,A,50,100,F\n0.03,Cancel,3,,,,\n')
                s=Trace();cfg=SimulationConfig(public_depth=20,max_position=100,max_potential_position=1000,position_breach_penalty_per_second=10000,order_accept_delay_ms=5)
                r=ExchangeSimulator(s,cfg).run(p)
                observations.append((s.trace,r.pnl,r.cash,r.inventory,r.fills,r.traded_volume,r.breach_penalty))
        self.assertTrue(observations[0][0]);self.assertEqual(observations[0],observations[1])


if __name__=='__main__':unittest.main()
