"""Exact immutable CLI runs, then parity-checked read-only diagnostics replay."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from harness import run, dump
from observe import observe

p=argparse.ArgumentParser()
p.add_argument('window');p.add_argument('source');p.add_argument('runs');p.add_argument('--baseline')
a=p.parse_args()
root=Path(__file__).resolve().parent
r=run(root/'split-plan.json',a.window,Path(a.source).resolve(),Path(a.runs).resolve(),baseline=a.baseline)
if json.loads((r/'status.json').read_text())['exit_code']==0:
    observe(r)
print(r,flush=True)
