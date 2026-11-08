"""HB25 history must survive dense bursts and agree with an unpruned history."""
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace as NS
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig
HERE=Path(__file__).resolve().parent
class History(unittest.TestCase):
    def test_dense_burst_and_expiration_preserve_forecast(self):
        s=load_strategy_from_file(HERE/'strategy.py')
        with tempfile.TemporaryDirectory() as tmp:
            ref=Path(tmp)/'reference.py'
            text=(HERE/'strategy.py').read_text()
            start=text.index('    def _hb(');end=text.index('    def _vol(',start)
            method=text[start:end]
            guard=next(line for line in method.splitlines() if 'if fp[0] > 50_000' in line)
            method=method.replace(guard,'        if False:')
            ref.write_text(text[:start]+method+text[end:]);r=load_strategy_from_file(ref)
            trade=[NS(quantity=1,book_side='ask',taker_owner='market')]
            for i in range(50001):
                self.assertEqual(s._hb(2,100,101,100,100,10,10,1,1,trade),r._hb(2,100,101,100,100,10,10,1,1,trade))
            for now,trades in [(100003,[]),(100004,[]),(10000003,[]),(10000004,trade),(10100005,[]),(10100006,trade),(70000000,[])]:
                self.assertAlmostEqual(s._hb(now,100,101,100,100,10,10,1,1,trades),r._hb(now,100,101,100,100,10,10,1,1,trades),places=12)
            self.assertLess(len(s.hb_ev_t),len(r.hb_ev_t))
    def test_dense_burst_through_actual_engine(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'burst.csv'
            rows=['Time,Operation,OrderId,Side,Volume,Price,Lifespan','0,Insert,1,B,100000,100,G','.000001,Insert,2,A,100000,101,G']
            rows.extend(f'.000002,Insert,{i+3},B,1,101,F' for i in range(50001))
            rows.extend(['.100003,Cancel,missing-a,,,,','.100004,Cancel,missing-b,,,,'])
            p.write_text('\n'.join(rows)+'\n')
            s=load_strategy_from_file(HERE/'strategy.py')
            e=ExchangeSimulator(s,SimulationConfig(order_accept_delay_ms=5,public_depth=20,max_position=100,max_potential_position=1000,position_breach_penalty_per_second=10000))
            result=e.run(p)
            self.assertEqual(e.measured_events,50005)
            self.assertTrue(-1000<=result.inventory<=1000)
if __name__=='__main__':unittest.main()
