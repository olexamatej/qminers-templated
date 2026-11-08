"""Read-only collector: campaign runs -> timing, git identity, criterion snapshot, fold PnLs.

Usage: python3 -I collect_runs.py <repo_root> <out.json>
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

root = Path(sys.argv[1])
out = Path(sys.argv[2])
CAMP = "r2-20261107-193000z-information-first"
HYP = root / "experiments/hypotheses" / CAMP

registered = {}
for p in sorted(HYP.glob("r*.json")):
    d = json.loads(p.read_text())
    registered[f"{CAMP}-r{d['revision']}"] = d


def commit_time(sha):
    if not sha:
        return None
    r = subprocess.run(["git", "-C", str(root), "show", "-s", "--format=%cI", sha],
                       capture_output=True, text=True)
    return r.stdout.strip() or None


rows = []
for rd in sorted((root / "experiments/runs").iterdir()):
    req_p = rd / "request.json"
    if not req_p.exists():
        continue
    req = json.loads(req_p.read_text())
    cand = req.get("candidate", {})
    if not str(cand.get("candidate", "")).startswith(CAMP):
        continue
    oc_p = rd / "outcome.json"
    oc = json.loads(oc_p.read_text()) if oc_p.exists() else {}
    folds = oc.get("folds", [])
    ev = req.get("evaluation", {})
    hrev = cand.get("hypothesis_revision")
    reg = registered.get(hrev, {})
    snap = req.get("hypothesis", {})
    rows.append({
        "run": rd.name,
        "candidate": cand.get("candidate"),
        "strategy": cand.get("strategy"),
        "params": cand.get("params"),
        "hypothesis_revision": hrev,
        "hyp_created_utc": reg.get("created_utc"),
        "criterion_snapshot_matches_registry": snap.get("success_criterion") == reg.get("success_criterion"),
        "candidate_created_utc": cand.get("created_utc"),
        "run_created_utc": req.get("created_utc"),
        "git_head": req.get("git", {}).get("head"),
        "git_head_commit_utc": commit_time(req.get("git", {}).get("head")),
        "git_tracked_changes_empty": req.get("git", {}).get("tracked_changes") == "",
        "attribution": req.get("attribution"),
        "protocol": ev.get("protocol"),
        "fit": ev.get("fit"),
        "plan_sha256": ev.get("plan_sha256"),
        "folds_n": len(ev.get("folds", [])),
        "status_exit": oc.get("exit_code"),
        "fold_pnl": [f["metrics"]["pnl"] for f in folds],
        "fold_penalty": [f["metrics"]["breach_penalty"] for f in folds],
        "fold_dd": [f["metrics"]["drawdown_sampled"] for f in folds],
        "fold_volume": [f["metrics"]["traded_volume"] for f in folds],
        "fold_end_inventory": [f["metrics"]["inventory"] for f in folds],
        "fold_inv_q50": [f["metrics"].get("abs_inventory_q50") for f in folds],
        "total": round(sum(f["metrics"]["pnl"] for f in folds), 2) if folds else None,
        "penalty": round(sum(f["metrics"]["breach_penalty"] for f in folds), 2) if folds else None,
        "outcome_sha256": hashlib.sha256(oc_p.read_bytes()).hexdigest() if oc_p.exists() else None,
    })

out.write_text(json.dumps({"runs": rows}, indent=1))
print(len(rows), "runs")
