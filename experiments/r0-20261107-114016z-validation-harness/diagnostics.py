"""Compact diagnostics from bounded debug runs. No invented ACCEPTED events."""
import argparse
import bisect
from collections import Counter
import csv
import json
from pathlib import Path


def analyze(logs, end_us, horizons=(5000, 50000, 250000)):
    logs = Path(logs)
    with (logs/"trades.csv").open() as f:
        matches = list(csv.DictReader(f))
    user = [r for r in matches if "user" in (r["maker_owner"],r["taker_owner"])]
    counts, volumes = Counter(), Counter()
    for r in user:
        role = "maker" if r["maker_owner"] == "user" else "taker"
        counts[role] += 1
        volumes[role] += int(r["quantity"])
    private, snapshots = [], []
    last_observed = None
    with (logs/"run.jsonl").open() as f:
        for line in f:
            row = json.loads(line)
            last_observed = max(last_observed or 0,row["timestamp_us"])
            if row["kind"] == "private_order_event":
                private.append(row["payload"])
            elif row["kind"] == "public_snapshot":
                s = row["payload"]
                mid = (s["bids"][0]["price"]+s["asks"][0]["price"])/2 if s["bids"] and s["asks"] else None
                snapshots.append((row["timestamp_us"],mid))
    times = [s[0] for s in snapshots]
    markouts = []
    for horizon in horizons:
        values, delays = [], []
        for fill in user:
            t = int(fill["timestamp_us"])
            target = t+horizon
            if target > end_us:
                continue
            i = bisect.bisect_left(times,target)
            if i == len(times) or snapshots[i][1] is None:
                continue
            # taker B buys; maker user has opposite sign.
            sign = (1 if fill["taker_side"] == "B" else -1) * (1 if fill["taker_owner"] == "user" else -1)
            values.append(sign*(snapshots[i][1]-int(fill["price"])))
            delays.append(times[i]-target)
        markouts.append(dict(horizon_us=horizon,reference="public midpoint diagnostic, per match unweighted",
                             covered=len(values), total=len(user), censored=len(user)-len(values),
                             mean_ticks=sum(values)/len(values) if values else None,
                             max_observation_delay_us=max(delays,default=None)))
    with (logs/"events.csv").open() as f:
        events = list(csv.DictReader(f))
    sent = {r["order_id"]:int(r["timestamp_us"]) for r in events if r["source"]=="user" and r["operation"]=="send"}
    waits = [e["timestamp_us"]-sent[e["order_id"]] for e in private
             if e["status"] in ("filled","partially_filled") and e["order_id"] in sent]
    return dict(matches=dict(counts),volume=dict(volumes),
                lifecycle=dict(Counter(e["status"] for e in private)),
                user_operations=dict(Counter(r["operation"] for r in events if r["source"]=="user")),
                fill_wait_us=waits, markouts=markouts,
                endpoint_requested_us=end_us,last_logged_internal_us=last_observed,
                eof_matches=sum(int(r["timestamp_us"])>end_us for r in user),
                eof_volume=sum(int(r["quantity"]) for r in user if int(r["timestamp_us"])>end_us),
                actual_final_internal_us="not observed; last_logged_internal_us is a lower bound",
                queue_ahead="not implemented", executable_sweep_markout="not implemented",
                eof_pnl_contribution="not implemented; requires observer before drain")


if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("logs");p.add_argument("end_us",type=int)
    a=p.parse_args()
    print(json.dumps(analyze(Path(a.logs),a.end_us),indent=2))
