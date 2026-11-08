"""Sequential local screen driver for a2 (strong-forecast over-band takes).

usage: uv run python .../a2/sweep.py <configs.json> [start end]
configs.json = JSON list of param dicts. Prints one compact row per config.
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent.parent.parent  # repo root
LOCAL = HERE.parent / "local_run.py"

cfgs = json.loads(Path(sys.argv[1]).read_text())
win = sys.argv[2:4] or ["0", "900"]
for p in cfgs:
    cmd = ["uv", "run", "python", str(LOCAL), json.dumps(p), *win]
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    try:
        out = json.loads(r.stdout.strip().splitlines()[-1])
        st = out["stats"]
        print(f"pnl={out['pnl']:>10.1f} pen={out['penalty']:>8.1f} "
              f"ovr_ep={st.get('over_episodes')} ovr_tk={st.get('over_takes')} "
              f"takes={st.get('takes')} {json.dumps(p)}", flush=True)
    except Exception:
        print("FAIL", json.dumps(p), r.stderr[-400:], flush=True)
