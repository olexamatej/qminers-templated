"""Shared loaders: oracle (hindsight IOC) actual train-prefix fills + causal tape features.

Train-only: rows < 1,439,836 (t < 3600 s). Oracle log produced by running
strategies/round3_hindsight_ioc.py on the train-prefix CSV (see README).
"""
import ast, json
import numpy as np
import pandas as pd

ROOT = "/home/lufy/hackathons/qminers/qminers-templated"
TRAIN_ROWS = 1_439_836
LOG = f"{ROOT}/logs/oracle_patterns/oracle_train"


def schedule():
    src = open(f"{ROOT}/strategies/round3_hindsight_ioc.py").read()
    start = src.index("SCHEDULE = ") + len("SCHEDULE = ")
    end = src.index("\n", start)
    sched = ast.literal_eval(src[start:end])
    df = pd.DataFrame(sched, columns=["event_index", "sign", "price", "qty"])
    return df[df.event_index < TRAIN_ROWS].reset_index(drop=True)


def oracle_orders():
    """One row per user IOC: send event, side, limit, qty, filled qty, vwap."""
    sched = schedule()
    subs = []
    for line in open(f"{LOG}/run.jsonl"):
        r = json.loads(line)
        if r["kind"] == "strategy_order_submitted":
            p = r["payload"]
            subs.append((p["order_id"], r["timestamp_us"], p["ready_at_us"]))
    subs = pd.DataFrame(subs, columns=["order_id", "send_us", "ready_us"])
    assert len(subs) == len(sched), (len(subs), len(sched))
    df = pd.concat([sched, subs], axis=1)
    tr = pd.read_csv(f"{LOG}/trades.csv")
    tr = tr[tr.taker_owner == "user"]
    g = tr.assign(notional=tr.price * tr.quantity).groupby("taker_order_id").agg(
        filled=("quantity", "sum"), notional=("notional", "sum"), n_levels=("price", "nunique"))
    df = df.merge(g, left_on="order_id", right_index=True, how="left").fillna({"filled": 0, "notional": 0, "n_levels": 0})
    df["vwap"] = df.notional / df.filled.replace(0, np.nan)
    df["signed_fill"] = df.sign * df.filled
    df["inv_after"] = df.signed_fill.cumsum()
    df["inv_before"] = df.inv_after - df.signed_fill
    return df


def features(cols=None):
    return pd.read_csv(f"{ROOT}/data/tape_toolbox/round3-train-v1/features.csv.gz", usecols=cols)


def events():
    return pd.read_csv(f"{ROOT}/data/tape_toolbox/round3-train-v1/events.csv.gz")
