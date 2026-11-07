"""Local research harness, never a submission artifact. Python 3.13, stdlib only."""
from __future__ import annotations

import argparse
import ast
import csv
import gzip
import hashlib
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[2]
SETTINGS = dict(public_depth=20, order_accept_delay_ms=5, max_position=100,
                max_potential_position=1000, position_breach_penalty_per_second=10000)
ENDPOINT = "isolated prefix inclusive E; standard engine EOF pending drain"


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2) + "\n")


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args], text=True)


def open_tape(path):
    return gzip.open(path, "rt", newline="") if str(path).endswith(".gz") else Path(path).open(newline="")


def timestamp(row):
    # Deliberately identical to official parser, including floating point rounding.
    return int(round(float(row["Time"]) * 1_000_000))


def manifest(path, origin="unknown", round_name="unknown"):
    path = Path(path).resolve()
    csv_hash = hashlib.sha256()
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            csv_hash.update(chunk)
    first = last = None
    count = 0
    with open_tape(path) as f:
        for row in csv.DictReader(f):
            t = timestamp(row)
            if last is not None and t < last:
                raise ValueError("Nonchronological tape")
            if first is None:
                first = t
            last = t
            count += 1
    if not count:
        raise ValueError("Empty tape")
    return dict(schema_version=1, path=str(path), origin=origin, round=round_name,
                archive_sha256=sha(path) if path.suffix == ".gz" else None,
                csv_sha256=csv_hash.hexdigest(), row_count=count,
                first_us=first, last_us=last, units="microseconds",
                access="development; aggregate inspection already disclosed; not private holdout")


def make_plan(data):
    a, z = data["first_us"], data["last_us"]
    cuts = [a] + [a + (z-a)*n//5 for n in (2, 3, 4)] + [z+1]
    if len(set(cuts)) != 5:
        raise ValueError("Tape too short for four nonempty time intervals")
    return dict(schema_version=1, data=data, endpoint=ENDPOINT,
                windows={name: dict(start_us=s, end_us=e-1, reserved=name == "final")
                         for name, s, e in zip(("train", "validation1", "validation2", "final"),
                                               cuts, cuts[1:])})


def prefix(path, end_us, destination):
    count, last = 0, None
    with open_tape(path) as src, Path(destination).open("w", newline="") as dst:
        reader = csv.DictReader(src)
        writer = csv.DictWriter(dst, fieldnames=reader.fieldnames, lineterminator="\n")
        writer.writeheader()
        for row in reader:
            t = timestamp(row)
            if t > end_us:
                break
            writer.writerow(row)
            count += 1
            last = t
    if not count:
        raise ValueError("No rows in prefix")
    return dict(rows=count, last_market_us=last, sha256=sha(destination))


def gated_source(source, start_us):
    """Explicit warmup contract: hook receives causal data; no order side effects."""
    tree = ast.parse(source)
    classes = [n for n in tree.body if isinstance(n, ast.ClassDef)
               and any(isinstance(b, ast.Name) and b.id == "BaseStrategy" for b in n.bases)]
    if len(classes) != 1:
        raise ValueError("Require exactly one direct BaseStrategy subclass")
    cls = classes[0]
    methods = {n.name: n for n in cls.body if isinstance(n, ast.FunctionDef)}
    if "on_warmup" not in methods:
        raise ValueError("Local measurement source must define on_warmup(snapshot, trades); use pass for no features")
    callback = methods["on_order_book_change"]
    callback.name = "_measurement_active_callback"
    additions = ast.parse(f"""
def on_order_book_change(self, snapshot, trades):
    if self.now_us() < {start_us}:
        return self.on_warmup(snapshot, trades)
    return self._measurement_active_callback(snapshot, trades)
def send_order(self, order):
    if self.now_us() < {start_us}:
        raise RuntimeError("Order attempted during warmup")
    return super().send_order(order)
def cancel_order(self, order_id):
    if self.now_us() < {start_us}:
        raise RuntimeError("Cancel attempted during warmup")
    return super().cancel_order(order_id)
def modify_order(self, order_id, new_quantity):
    if self.now_us() < {start_us}:
        raise RuntimeError("Modify attempted during warmup")
    return super().modify_order(order_id, new_quantity)
""").body
    if any(name in methods for name in ("send_order", "cancel_order", "modify_order")):
        raise ValueError("Order API overrides unsupported")
    cls.body.extend(additions)
    return "# LOCAL MEASUREMENT SNAPSHOT; activation_us=" + str(start_us) + "\n" + ast.unparse(ast.fix_missing_locations(tree)) + "\n"


def summarize(run):
    run = Path(run)
    result = json.loads((run/"result.json").read_text())
    with (run/"pnl.csv").open() as f:
        points = [(float(r["elapsed_s"]), float(r["pnl"])) for r in csv.DictReader(f)]
    provenance = json.loads((run/"provenance.json").read_text())
    activation_elapsed = (provenance["window"]["start_us"]-provenance["data"]["first_us"])/1_000_000
    points = [point for point in points if point[0] >= activation_elapsed]
    peak = 0.0
    drawdown = 0.0
    for _, pnl in points:
        peak = max(peak, pnl)
        drawdown = max(drawdown, peak-pnl)
    status = json.loads((run/"status.json").read_text())
    return dict(**result, runtime_s=status["elapsed_s"], sampled_max_drawdown=drawdown,
                curve_sampling="engine 1s samples plus final EOF-drained point at last market row",
                sample_intervals_s=sorted(set(round(b[0]-a[0], 9) for a,b in zip(points,points[1:]))))


def run(plan_path, window_name, strategy, runs, *, timeout=900, diagnostic=False,
        allow_final=False, baseline=None):
    plan = json.loads(Path(plan_path).read_text())
    window = plan["windows"][window_name]
    if window["reserved"] and not allow_final:
        raise ValueError("Reserved final requires explicit --allow-final for frozen shortlist")
    source_data = plan["data"]
    data_path = Path(source_data["path"])
    expected = source_data["archive_sha256"] or source_data["csv_sha256"]
    if sha(data_path) != expected:
        raise ValueError("Data identity changed since split registration")
    run_dir = Path(runs).resolve() / (datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S") + "-" + uuid4().hex[:10])
    run_dir.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    dump(run_dir/"plan.json", plan)
    shutil.copyfile(strategy, run_dir/"source.py")
    (run_dir/"strategy.py").write_text(gated_source(Path(strategy).read_text(), window["start_us"]))
    # Large prefix/logs are outside compact evidence and remain ignored by Git.
    logs = ROOT/"logs"/run_dir.name
    logs.mkdir(parents=True, exist_ok=False)
    tape = logs/"prefix.csv"
    tape_info = prefix(data_path, window["end_us"], tape)
    cmd = [sys.executable, "-m", "simulator.main", "--strategy", str(run_dir/"strategy.py"),
           "--backtest", str(tape), "--log-dir", str(logs), "--public-depth", "20"]
    if not diagnostic:
        cmd.append("--no-logs")
    else:
        cmd += ["--run-log-level", "debug"]
    (run_dir/"command.txt").write_text(shlex.join(cmd)+"\n")
    provenance = dict(utc=datetime.now(timezone.utc).isoformat(), source_sha256=sha(strategy),
                      snapshot_sha256=sha(run_dir/"strategy.py"), data=source_data,
                      prefix=tape_info, window=window, endpoint=ENDPOINT, baseline=baseline,
                      settings=SETTINGS, simulator_commit=git("rev-parse", "HEAD").strip(),
                      simulator_sha256={p.name: sha(p) for p in sorted((ROOT/"simulator").glob("*.py"))},
                      lock_sha256=sha(ROOT/"uv.lock"), python=sys.version,
                      logs=str(logs), role="candidate" if baseline else "baseline",
                      warmup="explicit on_warmup; order API guarded; no ledger reset",
                      parameters="source.py and activation start_us")
    dump(run_dir/"provenance.json", provenance)
    (run_dir/"provenance.md").write_text("Local isolated-window measurement. See provenance.json for exact hashes/settings.\n")
    (run_dir/"code.diff").write_text(git("diff", "HEAD", "--", "simulator", "pyproject.toml", "uv.lock"))
    env = dict(os.environ, PYTHONPATH=str(ROOT))
    status = dict(exit_code=None, timed_out=False, elapsed_s=None)
    try:
        with (run_dir/"stdout.txt").open("w") as out, (run_dir/"stderr.txt").open("w") as err:
            completed = subprocess.run(cmd, cwd=ROOT, env=env, stdout=out, stderr=err, timeout=timeout)
            status["exit_code"] = completed.returncode
    except subprocess.TimeoutExpired:
        status["timed_out"] = True
    except OSError as exc:
        (run_dir/"stderr.txt").write_text(repr(exc))
    finally:
        status["elapsed_s"] = time.monotonic()-start
        dump(run_dir/"status.json", status)
        (run_dir/"exit-code.txt").write_text(str(status["exit_code"])+"\n")
    if status["exit_code"] == 0:
        for name in ("result.json", "metadata.json", "pnl.csv"):
            shutil.copyfile(logs/name, run_dir/name)
        dump(run_dir/"summary.json", summarize(run_dir))
        if diagnostic:
            from observer import observe
            observe(run_dir)
            from diagnostics import analyze
            dump(run_dir/"diagnostics.json", analyze(logs, window["end_us"]))
    return run_dir


def compare(baseline, candidate):
    a, b = [json.loads((Path(p)/"provenance.json").read_text()) for p in (baseline,candidate)]
    for key in ("data", "prefix", "window", "endpoint", "settings", "simulator_commit", "simulator_sha256", "lock_sha256"):
        if a.get(key) != b.get(key):
            raise ValueError("Unmatched comparison: "+key)
    if (Path(baseline)/"code.diff").read_bytes() != (Path(candidate)/"code.diff").read_bytes():
        raise ValueError("Unmatched engine diff")
    x, y = summarize(baseline), summarize(candidate)
    return dict(baseline=x, candidate=y, delta_pnl=y["pnl"]-x["pnl"])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="action", required=True)
    m = sub.add_parser("plan")
    m.add_argument("data"); m.add_argument("output")
    m.add_argument("--origin", default="unknown"); m.add_argument("--round", default="unknown")
    r = sub.add_parser("run")
    r.add_argument("plan"); r.add_argument("window"); r.add_argument("strategy"); r.add_argument("runs")
    r.add_argument("--timeout", type=float, default=900); r.add_argument("--diagnostic", action="store_true")
    r.add_argument("--allow-final", action="store_true"); r.add_argument("--baseline")
    c = sub.add_parser("compare"); c.add_argument("baseline"); c.add_argument("candidate")
    args = p.parse_args()
    if args.action == "plan":
        output = Path(args.output)
        with output.open("x") as f:
            json.dump(make_plan(manifest(args.data,args.origin,args.round)),f,indent=2)
    elif args.action == "run":
        print(run(args.plan,args.window,args.strategy,args.runs,timeout=args.timeout,
                  diagnostic=args.diagnostic,allow_final=args.allow_final,baseline=args.baseline))
    else:
        print(json.dumps(compare(args.baseline,args.candidate),indent=2))


if __name__ == "__main__":
    main()
