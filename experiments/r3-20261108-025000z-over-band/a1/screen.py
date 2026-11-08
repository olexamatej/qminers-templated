"""Sequential local screen driver for scenario a1 (soft band).

usage: uv run python .../a1/screen.py <out.jsonl> <start> <end> ('<json list of param dicts>' | path-to-json-file)
Runs local_run.py once per config (one at a time, as the brief requires) and appends one JSON
line per result to <out.jsonl>. Skips configs already present in the output file.
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LOCAL = HERE.parent / "local_run.py"

out_path = Path(sys.argv[1])
if not out_path.is_absolute():
    out_path = ROOT / out_path
start, end = sys.argv[2], sys.argv[3]
arg = sys.argv[4]
src = Path(arg).read_text() if arg.endswith('.json') else arg
configs = json.loads(src)

done = set()
if out_path.exists():
    for line in out_path.read_text().splitlines():
        try:
            done.add(json.dumps(json.loads(line)["params"], sort_keys=True))
        except Exception:
            pass

with out_path.open("a") as f:
    for cfg in configs:
        tag = cfg.pop("_tag", "")
        key = json.dumps(cfg, sort_keys=True)
        if key in done:
            print("skip", key, flush=True)
            continue
        cmd = [sys.executable, str(LOCAL), json.dumps(cfg), start, end]
        if len(sys.argv) > 5:
            cmd += ['--base', sys.argv[5]]
        p = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True)
        line = p.stdout.strip().splitlines()[-1] if p.stdout.strip() else ""
        if line:
            try:
                json.loads(line)
            except Exception:
                line = ""
        if not line:
            print("FAIL", p.returncode, key, (p.stderr or p.stdout)[-600:], flush=True)
            continue
        rec = json.loads(line)
        rec["tag"] = tag
        f.write(json.dumps(rec) + "\n")
        f.flush()
        st = rec["stats"]
        print(f"{rec['pnl']:11.2f} pen {rec['penalty']:8.1f} eps {st['over_episodes']:4d} "
              f"unw {st['unwinds']:5d} takes {st['takes']:4d}  {key}", flush=True)
