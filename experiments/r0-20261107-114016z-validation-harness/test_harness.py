import csv
import json
from pathlib import Path
import tempfile
import unittest

import harness as h
from simulator.main import load_strategy_from_file
from simulator.models import LiveOrder, OrderType, Side
from simulator.simulator import ExchangeSimulator, SimulationConfig

HEADER = "Time,Operation,OrderId,Side,Volume,Price,Lifespan\n"
BUY = """from simulator.strategy import BaseStrategy
from simulator.models import OrderRequest, Side, OrderType
class Probe(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.sent = False
        self.warmed = 0
    def on_warmup(self, snapshot, trades):
        self.warmed += 1
    def on_order_book_change(self, snapshot, trades):
        if not self.sent and snapshot.asks:
            self.sent = True
            self.send_order(OrderRequest(side=Side.BUY, price=10001, quantity=30, order_type=OrderType.IOC))
    def on_private_order_update(self, event):
        pass
"""
ROWS = """0,Insert,b1,B,12,10000,G
0,Insert,b2,B,10,9999,G
0,Insert,b3,B,8,9998,G
0,Insert,a1,A,10,10001,G
0,Insert,a2,A,20,10001,G
0.010,Cancel,absent,,,, 
"""


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.d = Path(self.temp.name)
        self.tape = self.d/"tape.csv"
        self.tape.write_text(HEADER+ROWS)
        self.source = self.d/"buy.py"
        self.source.write_text(BUY)
        self.plan = h.make_plan(h.manifest(self.tape))
        self.plan["windows"]["validation1"] = dict(start_us=10000,end_us=10000,reserved=False)
        self.planfile=self.d/"plan.json"
        h.dump(self.planfile,self.plan)

    def simulate(self, source, start=10000, tape=None):
        p=self.d/"gated.py";p.write_text(h.gated_source(source,start))
        s=load_strategy_from_file(p)
        engine=ExchangeSimulator(s,SimulationConfig(**h.SETTINGS))
        result=engine.run(tape or self.tape)
        return s,engine,result

    def test_prefix_retention_tied_endpoint_and_warmup(self):
        p=self.d/"prefix.csv"
        info=h.prefix(self.tape,0,p)
        self.assertEqual(info["rows"],5)
        _,engine,result=self.simulate(BUY)
        self.assertEqual(result.traded_volume,30)
        truncated=self.d/"wrong.csv"
        truncated.write_text(HEADER+ROWS.splitlines()[-1]+"\n")
        _,_,wrong=self.simulate(BUY,tape=truncated)
        self.assertEqual(wrong.traded_volume,0)
        with p.open() as f:
            self.assertEqual(len(list(csv.DictReader(f))),5)

    def test_sweep_matches_and_eof_official_cli(self):
        s,e,result=self.simulate(BUY)
        self.assertEqual(s.warmed,5)
        self.assertEqual(result.fills,1)
        self.assertEqual(result.traded_volume,30)
        self.assertEqual(result.cash,-300030)
        self.assertEqual(result.pnl,-56)
        self.assertEqual(result.inventory,30)
        self.assertEqual(e.current_ts_us,15000)
        self.assertEqual(e.pnl_curve(result.pnl)[-1],(10000,-56))
        run=h.run(self.planfile,"validation1",self.source,self.d/"runs",diagnostic=True)
        self.assertEqual(json.loads((run/"result.json").read_text()),result.model_dump(mode="json"))
        diag=json.loads((run/"diagnostics.json").read_text())
        self.assertEqual(diag["matches"]["taker"],2)
        self.assertEqual(diag["eof_volume"],30)
        self.assertEqual(diag["lifecycle"]["accepted"],1)
        endpoint=json.loads((run/"endpoint-observer.json").read_text())
        self.assertEqual(endpoint["actual_final_internal_us"],15000)
        self.assertEqual(endpoint["delta_pnl"],-56)
        # Own high bid cannot improve liquidation. Empty opposite falls back to last trade.
        e.book.insert(LiveOrder("own","user",Side.BUY,10001,30,30,OrderType.LIMIT,15000))
        self.assertEqual(e._mark_out_value(),299974)
        for oid in ("b1","b2","b3"):
            e.book.remove(oid)
        self.assertEqual(e._mark_out_value(),300030)

    def test_no_trade_duplicate_runs_comparison(self):
        source=Path(__file__).with_name("strategy.py")
        _,_,r=self.simulate(source.read_text())
        for name in ("cash","inventory","breach_penalty","traded_volume","pnl"):
            self.assertEqual(getattr(r,name),0)
        a=h.run(self.planfile,"validation1",source,self.d/"runs")
        b=h.run(self.planfile,"validation1",source,self.d/"runs",baseline=str(a))
        self.assertNotEqual(a,b)
        self.assertEqual(h.compare(a,b)["delta_pnl"],0)
        p=json.loads((b/"provenance.json").read_text());p["window"]["end_us"]+=1
        h.dump(b/"provenance.json",p)
        with self.assertRaises(ValueError):
            h.compare(a,b)

    def test_failure_timeout_and_final_guard(self):
        bad=self.d/"bad.py"
        bad.write_text(BUY.replace("self.sent = False","raise RuntimeError('intentional failure')"))
        r=h.run(self.planfile,"validation1",bad,self.d/"runs")
        self.assertFalse((r/"result.json").exists())
        self.assertIn("intentional failure",(r/"stderr.txt").read_text())
        self.assertNotEqual(json.loads((r/"status.json").read_text())["exit_code"],0)
        slow=self.d/"slow.py"
        slow.write_text(BUY.replace("self.sent = False","import time; time.sleep(10); self.sent = False"))
        r=h.run(self.planfile,"validation1",slow,self.d/"runs",timeout=0.1)
        self.assertTrue(json.loads((r/"status.json").read_text())["timed_out"])
        self.assertFalse((r/"result.json").exists())
        with self.assertRaises(ValueError):
            h.run(self.planfile,"final",self.source,self.d/"runs")

    def test_warmup_cannot_trade_and_manifest(self):
        with self.assertRaises(ValueError):
            h.gated_source(BUY.replace("on_warmup","unused"),10)
        bad=BUY.replace("self.warmed += 1","self.send_order(OrderRequest(side=Side.BUY,price=10001,quantity=1,order_type=OrderType.IOC))")
        with self.assertRaisesRegex(RuntimeError,"warmup"):
            self.simulate(bad)
        import gzip
        gz=self.d/"tape.csv.gz"
        with gzip.open(gz,"wb") as f:
            f.write(self.tape.read_bytes())
        m=h.manifest(gz)
        self.assertEqual(m["csv_sha256"],h.sha(self.tape))
        self.assertEqual(m["row_count"],6)


if __name__=="__main__":
    unittest.main()
