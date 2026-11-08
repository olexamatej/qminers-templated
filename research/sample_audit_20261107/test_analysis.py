"""Focused behavioral checks plus deterministic generated conservation/symmetry histories."""
import csv
import importlib.util
import random
import sys
from pathlib import Path

import numpy as np
import pytest

spec = importlib.util.spec_from_file_location('sample_audit', Path(__file__).with_name('analyze.py'))
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)
from simulator.models import OrderRequest, OrderStatus, OrderType, Side
from simulator.simulator import ExchangeSimulator
from simulator.strategy import BaseStrategy


def row(t, op, oid, side='', volume='', price='', life=''):
    return dict(Time=f'{t/1e6:.6f}', Operation=op, OrderId=str(oid), Side=side,
                Volume=str(volume), Price=str(price), Lifespan=life, t=t)


def csv_file(tmp_path, rows):
    path = tmp_path/'events.csv'
    with path.open('w', newline='') as f:
        w=csv.DictWriter(f, fieldnames=audit.COLUMNS, extrasaction='ignore')
        w.writeheader();w.writerows(rows)
    return path


def test_fifo_partial_fill_ioc_cancel_and_maker_price(tmp_path):
    rows=[row(0,'Insert',1,'A',3,101,'G'), row(1,'Insert',2,'A',4,101,'G'),
          row(2,'Insert',3,'B',5,103,'F'), row(3,'Insert',4,'B',7,101,'F'),
          row(4,'Cancel',999)]
    replay=audit.Replay()
    for r in rows: replay.apply(r)
    assert [(t['maker'],t['quantity'],t['price']) for t in replay.trades]==[('1',3,101),('2',2,101),('2',2,101)]
    assert replay.snapshot()==[[],[]]
    assert replay.executed==7 and replay.discarded==5 and replay.checks['unknown_cancel']==1
    check=audit.Correspondence(rows)
    assert ExchangeSimulator(check,audit.engine_config()).run(csv_file(tmp_path,rows)).pnl==0
    assert check.trade_count==3


def test_crossing_G_residual_rests():
    replay=audit.Replay()
    replay.apply(row(0,'Insert',1,'A',2,101,'G'))
    replay.apply(row(1,'Insert',2,'B',5,102,'G'))
    assert replay.snapshot()==[[('2',102,3)],[]]
    assert replay.checks['crossing_G']==1


@pytest.mark.parametrize('event_time,expected_time',[(5001,5001),(10000,5001)])
def test_actual_engine_latency_activates_before_cancel_at_due_time(tmp_path,event_time,expected_time):
    class BuyOnce(BaseStrategy):
        def __init__(self):
            super().__init__(); self.sent=False;self.fills=[]
        def on_order_book_change(self,snapshot,trades):
            if snapshot.bids and snapshot.asks and not self.sent:
                self.sent=True
                self.send_order(OrderRequest(side=Side.BUY,price=101,quantity=1,order_type=OrderType.IOC))
        def on_private_order_update(self,event):
            if event.status==OrderStatus.FILLED: self.fills.append(event)
    rows=[row(0,'Insert',1,'B',10,99,'G'),row(1,'Insert',2,'A',10,101,'G'),
          row(4999,'Cancel',999),row(event_time,'Cancel',2)]
    strategy=BuyOnce()
    result=ExchangeSimulator(strategy,audit.engine_config()).run(csv_file(tmp_path,rows))
    assert len(strategy.fills)==1
    assert strategy.fills[0].timestamp_us==expected_time
    assert strategy.fills[0].fill_price==101
    assert result.inventory==1 and result.cash==-101
    assert result.pnl==-2  # liquidating at bid 99, no fees


def test_generated_conservation_scaling_mirror_and_engine(tmp_path):
    rng=random.Random(audit.SEED)
    for case in range(40):
        rows=[]
        for i in range(80):
            if rng.random()<.25:
                rows.append(row(i*10000,'Cancel',rng.randrange(i+1)))
            else:
                rows.append(row(i*10000,'Insert',i,rng.choice(['B','A']),rng.randint(1,20),rng.randint(90,110),rng.choice(['G','F'])))
        original,scaled,mirror=audit.Replay(),audit.Replay(),audit.Replay()
        for r in rows:
            original.apply(r)
            s=dict(r);m=dict(r)
            if r['Operation']=='Insert':
                s['Volume']=str(3*int(r['Volume']))
                m['Side']='A' if r['Side']=='B' else 'B'
                m['Price']=str(200-int(r['Price']))
            scaled.apply(s);mirror.apply(m)
            for replay in [original,scaled,mirror]:
                assert replay.inserted==2*replay.executed+replay.cancelled+replay.discarded+sum(o['q'] for o in replay.book.values())
                b,a,_,_=audit.quote(replay.snapshot())
                assert not np.isfinite(b+a) or b<a
            assert scaled.executed==3*original.executed
            assert mirror.executed==original.executed
        assert [(t['quantity'],t['price'],t['sign']) for t in mirror.trades]==[(t['quantity'],200-t['price'],-t['sign']) for t in original.trades]
        check=audit.Correspondence(rows)
        ExchangeSimulator(check,audit.engine_config()).run(csv_file(tmp_path,rows))
        assert check.i==80


def test_asof_has_no_future_information_with_duplicate_times():
    rng=np.random.default_rng(audit.SEED)
    times=np.sort(rng.integers(0,1000,1000))
    targets=np.arange(-1,1002)
    idx=audit.asof_indices(times,targets)
    for target,i in zip(targets,idx):
        assert i<0 or times[i]<=target
        assert i==len(times)-1 or times[i+1]>target
    assert audit.asof_indices(np.array([1,1,2]),np.array([1]))[0]==1


def test_signal_train_labels_do_not_cross_split_or_use_future_suffix():
    grid=np.arange(.5,200,1)
    mid=np.sin(grid);features={'x':np.cos(grid)}
    first=audit.signal_table(grid,mid,features,200)
    changed=mid.copy();changed[grid>=100]=999999
    second=audit.signal_table(grid,changed,features,200)
    assert [r for r in first if r['split']=='train']==[r for r in second if r['split']=='train']
    assert next(r['n'] for r in first if r['split']=='train' and r['horizon_s']==10)==90


def test_ofi_known_values_and_missingness():
    assert audit.ofi((99,101,10,12),(99,101,15,9))==8
    assert audit.ofi((99,101,10,12),(100,101,7,12))==7
    assert audit.ofi((float('nan'),101,0,12),(99,101,7,12))==0


def test_strict_audit_rejects_bad_schema_and_lifespan(tmp_path):
    path=tmp_path/'bad.csv';path.write_text('Time,Operation\n0,Insert\n')
    with pytest.raises(ValueError,match='schema'):audit.load(path)
    with pytest.raises(ValueError,match='lifespan'):audit.Replay().apply(row(0,'Insert',1,'B',1,100,'X'))
    with pytest.raises(ValueError,match='Duplicate live'):
        replay=audit.Replay();r=row(0,'Insert',1,'B',1,100,'G');replay.apply(r);replay.apply(r)
