"""Independent oracle checks for the streaming reference used by the new audit."""
import importlib.util
import random
from pathlib import Path

spec=importlib.util.spec_from_file_location('recheck',Path(__file__).with_name('recheck.py'))
r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
from simulator.models import MarketEvent,MarketOperation,OrderType,Side


def event(row):
    return MarketEvent(timestamp_us=row['t'],operation=MarketOperation(row['Operation']),order_id=row['OrderId'],
        side=Side(row['Side']) if row['Side'] else None,
        volume=int(row['Volume']) if row['Volume'] else None,price=int(row['Price']) if row['Price'] else None,
        order_type=(OrderType.IOC if row['Lifespan']=='F' else OrderType.LIMIT) if row['Operation']=='Insert' else None)


def make_row(t,oid,side=None,q=None,p=None,life='G'):
    return dict(t=t,Time=str(t/1e6),OrderId=str(oid),Operation='Insert' if side else 'Cancel',
                Side=side or '',Volume=str(q) if q else '',Price=str(p) if p else '',Lifespan=life if side else '')


def test_generated_reference_matches_simple_oracle_every_event():
    rng=random.Random(20261107)
    for _ in range(60):
        simple=r.prior.Replay();streaming=r.Reference()
        for i in range(100):
            row=make_row(i*1000,rng.randrange(i+1)) if rng.random()<.3 else make_row(i*1000,i,rng.choice(['B','A']),rng.randint(1,20),rng.randint(85,115),rng.choice(['F','G']))
            n=len(simple.trades);simple.apply(row);actual=streaming.apply(event(row))
            expected=[(t['t'],t['price'],t['quantity'],t['taker'],t['maker'],t['sign']) for t in simple.trades[n:]]
            assert actual==expected
            assert [streaming.views('B',20),streaming.views('A',20)]==simple.snapshot(20)
            assert streaming.quote()==r.prior.quote(simple.snapshot()) or all(
                a==b or (a!=a and b!=b) for a,b in zip(streaming.quote(),r.prior.quote(simple.snapshot())))
            assert streaming.inserted==2*streaming.executed+streaming.cancelled+streaming.discarded+sum(streaming.volume.values())
            assert streaming.volume['B']==sum(o['q'] for o in simple.book.values() if o['side']=='B')
            assert streaming.volume['A']==sum(o['q'] for o in simple.book.values() if o['side']=='A')


def test_visible_depth_counts_ticks_and_cancel_removes_remaining():
    ref=r.Reference()
    for row in [make_row(0,1,'B',10,100),make_row(1,2,'B',12,81),make_row(2,3,'B',13,80),make_row(3,4,'A',3,100,'F')]:ref.apply(event(row))
    assert ref.visible_volume('B')==7+12
    assert ref.views('B')==[('1',100,7),('2',81,12)]
    ref.apply(event(make_row(4,1)))
    assert ref.cancelled==7
    assert ref.visible_volume('B')==25


def test_correlation_preserves_missingness_without_poisoning_valid_pairs():
    import numpy as np
    assert r.safe_corr(np.array([1.,2.,np.nan,3.]),np.array([2.,4.,9.,6.]))==1
    assert r.safe_corr(np.array([1.,1.]),np.array([2.,3.])) is None


def test_aggressive_event_study_does_not_overweight_split_fills():
    import numpy as np
    trades=np.array([[1,100,3,0,0,1],[1,101,4,0,0,1],[2,99,2,0,0,-1]])
    pulses=r.unique_aggressive_events(trades)
    assert pulses[:,0].tolist()==[1,2]
    assert pulses[:,5].tolist()==[1,-1]
