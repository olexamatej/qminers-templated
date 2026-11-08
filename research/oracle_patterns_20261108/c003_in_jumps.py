"""C003 (continuous train replay) carry and spread capture inside oracle jump episodes vs outside."""
import sys
import numpy as np, pandas as pd
sys.path.insert(0, "research/oracle_patterns_20261108")
from load import features
f = features(["timestamp_us","mid"])
ts = f.timestamp_us.values.astype(np.int64); mid = f.mid.ffill().values
oinv = np.load("logs/oracle_patterns/inv.npy")
tr = pd.read_csv("logs/oracle_patterns/c003_train/trades.csv")
ut = tr.taker_owner == "user"; um = tr.maker_owner == "user"
q = np.where(ut, np.where(tr.taker_side == "B", 1, -1), np.where(um, np.where(tr.taker_side == "B", -1, 1), 0)) * tr.quantity
tr = tr.assign(uq=q)[q != 0]
ev = np.minimum(np.searchsorted(ts, tr.timestamp_us.values, side="left"), len(ts) - 1)
d = np.zeros(len(ts)); np.add.at(d, ev, tr.uq.values); inv = np.cumsum(d)
carry = inv[:-1] * np.diff(mid)
edge = np.zeros(len(ts)); np.add.at(edge, ev, tr.uq.values * (mid[ev] - tr.price.values))  # spread capture vs mid
big = np.abs(oinv) > 300
# window: episode +- 1 s padding
dd = np.diff(big.astype(int), prepend=0, append=0)
st = np.where(dd == 1)[0]; en = np.where(dd == -1)[0]
mask = np.zeros(len(ts), bool)
for s, e in zip(st, en):
    lo, hi = np.searchsorted(ts, [ts[s] - 1_000_000, ts[min(e, len(ts)-1)] + 1_000_000])
    mask[lo:hi] = True
dur = np.diff(ts, append=ts[-1]) / 1e6
for name, m in (("jump windows", mask), ("elsewhere", ~mask)):
    print(f"{name:13s} time={dur[m].sum():7.0f}s carry={carry[m[:-1]].sum():>10,.0f} spread_capture={edge[m].sum():>10,.0f} "
          f"aligned_inv_mean={np.mean(np.sign(oinv[m]) * inv[m]):6.1f}")
# per-episode C003 carry
rows = []
for s, e in zip(st, en):
    lo, hi = np.searchsorted(ts, [ts[s] - 1_000_000, ts[min(e, len(ts)-1)] + 1_000_000])
    rows.append(dict(t=ts[s]/1e6, side=int(np.sign(oinv[s])), move=np.sign(oinv[s])*(mid[min(e,len(mid)-1)]-mid[s]),
                     c003_carry=carry[lo:hi-1].sum(), c003_spread=edge[lo:hi].sum(), inv_at_start=inv[s]*np.sign(oinv[s])))
r = pd.DataFrame(rows)
print(r.describe().round(1).to_string())
print("episodes where C003 lost carry:", (r.c003_carry < 0).sum(), "of", len(r), " total loss in those:", r.c003_carry[r.c003_carry<0].sum().round(0))
