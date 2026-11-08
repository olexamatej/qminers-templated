"""Robustness of the momentum-continuation trigger: per 720 s block, median/trimmed edge,
round-trip edge (exit crossing the spread), and dependence on spread/regime."""
import sys
import numpy as np, pandas as pd
sys.path.insert(0, "research/oracle_patterns_20261108")
from load import features
f = features(["timestamp_us","bid","ask","mid","spread","signed_volume_100ms","bid_visible","ask_visible"])
ts = f.timestamp_us.values.astype(np.int64)
bid = f.bid.ffill().values; ask = f.ask.ffill().values; mid = f.mid.ffill().values
def at(t): return np.minimum(np.searchsorted(ts, t, side="right") - 1, len(ts) - 1)
LAT = 5_000
def run(win, thr, hold, cool=500_000):
    dm = mid - mid[at(ts - win)]
    res = []
    for d in (1, -1):
        idx = np.where(d*dm >= thr)[0]
        keep=[]; last=-10**12
        for i in idx:
            if ts[i]-last >= cool: keep.append(i); last=ts[i]
        k = np.array(keep)
        e = at(ts[k]+LAT); x = at(ts[k]+LAT+hold)
        entry = np.where(d>0, ask[e], bid[e]); exit_rt = np.where(d>0, bid[x], ask[x])
        res.append(pd.DataFrame(dict(t=ts[k]/1e6, d=d, mid_edge=d*(mid[x]-entry), rt_edge=d*(exit_rt-entry),
                                     spread=(ask-bid)[k])))
    return pd.concat(res)
pd.set_option("display.width", 250)
for win, thr in [(50_000,3),(100_000,3),(100_000,4),(300_000,6)]:
    for hold in (1_000_000, 3_000_000):
        r = run(win, thr, hold)
        r["blk"] = (r.t//720).astype(int)
        g = r.groupby("blk").rt_edge.agg(["count","mean"]).round(2)
        top = r.rt_edge.sort_values(ascending=False)
        print(f"win={win//1000}ms thr={thr} hold={hold//1000}ms n={len(r)} mid_edge={r.mid_edge.mean():.2f} rt_edge={r.rt_edge.mean():.2f} "
              f"median={r.rt_edge.median():.2f} trim5%={r.rt_edge.clip(*r.rt_edge.quantile([.05,.95])).mean():.2f} "
              f"ex-top10={top.iloc[10:].mean():.2f} hit={np.mean(r.rt_edge>0):.2f}")
        print("   per 720s block mean rt:", g["mean"].tolist(), " n:", g["count"].tolist())
        print("   by spread at trigger:", r.groupby(r.spread.clip(upper=4)).rt_edge.agg(["count","mean"]).round(2).to_dict("index"))

print("\n=== spread==1 subset, liquidity at touch (t+5ms) ===")
bq = f.bid_visible.values  # placeholder to keep columns loaded
F2 = features(["bid_q","ask_q"])
for win, thr in [(50_000,3),(100_000,3),(100_000,4)]:
    for hold in (500_000, 1_000_000, 2_000_000, 3_000_000, 5_000_000):
        r = run(win, thr, hold)
        k = np.searchsorted(ts, (r.t.values*1e6).round().astype(np.int64))
        r = r[r.spread==1]
        r["blk"] = (r.t//720).astype(int)
        print(f"win={win//1000} thr={thr} hold={hold//1000}ms n={len(r)} rt={r.rt_edge.mean():.2f} ex-top10={r.rt_edge.sort_values().iloc[:-10].mean():.2f} blocks={r.groupby('blk').rt_edge.mean().round(2).tolist()}")
r = run(100_000, 3, 1_000_000); r = r[r.spread==1]
e = at((r.t.values*1e6).round().astype(np.int64)+LAT)
touch_q = np.where(r.d>0, F2.ask_q.values[e], F2.bid_q.values[e])
print("touch qty on entry side at t+5ms quantiles:", np.nanpercentile(touch_q,[10,25,50,75,90]))
