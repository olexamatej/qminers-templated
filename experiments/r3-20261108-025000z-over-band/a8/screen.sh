#!/bin/sh
# Sequential local screens for a8. usage: sh screen.sh <outfile> '<json array of param objects>' [start end]
cd /Users/Matyas.Krejza/Documents/hackathons/qminers-templated || exit 1
OUT=$1; CONFIGS=$2; A=${3:-0}; B=${4:-900}
printf '%s' "$CONFIGS" | uv run python -c '
import json,sys,subprocess,time
out=sys.argv[1]; cfgs=json.loads(sys.stdin.read()); a,b=sys.argv[2],sys.argv[3]
for p in cfgs:
    t=time.time()
    r=subprocess.run(["uv","run","python","experiments/r3-20261108-025000z-over-band/local_run.py",
        json.dumps(p),a,b,"--base","experiments/r3-20261108-025000z-over-band/a8/base_a8.py"],
        capture_output=True,text=True)
    line=r.stdout.strip().splitlines()[-1] if r.stdout.strip() else json.dumps({"params":p,"error":r.stderr[-400:]})
    try:
        d=json.loads(line); s=d.get("stats",{})
        print(f"{d[\"pnl\"]:>12.2f} pen={d.get(\"penalty\"):>8} ev={s.get(\"event_iocs\")} ep={s.get(\"over_episodes\")} unw={s.get(\"unwinds\")} {json.dumps(p)}",flush=True)
    except Exception:
        print("ERR",line[:300],flush=True)
    open(out,"a").write(line+"\n")
' "$OUT" "$A" "$B"
