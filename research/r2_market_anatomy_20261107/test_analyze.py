"""Numerical contracts plus independent FIFO parity; no reserved rows."""
import csv
import importlib.util
import os
from pathlib import Path
import tempfile
import unittest

import numpy as np
from simulator.simulator import ExchangeSimulator
from analyze import Observer, COLS, asof, target, ofi, config, END

ROOT=Path(__file__).resolve().parents[2]
DATA=Path(os.environ.get('R2_ANATOMY_DATA','/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/data/round2.csv'))
spec=importlib.util.spec_from_file_location('independent_fifo',ROOT/'research/sample_audit_20261107/analyze.py')
reference=importlib.util.module_from_spec(spec); spec.loader.exec_module(reference)

class Contracts(unittest.TestCase):
    def test_asof_generated_duplicate_boundaries(self):
        rng=np.random.default_rng(20261107)
        for _ in range(100):
            t=np.cumsum(rng.integers(0,8,size=40))
            q=rng.integers(-5,int(t[-1])+6,size=50)
            expected=[max((i for i,value in enumerate(t) if value<=x),default=-1) for x in q]
            np.testing.assert_array_equal(asof(t,q),expected)
            np.testing.assert_array_equal(asof(t+123,q+123),expected)
    def test_labels_latency_tail_and_last_duplicate(self):
        t=np.array([0,5000,5000,25000,105000,1005000])
        m=np.array([10.,11.,12.,14.,9.,20.])
        y,valid,j0,j1=target(t,m,np.array([0,1,1000000]),20000)
        self.assertEqual(y[0],2.)
        self.assertEqual(j0[0],2)
        self.assertTrue(valid[0]); self.assertFalse(valid[-1])
        y2,ok2,*_=target(t,m+700,np.array([0,1,1000000]),20000)
        np.testing.assert_array_equal(y,y2);np.testing.assert_array_equal(valid,ok2)
    def test_ofi_known_values_and_empty(self):
        self.assertEqual(ofi((100,101,20,30),(100,101,25,22)),(13,1))
        self.assertEqual(ofi((100,101,20,30),(101,102,25,22)),(55,1))
        self.assertEqual(ofi((0,101,0,30),(100,101,25,22)),(0,0))
    def compare_reference(self,rows):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'prefix.csv'
            with path.open('w',newline='') as f:
                w=csv.DictWriter(f,fieldnames=reference.COLUMNS); w.writeheader(); w.writerows(rows)
            obs=Observer(); ExchangeSimulator(obs,config()).run(path)
            actual=np.frombuffer(obs.rows,dtype=np.int64).reshape(-1,len(COLS))
            replay=reference.Replay()
            for index,raw in enumerate(rows):
                row=dict(raw,t=round(float(raw['Time'])*1e6)); prior=len(replay.trades)
                replay.apply(row);snap=replay.snapshot(depth=20)
                b=snap[0][0][1] if snap[0] else 0; a=snap[1][0][1] if snap[1] else 0
                quantities=lambda orders,p:sum(q for _,price,q in orders if price==p)
                bq=quantities(snap[0],b);aq=quantities(snap[1],a)
                trades=replay.trades[prior:]
                expected=[row['t'],b,a,bq,aq,sum(p==b for _,p,_ in snap[0]),sum(p==a for _,p,_ in snap[1]),
                    sum(q for _,p,q in snap[0] if b-p<5),sum(q for _,p,q in snap[1] if p-a<5),
                    sum(q for _,_,q in snap[0]),sum(q for _,_,q in snap[1]),
                    sum(v['quantity'] for v in trades if v['sign']==1),sum(v['quantity'] for v in trades if v['sign']==-1)]
                np.testing.assert_array_equal(actual[index,:13],expected)
                self.assertEqual(actual[index,15],len(trades))
            live=sum(o['q'] for o in replay.book.values())
            self.assertEqual(replay.inserted-2*replay.executed-replay.cancelled-replay.discarded,live)
        return len(rows)
    def test_native_vs_reference_synthetic(self):
        rows=[['0.001','Insert','b1','B','10','100','G'],['0.001','Insert','b2','B','5','100','G'],
              ['0.002','Insert','a1','A','8','102','G'],['0.003','Insert','buy','B','12','102','F'],
              ['0.004','Insert','sell','A','12','100','F'],['0.005','Cancel','b2','','','',''],
              ['0.006','Cancel','unknown','','','',''],['0.007','Insert','a2','A','9','101','G']]
        self.assertEqual(self.compare_reference([dict(zip(reference.COLUMNS,r)) for r in rows]),8)
    def test_native_vs_reference_first_5000_r2_rows(self):
        with DATA.open() as f:
            reader=csv.DictReader(f); rows=[next(reader) for _ in range(5000)]
        self.assertTrue(all(float(r['Time'])<3600 for r in rows))
        self.assertEqual(self.compare_reference(rows),5000)
    def test_independent_audit_volume_cancel_after_fill_and_crossing_limit(self):
        from audit_fifo import audit
        rows=[['0.001','Insert','b','B','10','100','G'],['0.002','Insert','a','A','8','101','G'],
              ['0.003','Insert','take','B','12','101','F'],['0.004','Cancel','a','','','',''],
              ['0.005','Insert','cross','A','6','100','G'],['0.006','Cancel','b','','','','']]
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'fixture.csv';market=Path(tmp)/'market.npy'
            with path.open('w',newline='') as stream:
                w=csv.writer(stream);w.writerow(reference.COLUMNS);w.writerows(rows)
            obs=Observer();ExchangeSimulator(obs,config()).run(path)
            np.save(market,np.frombuffer(obs.rows,dtype=np.int64).reshape(-1,len(COLS)))
            result=audit(path,market,expected_hash=None)
            self.assertEqual(result['volume'],dict(inserted=36,matched=14,discarded=4,cancelled=4))
            self.assertEqual(result['counts']['cancel_already_removed'],1)
            self.assertEqual(result['remaining_quantity'],0)
            self.assertEqual(result['conservation_residual'],0)
    def test_cutoff_does_not_parse_suffix_economic_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'guard.csv'
            path.write_text('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n0.000067,Insert,b,B,1,100,G\n3600,Insert,secret,INVALID,INVALID,INVALID,INVALID\n')
            events=list(ExchangeSimulator.iter_backtest(path,end_us=END))
            self.assertEqual(len(events),1)
            obs=Observer();ExchangeSimulator(obs,config()).run(path,end_us=END)
            self.assertEqual(len(obs.rows),len(COLS))

if __name__=='__main__': unittest.main()
