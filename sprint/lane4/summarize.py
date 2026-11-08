import csv,json
from pathlib import Path

def metrics(name):
    d=Path("sprint/runs")/name
    result=json.loads((d/"result.json").read_text())
    p={int(float(r["elapsed_s"])):float(r["pnl"]) for r in csv.DictReader((d/"pnl.csv").open())}
    def at(t):
        while t not in p and t>0:t-=1
        return p.get(t,0.)
    end=max(p);delta=[at(min(t+25,end))-at(t) for t in range(0,end,25)]
    return dict(pnl=result["pnl"],h1=p[1800],h2=p[3599]-p[1800],penalty=result["breach_penalty"],neg25=sum(x<0 for x in delta))
b=metrics("base-r2regime")
grid=json.loads(Path("sprint/lane4/grid.json").read_text())
rows=[]
print("cfg | PnL | Δ | ΔH1 | ΔH2 | penalty | ztrátová 25s okna")
print(f"baseline | {b['pnl']:.2f} | 0 | 0 | 0 | {b['penalty']:.2f} | {b['neg25']}")
for cfg in grid["configs"]:
    if not Path("sprint/runs/lane4-"+cfg["cfg"]+"/result.json").exists():continue
    m=metrics("lane4-"+cfg["cfg"])
    m.update(cfg=cfg["cfg"],delta=m["pnl"]-b["pnl"],dh1=m["h1"]-b["h1"],dh2=m["h2"]-b["h2"],source=cfg["source"])
    m["accepted"]=m["dh1"]>0 and m["dh2"]>0 and m["penalty"]<=b["penalty"]
    rows.append(m)
    print(f"{m['cfg']} | {m['pnl']:.2f} | {m['delta']:+.2f} | {m['dh1']:+.2f} | {m['dh2']:+.2f} | {m['penalty']:.2f} | {m['neg25']}")
if rows and rows[0]["cfg"]=="off":
    assert rows[0]["delta"]==rows[0]["dh1"]==rows[0]["dh2"]==0, "OFF differs from baseline"
    assert rows[0]["penalty"]==b["penalty"]
accepted=[r for r in rows if r["accepted"]]
print("ACCEPTED",[r["cfg"] for r in accepted])
print("BEST",max(accepted,key=lambda r:r["pnl"])["source"] if accepted else "sprint/strats/r2regime.py (baseline)")
Path("sprint/lane4/results.json").write_text(json.dumps(dict(baseline=b,results=rows),indent=2)+"\n")
