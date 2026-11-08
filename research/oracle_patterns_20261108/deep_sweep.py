"""Deep resting liquidity vs sweeps (train only, market-only replay trades).
For each aggressive market order (taker id), first fill price = pre-sweep touch on the maker side.
A hypothetical back-of-queue resting order at P = touch + k ticks (away from mid) fills
  min(Q, traded volume at prices beyond P + unfilled remainder if the taker limit reaches P).
Report fill lots per k and the maker markout (aligned) vs mid at t+h. A=[0,1350 s), B=[1350,3600)."""
import sys
import numpy as np, pandas as pd
sys.path.insert(0, "research/oracle_patterns_20261108")
from load import features
tr = pd.read_csv("logs/oracle_patterns/noop_train/trades.csv")
ev = pd.read_pickle("logs/oracle_patterns/events.pkl")
f = features(["timestamp_us", "mid"])
ts = f.timestamp_us.values.astype(np.int64); mid = f.mid.ffill().values
def at(t): return np.minimum(np.searchsorted(ts, t, side="right") - 1, len(ts) - 1)
ins = ev[ev.operation == "Insert"].set_index("order_id")[["price_ticks", "quantity_lots", "time_in_force"]]
tr["taker"] = tr.taker_order_id.astype(np.int64)
g = tr.groupby("taker")
first = g.agg(t=("timestamp_us", "first"), side=("taker_side", "first"), traded=("quantity", "sum"),
              p0=("price", "first"), pmax=("price", "max"), pmin=("price", "min"))
first = first.join(ins, how="left")
first["s"] = np.where(first.side == "B", 1, -1)  # taker direction
first["rem"] = (first.quantity_lots - first.traded).clip(lower=0)
first["rem"] = np.where(first.time_in_force == "F", first.rem, 0)  # LIMIT remainder rests, not available to us
# volume by (taker, price)
vp = tr.groupby(["taker", "price"]).quantity.sum()
print("takers", len(first), " multi-level sweeps", (first.pmax != first.pmin).sum())
Q = 200
H = [100_000, 1_000_000, 5_000_000, 30_000_000]
mids = {h: mid[at(first.t.values + h)] for h in H}
rows = []
vp_df = vp.reset_index()
vp_df = vp_df.merge(first[["p0", "s"]], left_on="taker", right_index=True)
vp_df["depth"] = vp_df.s * (vp_df.price - vp_df.p0)  # ticks beyond the pre-sweep touch
for k in (1, 2, 3, 4, 5, 6, 8, 10):
    beyond = vp_df[vp_df.depth > k].groupby("taker").quantity.sum()
    vol = first.index.map(beyond).fillna(0).values
    P = first.p0.values + first.s.values * k
    reach = first.s.values * (first.price_ticks.values - P) >= 0
    avail = vol + np.where(reach, first.rem.values, 0)
    fill = np.minimum(Q, avail)
    m = fill > 0
    for per, pm in (("A", first.t.values < 1_350_000_000), ("B", first.t.values >= 1_350_000_000)):
        mm = m & pm
        r = dict(k=k, per=per, events=mm.sum(), lots=fill[mm].sum())
        for h in H:
            # we are the maker on the opposite side: edge = s*(P - mid(t+h))
            r[f"e{h//1000}"] = np.average(first.s.values[mm] * (P[mm] - mids[h][mm]), weights=fill[mm]) if mm.any() else np.nan
        rows.append(r)
pd.set_option("display.width", 250)
print(pd.DataFrame(rows).round(2).to_string(index=False))
