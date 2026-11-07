import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from simulator.models import BookOrderView,OrderBookSnapshot,Side
import research as r
class DiagnosticsTests(unittest.TestCase):
    def test_market_aggregation_and_own_top(self):
        b=lambda id,p,q,owner='market':BookOrderView(id,Side.BUY,p,q,owner)
        a=lambda id,p,q,owner='market':BookOrderView(id,Side.SELL,p,q,owner)
        s=OrderBookSnapshot(0,[b('own',101,900,'user'),b('b',100,5),b('b2',100,5),b('deep',99,999)],[a('a',102,10)])
        self.assertEqual(r.market(s),(100,102,101,0,2))
        s.bids[1]=b('b',100,15)
        self.assertAlmostEqual(r.market(s)[3],1/3)
        s.asks=[];self.assertIsNone(r.market(s))
    def test_causal_lookup_and_boundary_purge(self):
        x=r.summarize_series([0,5000,55000,1000000,1005000],[100.,102.,103.,110.,112.],[-.5,.5,.5,.5,.5],[1,1,1,1,1],0,1000000)
        g=x[0]['groups'][0]
        self.assertEqual(g['n'],3)
        # target t+5ms at/before, plus50ms; first return 103-102=1
        self.assertAlmostEqual(g['mean_return'],2/3)
        self.assertAlmostEqual(g['zero_naive_mse'],2/3)
        self.assertEqual(x[2]['groups'],[])
    def test_synthetic_observer_no_trade(self):
        with TemporaryDirectory() as d:
            tape=Path(d)/'tape.csv';tape.write_text('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n0,Insert,b,B,10,100,G\n0,Insert,a,A,10,102,G\n0.1,Cancel,x,,,,\n')
            o=r.observer(Path(__file__).with_name('no_trade.py'),tape,0,100000,fit=True)
            self.assertEqual(o['result']['pnl'],0)
            self.assertEqual(o['thresholds'][0]['off'],0)
if __name__=='__main__':unittest.main()
