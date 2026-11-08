"""Marginal take edge by C003 take-signal bucket and regime (continuous train replay state).
Take signal: gated -> pred + fv_signal (threshold VT_TH 0.5); regular -> pred (threshold TAKE_TH 0.85 / cal_r).
Entry at the touch at t+5 ms (spread 1 at t), value at mid(t+5ms+H). Declustered 50 ms per direction.
A = [0,1350 s), B = [1350,3600 s)."""
import sys
import numpy as np, pandas as pd
sys.path.insert(0, "research/oracle_patterns_20261108")
from load import features
f = features(["timestamp_us", "bid", "ask", "mid"])
ts = f.timestamp_us.values.astype(np.int64)
bid = f.bid.ffill().values; ask = f.ask.ffill().values; mid = f.mid.ffill().values
st = np.load("logs/oracle_patterns/c003_state.npz")
assert (st["ts"] == ts).all()
def at(t): return np.minimum(np.searchsorted(ts, t, side="right") - 1, len(ts) - 1)
reg = st["regime"]; sig = np.where(reg == 1, st["pred"] + st["fv"], st["pred"])
e = at(ts + 5_000)
rows = []
for r, edges in ((1, [0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 9]), (0, [0.5, 0.6, 0.7, 0.85, 1.0, 1.2, 9])):
    for lo, hi in zip(edges[:-1], edges[1:]):
        for d in (1, -1):
            m = (reg == r) & (ask - bid == 1) & (d * sig >= lo) & (d * sig < hi)
            idx = np.where(m)[0]
            keep = []; last = -10**12
            for i in idx:
                if ts[i] - last >= 50_000: keep.append(i); last = ts[i]
            k = np.array(keep, dtype=int)
            if len(k) == 0: continue
            entry = ask[e[k]] if d > 0 else bid[e[k]]
            for H in (1_000_000, 5_000_000):
                x = mid[at(ts[k] + 5_000 + H)]
                ed = d * (x - entry)
                for per, pm in (("A", ts[k] < 1_350_000_000), ("B", ts[k] >= 1_350_000_000)):
                    rows.append(dict(regime=r, bucket=f"[{lo},{hi})", H=H // 1000, per=per, n=pm.sum(), edge=ed[pm].mean() if pm.any() else np.nan, d=d))
t = pd.DataFrame(rows)
g = t.groupby(["regime", "bucket", "H", "per"]).apply(lambda x: pd.Series({"n": x.n.sum(), "edge": np.average(x.edge.fillna(0), weights=x.n) if x.n.sum() else np.nan}), include_groups=False)
print(g.unstack(["H", "per"]).round(2).to_string())

print("\n=== regular state, |sig| >= 0.7: edge by time since last mid change ===")
chg = np.r_[True, np.diff(mid) != 0]
last_chg = np.maximum.accumulate(np.where(chg, ts, 0))
tsl = ts - last_chg
rows = []
for lo in (0.7, 0.85):
    for tlo, thi in ((0, 20_000), (20_000, 50_000), (50_000, 100_000), (100_000, 10**12)):
        for d in (1, -1):
            m = (reg == 0) & (ask - bid == 1) & (d * sig >= lo) & (d * sig < (0.85 if lo == 0.7 else 99)) & (tsl >= tlo) & (tsl < thi)
            idx = np.where(m)[0]; keep = []; last = -10**12
            for i in idx:
                if ts[i] - last >= 200_000: keep.append(i); last = ts[i]
            k = np.array(keep, dtype=int)
            if not len(k): continue
            entry = ask[e[k]] if d > 0 else bid[e[k]]
            for H in (1_000_000, 5_000_000):
                ed = d * (mid[at(ts[k] + 5_000 + H)] - entry)
                for per, pm in (("A", ts[k] < 1_350_000_000), ("B", ts[k] >= 1_350_000_000)):
                    rows.append(dict(sig=lo, tsl=f"[{tlo//1000},{min(thi,10**9)//1000})ms", H=H//1000, per=per, n=pm.sum(), s=ed[pm].sum()))
t = pd.DataFrame(rows).groupby(["sig", "tsl", "H", "per"])[["n", "s"]].sum()
t["edge"] = t.s / t.n
print(t[["n", "edge"]].unstack(["H", "per"]).round(2).to_string())
