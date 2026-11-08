"""Turning-point trigger screen suggested by the oracle's +-100 flips: trailing 1 s move against,
fresh 100 ms aggressive flow in the trade direction. Same edge accounting as jump_triggers.py."""
import sys
import numpy as np, pandas as pd
sys.path.insert(0, "research/oracle_patterns_20261108")
from load import features
f = features(["timestamp_us","bid","ask","mid","signed_volume_100ms","imbalance"])
ts = f.timestamp_us.values.astype(np.int64)
bid = f.bid.ffill().values; ask = f.ask.ffill().values; mid = f.mid.ffill().values
def at(t): return np.minimum(np.searchsorted(ts, t, side="right") - 1, len(ts) - 1)
LAT = 5_000
i5 = at(ts + LAT)
dm1 = mid - mid[at(ts - 1_000_000)]
sv = f.signed_volume_100ms.fillna(0).values
sp = ask - bid
rows = []
for m_th in (3, 5, 8):
    for v_th in (50, 150, 300):
        for s1 in (False, True):
            for d in (1, -1):
                fire = (d * dm1 <= -m_th) & (d * sv >= v_th) & ((sp == 1) if s1 else True)
                idx = np.where(fire)[0]
                keep = []; last = -10**12
                for i in idx:
                    if ts[i] - last >= 500_000: keep.append(i); last = ts[i]
                k = np.array(keep, dtype=int)
                if len(k) < 10: continue
                e = i5[k]; entry = ask[e] if d > 0 else bid[e]
                r = dict(m_th=m_th, v_th=v_th, s1=s1, d=d, n=len(k))
                for H in (300_000, 1_000_000, 3_000_000):
                    x = at(ts[k] + LAT + H); ex = bid[x] if d > 0 else ask[x]
                    r[f"rt{H//1000}"] = np.mean(d * (ex - entry))
                    r[f"mid{H//1000}"] = np.mean(d * (mid[x] - entry))
                rows.append(r)
pd.set_option("display.width", 250)
print(pd.DataFrame(rows).round(2).to_string(index=False))
