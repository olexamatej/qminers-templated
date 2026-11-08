"""Bucketed fill markouts of C003 (continuous train replay). A = [0,1350 s) selection, B = [1350,3600) check.
markout_h = sign*(mid(t+h) - price) per lot (spread included); sums are lot-weighted ticks."""
import sys
import numpy as np, pandas as pd
sys.path.insert(0, "research/oracle_patterns_20261108")
from load import features
f = features(["timestamp_us", "mid"])
ts = f.timestamp_us.values.astype(np.int64); mid = f.mid.ffill().values
st = np.load("logs/oracle_patterns/c003_state.npz")
d = pd.read_pickle("logs/oracle_patterns/c003_fills.pkl")
def at(t): return np.minimum(np.searchsorted(ts, t, side="right") - 1, len(ts) - 1)
for h in (1, 5, 30):
    d[f"m{h}"] = d.sign * (mid[at(d.ts.values + h * 1_000_000)] - d.price) * d.qty
k = at(d.ts.values - 1)  # state at the last callback before the fill
d["regime"] = st["regime"][k]; d["vol"] = st["vol"][k]; d["fv"] = st["fv"][k]
d["spread"] = d.a1 - d.b1
d["apred"] = d.sign * d.pred
d["role"] = np.where(d.sign * d.inv_before < 0, "reduce", "open")
d["per"] = np.where(d.ts < 1_350_000_000, "A", "B")
d["kindn"] = d.kind.map({8: "take", 0: "touch", 1: "improve", -1: "deep", 9: "unwind"})
d.to_pickle("logs/oracle_patterns/c003_fills_x.pkl")
def tab(by):
    g = d.groupby(by + ["per"]).agg(lots=("qty", "sum"), m1=("m1", "sum"), m5=("m5", "sum"), m30=("m30", "sum")).unstack("per")
    for h in ("m1", "m5", "m30"):
        for p in ("A", "B"):
            g[(h + "/lot", p)] = (g[(h, p)] / g[("lots", p)]).round(2)
    cols = [("lots", "A"), ("lots", "B")] + [(h, p) for h in ("m5",) for p in "AB"] + [(h + "/lot", p) for h in ("m1", "m5", "m30") for p in "AB"]
    print(g[cols].round(0).to_string(), "\n")
pd.set_option("display.width", 250)
tab(["kindn", "regime"])
tab(["kindn", "role"])
tab(["kindn", "spread"])
d["apred_b"] = pd.cut(d.apred, [-9, -0.6, 0, 0.6, 0.85, 1.2, 9])
tab(["kindn", "apred_b"])
