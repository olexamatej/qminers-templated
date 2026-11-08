#!/usr/bin/env python3
"""Sequential local screen driver for a4 (mid-jump events).

usage: python3 a4/sweep.py a4/configs_x.json [start end]
Runs local_run.py once per config (one at a time), appends one JSON line per result
to a4/results_<cfgname>.jsonl and prints a compact table.
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent.parent.parent  # repo root
LOCAL = ROOT / 'experiments/r3-20261108-025000z-over-band/local_run.py'

cfg_path = Path(sys.argv[1])
if not cfg_path.is_absolute():
    cfg_path = HERE.parent / cfg_path
configs = json.loads(cfg_path.read_text())
start, end = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (0.0, 900.0)
out_path = cfg_path.with_suffix('.jsonl')
done = set()
if out_path.exists():
    for line in out_path.read_text().splitlines():
        try:
            done.add(json.loads(line)['name'])
        except Exception:
            pass

for c in configs:
    name, params = c['name'], c['params']
    if name in done:
        print(f'skip {name}', flush=True)
        continue
    p = subprocess.run(['uv', 'run', 'python', str(LOCAL), json.dumps(params),
                        str(start), str(end)], cwd=ROOT, capture_output=True, text=True)
    line = p.stdout.strip().splitlines()[-1] if p.stdout.strip() else ''
    if not line:
        rec = {'name': name, 'params': params, 'error': p.stderr.strip()[-400:]}
    else:
        r = json.loads(line)
        st = r['stats']
        rec = {'name': name, 'params': params, 'window': [start, end], 'pnl': r['pnl'],
               'penalty': r['penalty'], 'over_episodes': st.get('over_episodes'),
               'event_iocs': st.get('event_iocs'), 'unwinds': st.get('unwinds'),
               'inventory': st.get('inventory')}
    with out_path.open('a') as f:
        f.write(json.dumps(rec) + '\n')
    print(f"{rec.get('pnl','ERR'):>12} pen={rec.get('penalty','?'):>8} ep={rec.get('over_episodes','?'):>4} "
          f"iocs={rec.get('event_iocs','?'):>4} {name}", flush=True)
