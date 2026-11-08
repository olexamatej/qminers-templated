# Train-only oracle analysis step (run from repo root). See README.md.
import sys; sys.path.insert(0, "research/oracle_patterns_20261108")
from load import *
o = oracle_orders()
f = features(["event_index","timestamp_us","bid","ask","mid","spread"])
o = o.merge(f, on="event_index", how="left")
o.to_pickle("logs/oracle_patterns/orders.pkl")
print(o.describe().T[["mean","50%","min","max"]])
print("fill ratio", o.filled.sum()/o.qty.sum())
# limit vs touch at send
o["lim_vs_touch"] = np.where(o.sign>0, o.price-o.ask, o.bid-o.price)
print("limit beyond touch (ticks):", o.lim_vs_touch.value_counts().head(10).to_dict())
print("qty dist:", o.qty.value_counts().head(15).to_dict())
print("inv_after dist:", o.inv_after.round(-1).value_counts().head(20).to_dict())
