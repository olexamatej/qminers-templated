# Train-only oracle analysis step (run from repo root). See README.md.
import sys; sys.path.insert(0, "research/oracle_patterns_20261108")
from load import *
o = pd.read_pickle("logs/oracle_patterns/orders.pkl")
f = features(["event_index","timestamp_us","mid","bid","ask","valid_book"])
f["mid"] = f.mid.ffill()
f.to_pickle("logs/oracle_patterns/mid.pkl")
ts = f.timestamp_us.values; mid = f.mid.values
# inventory as of each event (after fills at ready time; approximate: fill applies at first event with ts>=ready)
fill_ev = np.searchsorted(ts, o.ready_us.values, side="left")
inv_delta = np.zeros(len(f)); np.add.at(inv_delta, np.minimum(fill_ev, len(f)-1), o.signed_fill.values)
inv = np.cumsum(inv_delta)
dmid = np.diff(mid, append=mid[-1])  # change from event i to i+1, held inv[i]
carry = inv * dmid
a = np.abs(inv)
for lo, hi in [(0,50),(50,100),(100,101),(101,500),(500,1001)]:
    m = (a>=lo)&(a<hi)
    dur = np.diff(ts, append=ts[-1])[m].sum()/1e6
    print(f"|inv| in [{lo},{hi}): carry={carry[m].sum():>12,.0f}  time={dur:8.1f}s")
exec_cost = (o.signed_fill*(o.vwap - o.mid)).sum()
print("total carry", carry.sum(), " exec cost vs send mid", exec_cost)
# execution vs mid at fill-time event
o["mid_fill"] = mid[np.minimum(fill_ev, len(mid)-1)]
o["mid_send"] = o.mid
print("exec cost vs fill-time mid", (o.signed_fill*(o.vwap - o.mid_fill)).sum())
# markouts per order by size class
for h in [0.1, 1, 5, 30, 120]:
    j = np.minimum(np.searchsorted(ts, o.ready_us.values + int(h*1e6)), len(mid)-1)
    o[f"mo_{h}"] = o.sign*(mid[j]-o.vwap)
o["cls"] = pd.cut(o.filled, [0,20,100,199,250,1300], labels=["1-20","21-100","101-199","200-250","251+"])
print(o.groupby("cls", observed=True)[["filled"]+[c for c in o if c.startswith("mo_")]].agg(["count","mean"]).round(2).to_string())
o.to_pickle("logs/oracle_patterns/orders.pkl")
np.save("logs/oracle_patterns/inv.npy", inv)
