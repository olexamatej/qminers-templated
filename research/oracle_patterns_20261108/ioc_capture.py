"""Capturable IOC flow (train only). For every market IOC insert, use the market-only book just before it
(features at event_index-1) and classify by its limit vs the touch. For a hypothetical improving quote at
q = b1+k (buy, captures sell IOCs with limit <= q) or a1-k (sell), record capture at q and the markout
mid(t+h) - q (buy side, aligned). k=1..3, only when q stays strictly inside the spread.
Also: aggressive IOC that crossed -> we would also be hit first (at q) since we improve the touch."""
import sys
import numpy as np, pandas as pd
sys.path.insert(0, "research/oracle_patterns_20261108")
from load import features
ev = pd.read_pickle("logs/oracle_patterns/events.pkl")
f = features(["event_index", "timestamp_us", "bid", "ask", "mid"])
ts = f.timestamp_us.values.astype(np.int64); bid = f.bid.values; ask = f.ask.values; mid = f.mid.ffill().values
def at(t): return np.minimum(np.searchsorted(ts, t, side="right") - 1, len(ts) - 1)
ioc = ev[(ev.operation == "Insert") & (ev.time_in_force == "F")].copy()
i = ioc.event_index.values
pb = bid[i - 1]; pa = ask[i - 1]
ok = ~np.isnan(pb) & ~np.isnan(pa)
ioc = ioc[ok]; i = i[ok]; pb = pb[ok]; pa = pa[ok]
s = np.where(ioc.side.values == "B", 1, -1)  # IOC side; we are the counterparty (-s)
p = ioc.price_ticks.values; q = ioc.quantity_lots.values; t = ioc.timestamp_us.values
spread = pa - pb
crossing = np.where(s > 0, p >= pa, p <= pb)
print(f"IOC inserts {len(ioc)}, crossing {crossing.mean():.2%}; per minute {len(ioc)/60:.1f}")
# non-crossing IOC limit distance into the spread from their own side's touch
inside = ~crossing & np.where(s > 0, p > pb, p < pa)
print(f"non-crossing priced strictly inside the spread: {inside.sum()} ({inside.mean():.1%}), lots {q[inside].sum()}")
H = [100_000, 1_000_000, 5_000_000]
mids = {h: mid[at(t + h)] for h in H}
rows = []
for k in (1, 2, 3):
    # our quote: counterparty side -s at price q_k = (touch of our side) + k toward the IOC
    our_px = np.where(s > 0, pa - k, pb + k)          # we sell to buy IOCs at a1-k; buy from sell IOCs at b1+k
    valid = np.where(s > 0, our_px > pb, our_px < pa)  # stays inside the spread
    hit = valid & np.where(s > 0, p >= our_px, p <= our_px)
    for name, m in (("noncross", hit & ~crossing), ("cross", hit & crossing)):
        for per, pm in (("A", t < 1_350_000_000), ("B", t >= 1_350_000_000)):
            mm = m & pm
            r = dict(k=k, kind=name, per=per, n=mm.sum(), lots=q[mm].sum())
            for h in H:
                # our side is -s; markout per lot for us = -s*(mid(t+h) - our_px)
                r[f"edge{h//1000}"] = np.average(-s[mm] * (mids[h][mm] - our_px[mm]), weights=q[mm]) if mm.any() else np.nan
            r["spread_med"] = np.median(spread[mm]) if mm.any() else np.nan
            rows.append(r)
pd.set_option("display.width", 250)
print(pd.DataFrame(rows).round(2).to_string(index=False))
