"""Continuous native incumbent on the exact prefix used by the oracle."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

p=argparse.ArgumentParser();p.add_argument('--project-root',type=Path,required=True);p.add_argument('--data',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
sys.path.insert(0,str(a.project_root))
from maximum_pnl import replay_baseline
from simulator.simulator import ExchangeSimulator
assert ExchangeSimulator.__module__=='simulator._engine_native'
r=replay_baseline(a.data,a.project_root/'strategies/hybrid_mm_hb5.py')
with a.data.open('rb') as f:r['csv_sha256']=hashlib.file_digest(f,'sha256').hexdigest()
with Path(__file__).open('rb') as f:r['driver_sha256']=hashlib.file_digest(f,'sha256').hexdigest()
assert r['engine_module']=='simulator._engine_native'
with a.out.open('x') as f:json.dump(r,f,indent=2)
print(json.dumps(r,indent=2))
