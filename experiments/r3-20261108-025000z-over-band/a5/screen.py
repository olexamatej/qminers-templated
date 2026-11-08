"""a5 helper: run a5 local screens sequentially through the shared local_run.py.

usage: uv run python experiments/.../a5/screen.py a5/configs.json [start end]
configs.json = JSON list of param dicts. Prints one compact line per config.
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
cfgs = json.loads(Path(sys.argv[1]).read_text())
win = sys.argv[2:4] or ["0", "900"]
for p in cfgs:
    cmd = ["uv", "run", "python", str(HERE.parent / "local_run.py"), json.dumps(p), *win]
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        print("FAIL", json.dumps(p), r.stderr.strip().splitlines()[-1:] or r.stderr)
        continue
    out = json.loads(r.stdout.strip().splitlines()[-1])
    s = out["stats"]
    print(f"{out['pnl']:11.1f} pen {out['penalty']:8.1f} js {s['event_iocs']:4d} "
          f"ovrep {s['over_episodes']:4d} unw {s['unwinds']:4d} {json.dumps(p)}", flush=True)
