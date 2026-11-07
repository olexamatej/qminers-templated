"""TRAIN boundary, matching and causality checks; synthetic data only."""
import csv
import gzip
import json
import random
import tempfile
import unittest
from pathlib import Path

from research.round1_execution_20261107 import causal as c


def insert(t, oid, side, qty, price, life='G'):
    return f'{t/1e6:.6f},Insert,{oid},{side},{qty},{price},{life}\n'


def cancel(t, oid):
    return f'{t/1e6:.6f},Cancel,{oid},,,,\n'


class CausalTests(unittest.TestCase):
    def run_fixture(self, rows, start=0, end=400000):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name)/'source.csv.gz'
        with gzip.open(path, 'wb') as f:
            f.write(c.HEADER+b'\n'+''.join(rows).encode())
        out = Path(tmp.name)/'out'
        summary = c.extract(path,out,start_us=start,end_us=end)
        with (out/'grid_100ms.csv').open() as f:
            grid = list(csv.DictReader(f))
        with gzip.open(out/'events.csv.gz','rt') as f:
            events = list(csv.DictReader(f))
        return summary,grid,events,out

    def test_interval_rejects_unbounded_and_reserve(self):
        for start,end in [(0,c.TRAIN_END+1),(0,None),(-1,10),(5,5),(0,1.5)]:
            with self.assertRaises(ValueError):
                c.interval(start,end)
        c.interval(c.TRAIN_START,c.TRAIN_END)

    def test_suffix_invariance_and_no_excluded_economic_parsing(self):
        prefix = [insert(10,'a','A',7,102),insert(20,'b','B',8,100),insert(100000,'x','B',3,102,'F')]
        a = self.run_fixture(prefix+['0.400000,INVALID,secret,economic,payload\n'],end=400000)
        b = self.run_fixture(prefix+['0.400000,OTHER,changed\n',insert(500000,'z','A',999,1)],end=400000)
        self.assertEqual(a[1:3],b[1:3])
        self.assertEqual(a[0]['receipt'],b[0]['receipt'])
        self.assertEqual(a[0]['receipt']['train_rows'],3)
        self.assertEqual(a[0]['receipt']['excluded_economic_rows_parsed'],0)
        self.assertEqual(a[0]['receipt']['stop_reason'],'end_time_token_before_economic_payload')

    def test_equal_timestamp_fifo_source_and_missingness(self):
        rows = [insert(100000,'a','A',2,102),insert(100000,'b','A',3,102),
                insert(100000,'c','B',4,102,'F'),insert(100000,'d','B',9,100),
                cancel(200000,'b')]
        summary,grid,events,out = self.run_fixture(rows,end=300000)
        self.assertEqual(grid[0]['mid'],'')
        self.assertEqual(grid[0]['source_timestamp_us'],'-1')
        self.assertEqual(grid[1]['ask_qty'],'1')
        self.assertEqual(grid[1]['mid'],'101.0')
        self.assertEqual(grid[1]['signed_volume_cumulative'],'4')
        self.assertEqual(events[2]['match_count'],'2')
        self.assertEqual(events[4]['removed_quantity'],'1')
        self.assertEqual(grid[2]['ask_missing'],'1')
        self.assertTrue(all(int(r['source_timestamp_us'])<=int(r['timestamp_us']) for r in grid))
        self.assertEqual(summary['conservation_events'],5)
        # Explicit maker identities establish FIFO independently of agreement alone.
        ref=c.Reference()
        receipt={}
        for event in c.bounded_events(out.parent/'source.csv.gz',start_us=0,end_us=300000,receipt=receipt):
            trades=ref.apply(event)
            if event.order_id=='c':
                self.assertEqual([(t[4],t[2]) for t in trades],[('a',2),('b',2)])

    def test_prefix_book_reconstructed_but_not_emitted_as_train_events(self):
        summary,grid,events,_=self.run_fixture([insert(0,'a','A',7,102),insert(10,'b','B',8,100),
                         insert(150000,'c','B',3,102,'F')],start=100000,end=300000)
        self.assertEqual(summary['receipt']['prefix_rows'],2)
        self.assertEqual(len(events),1)
        self.assertEqual(grid[0]['ask_qty'],'7')
        self.assertEqual(grid[1]['ask_qty'],'4')
        self.assertEqual(events[0]['matched_quantity'],'3')

    def test_depth_aggregates_price_levels_and_public_tick_cutoff(self):
        rows=[insert(0,'b1','B',2,100),insert(1,'b2','B',3,100),insert(2,'b3','B',7,99),
              insert(3,'b4','B',11,80),insert(4,'a','A',4,102)]
        _,grid,_,_=self.run_fixture(rows,end=200000)
        self.assertEqual(grid[1]['bid_depth_1'],'5')
        self.assertEqual(grid[1]['bid_depth_2'],'12')
        self.assertEqual(grid[1]['bid_depth_5'],'12')

    def test_generated_histories_engine_and_conservation(self):
        rng=random.Random(20261107)
        rows=[]
        for i in range(6000):
            t=(i//3)*100
            rows.append(cancel(t,str(rng.randrange(i+1))) if rng.random()<.3 else
                insert(t,str(i),rng.choice(['B','A']),rng.randint(1,20),rng.randint(85,115),rng.choice(['F','G'])))
        summary,grid,events,_=self.run_fixture(rows,end=300000)
        self.assertEqual(summary['events_checked'],6000)
        self.assertGreater(summary['match_records_checked'],0)
        self.assertEqual(summary['conservation_residual'],0)
        self.assertEqual(len(events),6000)

    def test_ofi_known_anchor_and_invalid_transition_count(self):
        self.assertEqual(c.ofi((100,102,5,6),(100,102,8,4)),(5,1))
        self.assertEqual(c.ofi((100,102,5,6),(101,103,8,4)),(14,1))
        self.assertEqual(c.ofi((100,float('nan'),5,0),(100,102,8,4)),(0,0))

    def test_future_inside_interval_cannot_change_earlier_features(self):
        prefix=[insert(10,'b','B',8,100),insert(20,'a','A',9,102)]
        a=self.run_fixture(prefix+[insert(200000,'x','B',30,200,'F')])
        b=self.run_fixture(prefix+[insert(200000,'x','A',40,1,'F')])
        self.assertEqual(a[1][:2],b[1][:2])
        self.assertNotEqual(a[1][2:],b[1][2:])


if __name__=='__main__':
    unittest.main()
