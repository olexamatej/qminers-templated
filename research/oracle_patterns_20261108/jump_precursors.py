"""Public-observable jump precursors (train only).
Label at callback t (valid book): the move has NOT started (|mid(t+5ms) - mid(t)| < 1) and
mid(t+5ms+1s) - mid(t+5ms) >= +J (up) or <= -J (down). Features use only events a live strategy can infer from
public snapshots/trades: visible orders (within 20 ticks of the own-side touch), their sizes, disappearance
without trade (cancel), lifetimes, plus order-ID gaps (inserts never seen: far orders or non-trading IOCs).
For each feature (signed toward up where meaningful) report lift of P(jump up)/P(jump down) in its top tail,
separately for A=[0,1350 s) and B=[1350,3600)."""
import sys
import numpy as np, pandas as pd
sys.path.insert(0, "research/oracle_patterns_20261108")
from load import features
ev = pd.read_pickle("logs/oracle_patterns/events.pkl")
f = features(["event_index", "timestamp_us", "bid", "ask", "mid", "valid_book", "bid_q", "ask_q", "bid_visible",
              "ask_visible", "signed_volume_100ms", "ofi_100ms", "spread"])
ts = f.timestamp_us.values.astype(np.int64); mid = f.mid.ffill().values
bid = f.bid.ffill().values; ask = f.ask.ffill().values
N = len(f)
def at(t): return np.minimum(np.searchsorted(ts, t, side="right") - 1, N - 1)
# ---- event-level public reconstruction ----
e = ev.copy()
e["pb"] = np.r_[np.nan, bid[:-1]][e.event_index.values]; e["pa"] = np.r_[np.nan, ask[:-1]][e.event_index.values]
ins = e[e.operation == "Insert"].set_index("order_id")
cx = e[e.operation == "Cancel"].copy()
cx = cx.join(ins[["side", "quantity_lots", "price_ticks", "timestamp_us", "time_in_force"]], on="order_id", rsuffix="_ins")
# visible if within 20 ticks of own-side touch at the time
def vis(side, price, pb, pa):
    return np.where(side == "B", price >= pb - 20, price <= pa + 20)
I = e[(e.operation == "Insert") & (e.time_in_force == "G")]
I = I[vis(I.side.values, I.price_ticks.values, I.pb.values, I.pa.values)]
C = cx[(cx.time_in_force == "G")]
C = C[vis(C.side_ins.values, C.price_ticks.values, C.pb.values, C.pa.values)]
C["life"] = C.timestamp_us - C.timestamp_us_ins
# ID gaps: inserts that are IOC (non-trading ones are invisible) or far LIMIT -> unseen IDs
allins = e[e.operation == "Insert"]
trading_ioc = set(pd.read_csv("logs/oracle_patterns/noop_train/trades.csv", usecols=["taker_order_id"]).taker_order_id.astype(np.int64))
unseen = allins[((allins.time_in_force == "F") & ~allins.order_id.isin(trading_ioc)) |
                ((allins.time_in_force == "G") & ~vis(allins.side.values, allins.price_ticks.values, allins.pb.values, allins.pa.values))]
def count_series(idx, w, weights=None):
    """rolling sum over (t-w, t] of event weights placed at callback index idx"""
    a = np.zeros(N); np.add.at(a, idx, 1 if weights is None else weights)
    c = np.cumsum(a); j = at(ts - w)
    return c - c[j]
F = {}
big = 300
for w in (100_000, 300_000, 1_000_000):
    W = f"{w//1000}"
    for side, sg in (("B", 1), ("A", -1)):
        m = (I.side == side) & (I.quantity_lots >= big)
        F[f"bigins_{side}_{W}"] = count_series(I.event_index.values[m], w)
        m = (C.side_ins == side) & (C.quantity_lots >= big)
        F[f"bigcxl_{side}_{W}"] = count_series(C.event_index.values[m], w)
        m = (C.side_ins == side) & (C.quantity_lots >= big) & (C.life < 300_000)
        F[f"flicker_{side}_{W}"] = count_series(C.event_index.values[m], w)
        m = (C.side_ins == side)
        F[f"cxlvol_{side}_{W}"] = count_series(C.event_index.values[m], w, C.quantity_lots.values[m])
        m = (I.side == side)
        F[f"insvol_{side}_{W}"] = count_series(I.event_index.values[m], w, I.quantity_lots.values[m])
    F[f"unseen_{W}"] = count_series(unseen.event_index.values, w)
X = pd.DataFrame(F)
for W in ("100", "300", "1000"):
    X[f"d_bigins_{W}"] = X[f"bigins_B_{W}"] - X[f"bigins_A_{W}"]
    X[f"d_bigcxl_{W}"] = X[f"bigcxl_A_{W}"] - X[f"bigcxl_B_{W}"]     # ask cancels -> up
    X[f"d_flicker_{W}"] = X[f"flicker_A_{W}"] - X[f"flicker_B_{W}"]
    X[f"d_netliq_{W}"] = (X[f"insvol_B_{W}"] - X[f"cxlvol_B_{W}"]) - (X[f"insvol_A_{W}"] - X[f"cxlvol_A_{W}"])
X["vis_imb"] = ((f.bid_visible - f.ask_visible) / (f.bid_visible + f.ask_visible)).fillna(0).values
X["qimb"] = ((f.bid_q - f.ask_q) / (f.bid_q + f.ask_q)).fillna(0).values
X["sv100"] = f.signed_volume_100ms.fillna(0).values
X["spread"] = f.spread.fillna(0).values
X["thin_bid"] = -np.log1p(f.bid_visible.fillna(0).values); X["thin_ask"] = -np.log1p(f.ask_visible.fillna(0).values)
X["d_thin"] = X.thin_bid - X.thin_ask   # thin bid -> down
X.to_pickle("logs/oracle_patterns/precursor_X.pkl")
# ---- labels ----
i5 = at(ts + 5_000)
pre = mid[i5] - mid
fut = mid[at(ts + 5_000 + 1_000_000)] - mid[i5]
valid = (f.valid_book.values == 1) & (np.abs(pre) < 1)
per = np.where(ts < 1_350_000_000, "A", "B")
np.savez("logs/oracle_patterns/precursor_y.npz", fut=fut, valid=valid, per=per)
J = 6
up = fut >= J; dn = fut <= -J
for p in "AB":
    m = valid & (per == p)
    print(f"{p}: base P(up>={J}) {up[m].mean():.4%}  P(dn) {dn[m].mean():.4%}  n={m.sum()}")
rows = []
for c in X.columns:
    x = X[c].values
    for p in "AB":
        m = valid & (per == p)
        for q in (0.99, 0.999):
            hi = np.quantile(x[m], q); lo = np.quantile(x[m], 1 - q)
            mh = m & (x >= hi) & (x > 0 if hi > 0 else True); ml = m & (x <= lo) & (x < 0 if lo < 0 else True)
            rows.append(dict(feat=c, per=p, q=q, n_hi=mh.sum(), up_lift_hi=up[mh].mean() / up[m].mean() if mh.any() else np.nan,
                             dn_lift_hi=dn[mh].mean() / dn[m].mean() if mh.any() else np.nan,
                             n_lo=ml.sum(), up_lift_lo=up[ml].mean() / up[m].mean() if ml.any() else np.nan,
                             dn_lift_lo=dn[ml].mean() / dn[m].mean() if ml.any() else np.nan))
r = pd.DataFrame(rows)
w = r.pivot_table(index=["feat", "q"], columns="per", values=["up_lift_hi", "dn_lift_hi", "up_lift_lo", "dn_lift_lo"])
w["score"] = w.min(axis=1, level=None) if False else 0
# rank by min over A/B of the best directional lift
best = []
for (feat, q), row in w.iterrows():
    cand = {k: min(row[(k, "A")], row[(k, "B")]) for k in ("up_lift_hi", "dn_lift_hi", "up_lift_lo", "dn_lift_lo")}
    k = max(cand, key=lambda z: cand[z] if np.isfinite(cand[z]) else -1)
    best.append((feat, q, k, cand[k], row[(k, "A")], row[(k, "B")]))
b = pd.DataFrame(best, columns=["feat", "q", "which", "min_lift", "lift_A", "lift_B"]).sort_values("min_lift", ascending=False)
pd.set_option("display.width", 250)
print(b.head(30).round(2).to_string(index=False))
