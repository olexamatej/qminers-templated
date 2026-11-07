"""Re-derive fold PnL/penalty/plan/fit/dataset for all R2 runs from raw receipts (read-only on lead checkout)."""
import json, sys, pathlib
import pandas as pd
RUNS = pathlib.Path(sys.argv[1])
rows = []
for d in sorted(RUNS.glob("20261107T*")):
    try:
        req = json.loads((d / "request.json").read_text())
        out = json.loads((d / "outcome.json").read_text())
    except FileNotFoundError:
        continue
    ev = req.get("evaluation") or {}
    folds = []
    pen = 0.0
    csv_ok = True
    for f in sorted((d / "folds").glob("*")) if (d / "folds").exists() else []:
        fo = json.loads((f / "outcome.json").read_text())
        m = fo["metrics"]
        folds.append(round(m["pnl"], 2))
        pen += m["breach_penalty"]
        p = pd.read_csv(f / "pnl.csv")
        if abs(p.pnl.iloc[-1] - m["pnl"]) > 0.01:
            csv_ok = False
    cand = req["candidate"]
    rows.append(dict(
        run=d.name, strat=pathlib.Path(cand["strategy"]).name, hyp=(req.get("hypothesis") or {}).get("revision"),
        fit=ev.get("fit"), mav=ev.get("model_available_us"), plan=(ev.get("plan_sha256") or "")[:8],
        ds=req["dataset"]["id"][:8], seg=req["segment"]["name"], n=len(folds),
        total=round(sum(folds), 2), pen=round(pen, 2), worst=min(folds) if folds else None,
        folds=folds, csv_last_eq_metric=csv_ok, outcome_total=out.get("total_pnl", out.get("pnl")),
        backend=out.get("backend"), dirty=bool(req.get("git", {}).get("tracked_changes")),
        head=req.get("git", {}).get("head", "")[:8], strat_sha=cand["source_sha256"].get(cand["strategy"], "")[:8],
    ))
df = pd.DataFrame(rows)
pd.set_option("display.width", 250, "display.max_columns", 30, "display.max_colwidth", 60, "display.max_rows", 200)
print(df.drop(columns=["folds"]).to_string())
df.to_json(pathlib.Path(__file__).with_name("receipts.json"), orient="records", indent=1)
