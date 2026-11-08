"""Sequential local screens for a8 (one simulation at a time).

usage: uv run python experiments/r3-20261108-025000z-over-band/a8/screen.py <out.jsonl> '<json array>' [start end]
"""
import json
import subprocess
import sys
import time

out = sys.argv[1]
cfgs = json.loads(sys.argv[2])
a, b = (sys.argv[3], sys.argv[4]) if len(sys.argv) > 4 else ('0', '900')
BASE = 'experiments/r3-20261108-025000z-over-band/a8/base_a8.py'
for p in cfgs:
    t = time.time()
    r = subprocess.run(['uv', 'run', 'python', 'experiments/r3-20261108-025000z-over-band/local_run.py',
                        json.dumps(p), a, b, '--base', BASE], capture_output=True, text=True)
    line = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else json.dumps({'params': p, 'error': r.stderr[-300:]})
    try:
        d = json.loads(line)
        s = d.get('stats', {})
        print(f"{d['pnl']:>11.2f} pen={d.get('penalty'):>8} ev={s.get('event_iocs')} ep={s.get('over_episodes')} "
              f"unw={s.get('unwinds')} {time.time()-t:4.0f}s {json.dumps(p)}", flush=True)
    except Exception:
        print('ERR', line[:300], flush=True)
    with open(out, 'a') as f:
        f.write(line + '\n')
