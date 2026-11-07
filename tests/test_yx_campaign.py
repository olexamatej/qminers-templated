"""Mechanical contracts for the preregistered Yx screen; no market-data access."""
from pathlib import Path
from types import SimpleNamespace
import csv
import json
import tempfile
import unittest
import numpy as np

from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.models import OrderRequest, OrderType, OrderStatus, Side, PrivateOrderEvent, BookOrderView, OrderBookSnapshot
from simulator.strategy import BaseStrategy
from experiment_tools.execution_observer import ExecutionObserver
from experiment_tools.time_splits import Fold
from data.generate_snapshots import extract_snapshots, label_snapshots, make_synthetic, feature_names

ROOT=Path(__file__).resolve().parents[1]
IDS=json.loads((ROOT/'research/yx_20261107/runtime.json').read_text())['experiment_ids']

class YxChecks(unittest.TestCase):
    def load(self, carrier, **params):
        name = f'experiments/{IDS["Yx33"]}/strategy.py' if carrier == 'ladder' else f'experiments/{IDS["Yx2"]}/{carrier}_probe.py'
        return load_strategy_from_file(ROOT/name,parameters=params)

    def test_ladder_pending_cancel_reserves_capacity_and_duplicate_fill_is_idempotent(self):
        strategy=self.load('ladder',TOUCH_FRACTION=.5,GAP=2)
        sent=[]; canceled=[]
        strategy.send_order=lambda order: sent.append(order) or str(len(sent))
        strategy.cancel_order=canceled.append
        def snapshot(bid,ask):
            return SimpleNamespace(bids=[SimpleNamespace(price=bid,owner='market')],asks=[SimpleNamespace(price=ask,owner='market')])
        strategy.on_order_book_change(snapshot(100,102),[])
        self.assertEqual([(o.side.value,o.price,o.quantity) for o in sent], [('B',100,50),('B',98,50),('A',102,50),('A',104,50)])
        strategy.on_order_book_change(snapshot(101,103),[])
        self.assertEqual(len(sent),4)
        self.assertEqual(len(canceled),4)
        fill=PrivateOrderEvent(timestamp_us=12,order_id='1',status=OrderStatus.PARTIALLY_FILLED,filled_quantity=30,remaining_quantity=20,fill_price=100)
        strategy.on_private_order_update(fill); strategy.on_private_order_update(fill)
        self.assertEqual(strategy.inventory,30)
        strategy.on_order_book_change(snapshot(101,103),[])
        self.assertEqual(len(sent),4)
        for oid in ('1','2','3','4'):
            strategy.on_private_order_update(PrivateOrderEvent(timestamp_us=15,order_id=oid,status=OrderStatus.CANCELED))
        strategy.on_order_book_change(snapshot(101,103),[])
        self.assertEqual(sum(o.quantity for o in sent[4:] if o.side is Side.BUY),70)
        self.assertEqual(sum(o.quantity for o in sent[4:] if o.side is Side.SELL),130)

    def test_edge_sizing_keeps_pending_exposure_and_preserves_small_positive_trigger(self):
        strategy=self.load('hb5',OVERSUB=False,TAKE_OVERSUB=False,TAKE_CANCEL=True,EDGE_SIZE_MODE=1,TAKE_MAX=100,EDGE_WIDTH=.4)
        sent=[]
        strategy.send_order=lambda order: sent.append(order) or str(len(sent))
        strategy.cancel_order=lambda oid: None
        strategy.inv=20; strategy.pred=10; strategy.cal_r=1
        strategy.orders={'old':[1,100,70,2,0]}
        strategy._take(1,101,1000000)
        self.assertEqual(sent[-1].quantity,10)
        strategy.orders={}; strategy.pred=.85000001
        strategy._take(1,101,2000000)
        self.assertEqual(sent[-1].quantity,1)

    def test_observer_type_counts_inventory_duration_and_rejected_modify(self):
        clock=[0]
        strategy=BaseStrategy()
        strategy._ctx=SimpleNamespace(now_us=lambda:clock[0],submit_order=lambda order:'x',cancel_order=lambda oid:None,modify_order=lambda oid,q:None)
        observer=ExecutionObserver(strategy)
        strategy._ctx.submit_order(OrderRequest(side=Side.BUY,price=100,quantity=100,order_type=OrderType.IOC))
        for event in [PrivateOrderEvent(timestamp_us=10,order_id='x',status=OrderStatus.PARTIALLY_FILLED,filled_quantity=90,remaining_quantity=10,fill_price=100),PrivateOrderEvent(timestamp_us=20,order_id='x',status=OrderStatus.REJECTED,remaining_quantity=10),PrivateOrderEvent(timestamp_us=30,order_id='x',status=OrderStatus.FILLED,filled_quantity=10,remaining_quantity=0,fill_price=100)]:
            strategy.on_private_order_update(event)
        clock[0]=50
        data=observer.result()
        self.assertEqual(data['inventory_time_ge_us'],{'80':40,'90':40,'100':20})
        self.assertEqual(data['by_order_type']['ioc']['filled_lots'],100)
        self.assertEqual(data['by_order_type']['ioc']['fill_ratio_lots'],1)
        self.assertIsNone(data['by_order_type']['limit']['fill_ratio_lots'])
        self.assertEqual(observer.result(),data)

    def test_snapshot_future_perturbation_and_full_label_interval(self):
        with tempfile.TemporaryDirectory() as folder:
            paths=[]
            for suffix in (100,9000):
                p=Path(folder)/f'{suffix}.csv'
                p.write_text('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n0,Insert,1,B,10,99,G\n0,Insert,2,A,10,101,G\n3.5,Insert,3,B,100,'+str(suffix)+',F\n5,Cancel,99,,,,\n')
                paths.append(p)
            rows=[label_snapshots(extract_snapshots(p,3.5,1,0,1,'ioc')[0],1,1) for p in paths]
            self.assertEqual(rows[0],rows[1])
            synth=list(make_synthetic(rows[0],3,2,11,.2,30,1))
            times=np.array([r['source_time_s'] for r in synth])*1e6
            fold=Fold('expanding',1,((0,3500000),),(3500000,5000000))
            self.assertTrue(fold.training_mask(times,times+1000000).all())
            self.assertFalse(fold.training_mask(np.array([2500000]),np.array([3500000]))[0])
            self.assertFalse(set(feature_names(1)) & {'source_time_s','origin','episode_id','mirrored','price_shift_ticks','future_mid_delta_ticks'})

    def test_default_probe_matches_parent_on_engine_fixture(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/'tape.csv'
            events=['0,Insert,1,B,1000,99,G','0,Insert,2,A,1000,101,G']
            for n in range(1,100):
                events.append(f'{n/10},Insert,{n+2},{"B" if n%2 else "A"},10,{101 if n%2 else 99},F')
            p.write_text('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n'+'\n'.join(events)+'\n')
            for carrier in ('hb5','hb8'):
                strategies=[load_strategy_from_file(ROOT/f'strategies/hybrid_mm_{carrier}.py'),self.load(carrier)]
                outcomes=[]
                for strategy in strategies:
                    engine=ExchangeSimulator(strategy,SimulationConfig(public_depth=20,max_position=100,max_potential_position=1000,position_breach_penalty_per_second=10000))
                    observer=ExecutionObserver(strategy)
                    outcomes.append((engine.run(p).model_dump(),observer.result()['actions_sha256']))
                self.assertEqual(outcomes[0],outcomes[1])
