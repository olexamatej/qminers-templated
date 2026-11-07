"""Plan07 adversarial contracts: real engine plus deterministic API races."""
import importlib.util
from pathlib import Path
import tempfile
import unittest
import json
EVIDENCE=[]
from simulator.models import BookOrderView, OrderBookSnapshot, OrderStatus, OrderType, PrivateOrderEvent, Side
from simulator.strategy import StrategyContext
from simulator.simulator import ExchangeSimulator, SimulationConfig

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('candidate', HERE/'strategy.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def setup():
    s=m.InventoryMaker(); requests=[]; cancels=[]; modifies=[]; clock=[0]
    def send(req):
        requests.append(req)
        return 'u'+str(len(requests))
    s._attach_context(StrategyContext(send,cancels.append,lambda oid,q:modifies.append((oid,q)),lambda:clock[0]))
    return s,requests,cancels,modifies,clock

def notify(s,oid,status,remaining=0,filled=0):
    s.on_private_order_update(PrivateOrderEvent(timestamp_us=5000,order_id=oid,status=status,
        remaining_quantity=remaining,filled_quantity=filled,fill_price=100 if filled else None))

def book(bid=100,ask=102,depth=10):
    return OrderBookSnapshot(0,[BookOrderView('b',Side.BUY,bid,depth,'market')],
                             [BookOrderView('a',Side.SELL,ask,depth,'market')])

class Contracts(unittest.TestCase):
    def test_new_vs_existing_capacity_and_modify_latency(self):
        s,req,can,mod,_=setup();s.inventory=85
        oid=s.send_reserved(Side.BUY,100,20,OrderType.LIMIT)
        self.assertEqual(req[-1].quantity,5)
        self.assertEqual(s.capacity_for_new(Side.BUY),0)
        self.assertEqual(s.max_total_remaining_for_existing(oid),5)
        notify(s,oid,OrderStatus.ACCEPTED,5)
        s.reduce_live(oid,2)
        self.assertEqual(s.reserved(Side.BUY),5)
        notify(s,oid,OrderStatus.PARTIALLY_FILLED,1,4)
        notify(s,oid,OrderStatus.REJECTED,1)
        self.assertEqual((s.inventory,s.reserved(Side.BUY)),(89,1))
        self.assertIsNone(s.active_orders[oid]['pending_action'])
        s.cancel_live(oid)
        notify(s,oid,OrderStatus.FILLED,0,1)
        notify(s,oid,OrderStatus.REJECTED)
        self.assertEqual((s.inventory,s.cash),(90,-500))
        self.assertEqual(s.capacity_for_new(Side.BUY),0)
        self.assertIsNone(s.send_reserved(Side.BUY,100,1,OrderType.LIMIT))

    def test_pending_sides_never_net_and_zero_never_sent(self):
        s,req,*_=setup()
        s.send_reserved(Side.BUY,100,90,OrderType.LIMIT)
        s.send_reserved(Side.SELL,102,90,OrderType.LIMIT)
        self.assertEqual((s.capacity_for_new(Side.BUY),s.capacity_for_new(Side.SELL)),(0,0))
        for side in (Side.BUY,Side.SELL):
            self.assertIsNone(s.send_reserved(side,100,0,OrderType.IOC))
            self.assertIsNone(s.send_reserved(side,100,-1,OrderType.LIMIT))
        self.assertEqual(len(req),2)

    def test_participation_discrete_side_off_and_existing_keep(self):
        s,req,can,_,_=setup();s.participation_enabled=True;s.risk_ioc_enabled=False;s.price_skew_enabled=False
        s.inventory=49;s.on_order_book_change(book(),[])
        buy=next(oid for oid,r in s.active_orders.items() if r['side']==Side.BUY)
        notify(s,buy,OrderStatus.ACCEPTED,1)
        self.assertEqual(s.quote_quantity(Side.BUY,buy),1)
        s.inventory=50;s.on_order_book_change(book(),[])
        self.assertEqual(can,[buy])
        self.assertEqual(s.reserved(Side.BUY),1)
        self.assertEqual(s.quote_quantity(Side.BUY),0)

    def test_price_skew_piecewise_pending_and_ablation(self):
        s,*_=setup();s.price_skew_enabled=True;s.inventory=75
        self.assertEqual(s.quote_prices(100,104),(98,102))
        s.inventory=-75
        self.assertEqual(s.quote_prices(100,104),(102,106))
        s.inventory=50
        s.send_reserved(Side.BUY,100,40,OrderType.LIMIT)
        self.assertEqual(s.quote_prices(100,104),(99,103))
        self.assertEqual(s.capacity_for_new(Side.BUY),0)
        s.price_skew_enabled=False
        self.assertEqual(s.quote_prices(100,104),(100,104))
        self.assertGreaterEqual(s.quote_prices(1,2)[0],1)

    def test_valve_cancels_first_reserves_before_maker_and_blocks_duplicates(self):
        s,req,can,_,clock=setup();s.risk_ioc_enabled=True;s.participation_enabled=False
        s.inventory=74
        oid=s.send_reserved(Side.BUY,100,5,OrderType.LIMIT)
        notify(s,oid,OrderStatus.ACCEPTED,5)
        s.on_order_book_change(book(),[])
        self.assertEqual(can,[oid]);self.assertEqual(s.reserved(Side.BUY),5)
        iocs=[r for r in req if r.order_type==OrderType.IOC]
        self.assertEqual(len(iocs),1);self.assertEqual(iocs[0].quantity,2)
        self.assertEqual(s.reserved(Side.SELL),3) # IOC2 + passive1
        clock[0]=100000000
        s.on_order_book_change(book(),[])
        self.assertEqual(len([r for r in req if r.order_type==OrderType.IOC]),1)
        self.assertEqual(s.quote_quantity(Side.BUY,oid),0)

    def test_reducing_residual_prevents_overshoot_and_empty_wide_cost_gate(self):
        for inventory,side in [(76,Side.SELL),(-76,Side.BUY)]:
            s,req,*_=setup();s.inventory=inventory;s.risk_ioc_enabled=True
            s.send_reserved(side,100,26,OrderType.LIMIT)
            s.risk_valve(book().bids,book().asks)
            self.assertFalse(any(r.order_type==OrderType.IOC for r in req))
        for snap in (book(100,110),book(depth=1),OrderBookSnapshot(0,[],book().asks),book(100,104)):
            s,req,*_=setup();s.inventory=80;s.risk_ioc_enabled=True
            if snap.bids and snap.asks and snap.asks[0].price==104:
                s.ioc_max_cost_ticks=1
            s.risk_valve(snap.bids,snap.asks)
            self.assertFalse(req)

    def test_partial_ioc_residual_and_pending_cancel_with_sparse_public(self):
        s,req,*_=setup();s.risk_ioc_enabled=True;s.inventory=80
        s.risk_valve(book().bids,book().asks)
        oid=next(iter(s.active_orders))
        notify(s,oid,OrderStatus.ACCEPTED,2)
        notify(s,oid,OrderStatus.PARTIALLY_FILLED,1,1)
        self.assertEqual((s.inventory,s.reserved(Side.SELL)),(79,1))
        s.risk_valve(book().bids,book().asks)
        self.assertEqual(len(req),1)
        notify(s,oid,OrderStatus.CANCELED,1)
        self.assertEqual(s.reserved(Side.SELL),0)

    def test_real_engine_eof_ioc_fill_and_ledger_parity(self):
        s=m.InventoryMaker();s.participation_enabled=False;s.price_skew_enabled=False;s.risk_ioc_enabled=True
        rows='''Time,Operation,OrderId,Side,Volume,Price,Lifespan
0,Insert,b,B,100,100,G
0.001,Insert,a,A,200,102,G
0.010,Cancel,absent,,,,
'''
        def public(snapshot,trades):
            self.assertEqual(s.inventory,engine._inventory)
            if snapshot.timestamp_us==1000:
                s.send_reserved(Side.BUY,102,80,OrderType.IOC)
            if snapshot.timestamp_us==10000:
                s.risk_valve(snapshot.bids,snapshot.asks)
            self.assertLessEqual(s.inventory+s.reserved(Side.BUY),90)
            self.assertGreaterEqual(s.inventory-s.reserved(Side.SELL),-90)
        s.on_order_book_change=public
        private=s.on_private_order_update
        def event(e):
            private(e)
            self.assertEqual(s.inventory,engine._inventory)
            self.assertEqual(s.cash,engine._cash)
        s.on_private_order_update=event
        engine=ExchangeSimulator(s,SimulationConfig(order_accept_delay_ms=5,public_depth=20,max_position=100,
             max_potential_position=1000,position_breach_penalty_per_second=10000))
        diagnostic_spec=importlib.util.spec_from_file_location('diagnostics',HERE/'diagnostics.py')
        diagnostic_module=importlib.util.module_from_spec(diagnostic_spec);diagnostic_spec.loader.exec_module(diagnostic_module)
        diagnostic=diagnostic_module.RiskDiagnostics(s,engine)
        with tempfile.TemporaryDirectory() as tmp:
            tape=Path(tmp)/'tape.csv';tape.write_text(rows);result=engine.run(tape)
        measured=diagnostic.finish(result)
        self.assertEqual(measured['time_above_100_us'],0)
        self.assertEqual(measured['abs_inventory_q95'],result.abs_inventory_q95)
        self.assertGreaterEqual(measured['event_sampled_drawdown'],0)
        EVIDENCE.append(dict(diagnostics=measured))
        EVIDENCE.append(dict(test=self._testMethodName,tape=rows,result=result.model_dump(),config=engine.config.model_dump() if hasattr(engine.config,'model_dump') else str(engine.config)))
        self.assertEqual(result.inventory,78)
        self.assertEqual(result.traded_volume,82)
        self.assertEqual(result.breach_penalty,0)
        self.assertFalse(s.active_orders)

    def test_warmup_and_hard_bound_validation(self):
        s,req,*_=setup();s.on_warmup(book(),[]);self.assertFalse(req)
        s.risk_ioc_enabled=False
        for soft in (25,50,75):
            s.soft_limit=soft
            self.assertIsNotNone(s.send_reserved(Side.BUY,100,1,OrderType.LIMIT))
        s.risk_ioc_enabled=True;s.soft_limit=s.panic_limit
        with self.assertRaises(ValueError):s.send_reserved(Side.BUY,100,1,OrderType.LIMIT)
        s.hard_cap=101
        with self.assertRaises(ValueError):s.send_reserved(Side.BUY,100,1,OrderType.LIMIT)

    def test_real_partial_ioc_residual(self):
        s=m.InventoryMaker()
        s.on_order_book_change=lambda snapshot,trades: (
            s.send_reserved(Side.BUY,102,2,OrderType.IOC) if snapshot.timestamp_us==1000 else None)
        rows="Time,Operation,OrderId,Side,Volume,Price,Lifespan\n0,Insert,b,B,10,100,G\n0.001,Insert,a,A,1,102,G\n"
        engine=ExchangeSimulator(s,SimulationConfig(order_accept_delay_ms=5,public_depth=20,max_position=100,
            max_potential_position=1000,position_breach_penalty_per_second=10000))
        diagnostic_spec=importlib.util.spec_from_file_location('diagnostics',HERE/'diagnostics.py')
        diagnostic_module=importlib.util.module_from_spec(diagnostic_spec);diagnostic_spec.loader.exec_module(diagnostic_module)
        diagnostic=diagnostic_module.RiskDiagnostics(s,engine)
        with tempfile.TemporaryDirectory() as tmp:
            tape=Path(tmp)/'tape.csv';tape.write_text(rows);result=engine.run(tape)
        measured=diagnostic.finish(result)
        self.assertEqual(measured['time_above_100_us'],0)
        self.assertEqual(measured['abs_inventory_q95'],result.abs_inventory_q95)
        self.assertGreaterEqual(measured['event_sampled_drawdown'],0)
        EVIDENCE.append(dict(diagnostics=measured))
        EVIDENCE.append(dict(test=self._testMethodName,tape=rows,result=result.model_dump(),config=engine.config.model_dump() if hasattr(engine.config,'model_dump') else str(engine.config)))
        self.assertEqual((s.inventory,s.cash,result.inventory),(1,-102,1))
        self.assertEqual(result.breach_penalty,0)
        self.assertFalse(s.active_orders)

    def test_actual_fill_during_cancel_latency(self):
        s=m.InventoryMaker();ids=[]
        def public(snapshot,trades):
            if snapshot.timestamp_us==1000:ids.append(s.send_reserved(Side.BUY,100,2,OrderType.LIMIT))
            if snapshot.timestamp_us==10000:
                self.assertTrue(s.cancel_live(ids[0]))
                self.assertEqual(s.reserved(Side.BUY),2)
        s.on_order_book_change=public
        rows="Time,Operation,OrderId,Side,Volume,Price,Lifespan\n0,Insert,b,B,1,100,G\n0.001,Insert,a,A,10,102,G\n0.010,Cancel,absent,,,,\n0.012,Insert,s,A,3,100,F\n0.020,Cancel,absent,,,,\n"
        engine=ExchangeSimulator(s,SimulationConfig(order_accept_delay_ms=5,public_depth=20,max_position=100,
            max_potential_position=1000,position_breach_penalty_per_second=10000))
        diagnostic_spec=importlib.util.spec_from_file_location('diagnostics',HERE/'diagnostics.py')
        diagnostic_module=importlib.util.module_from_spec(diagnostic_spec);diagnostic_spec.loader.exec_module(diagnostic_module)
        diagnostic=diagnostic_module.RiskDiagnostics(s,engine)
        with tempfile.TemporaryDirectory() as tmp:
            tape=Path(tmp)/'tape.csv';tape.write_text(rows);result=engine.run(tape)
        measured=diagnostic.finish(result)
        self.assertEqual(measured['time_above_100_us'],0)
        self.assertEqual(measured['abs_inventory_q95'],result.abs_inventory_q95)
        self.assertGreaterEqual(measured['event_sampled_drawdown'],0)
        EVIDENCE.append(dict(diagnostics=measured))
        EVIDENCE.append(dict(test=self._testMethodName,tape=rows,result=result.model_dump(),config=engine.config.model_dump() if hasattr(engine.config,'model_dump') else str(engine.config)))
        self.assertEqual((result.inventory,s.inventory,s.cash),(2,2,-200))
        self.assertEqual(result.breach_penalty,0)
        self.assertFalse(s.active_orders)

    def test_submission_shape_and_calibration(self):
        import ast
        tree=ast.parse((HERE/'strategy.py').read_text())
        subclasses=[n for n in tree.body if isinstance(n,ast.ClassDef) and any(isinstance(b,ast.Name) and b.id=='BaseStrategy' for b in n.bases)]
        self.assertEqual(len(subclasses),1)
        for node in ast.walk(tree):
            if isinstance(node,ast.ImportFrom):self.assertIn(node.module,('simulator.models','simulator.strategy'))
            self.assertFalse(isinstance(node,ast.Import))
        if (HERE/'calibrate.py').exists():
            spec=importlib.util.spec_from_file_location('calibration',HERE/'calibrate.py')
            calibration=importlib.util.module_from_spec(spec);spec.loader.exec_module(calibration)
            self.assertEqual(calibration.sizes([100,300])['quantities'],[1,2,5,5])
            self.assertEqual(calibration.sizes([1])['quantities'],[1,1,1,1])
            with self.assertRaises(ValueError):calibration.sizes([])
            collector=calibration.DepthCollector(100)
            snapshot=book();collector.on_order_book_change(snapshot,[])
            self.assertFalse(collector.depths)
            snapshot.timestamp_us=100;collector.on_order_book_change(snapshot,[])
            self.assertEqual(collector.depths,[10,10])

if __name__=='__main__':
    result=unittest.main(verbosity=2,exit=False)
    (HERE/'engine-results.json').write_text(json.dumps(EVIDENCE,indent=2)+'\n')
    raise SystemExit(not result.result.wasSuccessful())
