import json,os,subprocess,time,hashlib,csv
from pathlib import Path
base=Path.cwd();grid=json.loads(Path("sprint/lane4/grid.json").read_text())
started=time.monotonic()
for cfg in grid["configs"]:
    wait=time.monotonic()
    while True:
        processes=subprocess.check_output(["ps","-eo","args"],text=True).splitlines()
        active=sum("--backtest" in p and "exchange-simulator" in p and "/python" in p and " - " not in p for p in processes)
        load=os.getloadavg()[0]
        if active < 3 and load < 12:break
        if time.monotonic()-wait>600:raise SystemExit("Technical block >10 min: replay slots/load")
        print(f"WAIT cfg={cfg['cfg']} active={active} load={load:.2f}",flush=True);time.sleep(10)
    subprocess.run(["uptime"],check=True)
    out=Path("sprint/runs/lane4-"+cfg["cfg"]);out.mkdir(exist_ok=False)
    assert hashlib.sha256(Path(cfg["source"]).read_bytes()).hexdigest()==cfg["sha256"]
    cmd=["uv","run","--no-sync","exchange-simulator","--strategy",cfg["source"],"--backtest","data/round3_train.csv","--log-dir",str(out),"--no-logs"]
    t=time.monotonic();print("START",cfg["cfg"],"active",active,flush=True)
    with (out/"stdout.log").open("w") as f:
        result=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
    (out/"receipt.json").write_text(json.dumps(dict(command=cmd,config=cfg,elapsed_s=time.monotonic()-t,exit_code=result.returncode,member=grid["member"],model=grid["model"],effort=grid["effort"]),indent=2))
    if result.returncode:raise SystemExit("REPLAY FAILED "+cfg["cfg"]+" see "+str(out/"stdout.log"))
    r=json.loads((out/"result.json").read_text());print("DONE",cfg["cfg"],r["pnl"],r["breach_penalty"],"seconds",round(time.monotonic()-t,1),flush=True)
    subprocess.run([".venv/bin/python","-I","sprint/windows.py",out.name,"base-r2regime"],check=True)
print("ALL DONE",round(time.monotonic()-started,1),flush=True)
