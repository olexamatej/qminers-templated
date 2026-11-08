"""Actual matching-engine witness for the HB flow-window compaction boundary."""
import argparse
import json
import os
from pathlib import Path
import sys
import traceback
import time

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import audit
from simulator.simulator import ExchangeSimulator, SimulationConfig

def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);args=p.parse_args()
 args.output.mkdir(exist_ok=False)
 tape=args.output/'hb-compaction.csv'
 rows=['Time,Operation,OrderId,Side,Volume,Price,Lifespan','0,Insert,1,B,100000,100,G','.000001,Insert,2,A,100000,101,G']
 rows += [f'.000002,Insert,{i+3},B,1,101,F' for i in range(50001)]
 rows += ['.100003,Cancel,missing-a,,,,','.100004,Cancel,missing-b,,,,']
 tape.write_text('\n'.join(rows)+'\n')
 s=audit.load_strategy_from_file(audit.SOURCE)
 engine=ExchangeSimulator(s,SimulationConfig(order_accept_delay_ms=5,public_depth=20,max_position=100,max_potential_position=1000,position_breach_penalty_per_second=10000))
 observed=[]; original=s.on_order_book_change
 def callback(snapshot,trades):
  if snapshot.timestamp_us>=100003:
   observed.append(dict(timestamp_us=snapshot.timestamp_us,phase='before',flow_length=len(s.hb_ev_t),flow_pointers=list(s.hb_fp)))
  original(snapshot,trades)
  if snapshot.timestamp_us>=100003:
   observed.append(dict(timestamp_us=snapshot.timestamp_us,phase='after',flow_length=len(s.hb_ev_t),flow_pointers=list(s.hb_fp)))
 s.on_order_book_change=callback
 start=time.monotonic(); error=None
 try:engine.run(tape)
 except Exception as exc:error=dict(type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc())
 result=dict(source_sha256=audit.digest(audit.SOURCE),tape_sha256=audit.digest(tape),backend=ExchangeSimulator.__module__,events=engine.measured_events,error=error,observations=observed,runtime_seconds=time.monotonic()-start)
 (args.output/'outcome.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result,indent=2))
 assert error and error['type']=='IndexError',result
 assert 'fsum[k] = self.hb_cf - ev_f[i - 1]' in error['traceback']

if __name__=='__main__':main()
