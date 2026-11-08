"""Jump-onset trigger screen (train only).

For each candidate causal trigger at callback t, the order lands at t+5 ms:
  entry = ask(t+5ms) for buys / bid(t+5ms) for sells,
  fwd_H = signed mid(t+5ms+H) - entry   (ticks/lot after crossing).
Triggers are de-clustered (one fire per 500 ms per direction).
Also reports recall of oracle >=500-lot episodes (fire within [-50, +300] ms of entry).
"""
import sys
import numpy as np, pandas as pd
sys.path.insert(0, "research/oracle_patterns_20261108")
from load import features

f = features()
ts = f.timestamp_us.values.astype(np.int64)
bid = f.bid.ffill().values; ask = f.ask.ffill().values
mid = f.mid.ffill().values
inv = np.load("logs/oracle_patterns/inv.npy")

def at(t):
    return np.minimum(np.searchsorted(ts, t, side="right") - 1, len(ts) - 1)

LAT = 5_000
i5 = at(ts + LAT)
ent_buy = ask[i5]; ent_sell = bid[i5]
fwd = {}
for H in (100_000, 300_000, 1_000_000, 3_000_000):
    m = mid[at(ts + LAT + H)]
    fwd[H] = (m - ent_buy, ent_sell - m)  # buy edge, sell edge

# oracle big-episode starts
big = np.abs(inv) > 300
d = np.diff(big.astype(int), prepend=0)
ep_idx = np.where(d == 1)[0]; ep_sign = np.sign(inv[ep_idx]); ep_t = ts[ep_idx]

# --- candidate features (all from public snapshot / trades) ---
def roll_change(x, w):  # x(t) - x(t-w)
    j = at(ts - w)
    return x - x[j]

F = {}
F["dmid_20ms"] = roll_change(mid, 20_000)
F["dmid_50ms"] = roll_change(mid, 50_000)
F["dmid_100ms"] = roll_change(mid, 100_000)
F["dmid_300ms"] = roll_change(mid, 300_000)
F["sv_100ms"] = f.signed_volume_100ms.fillna(0).values
F["sv_1s"] = f.signed_volume_1s.fillna(0).values
F["ofi_100ms"] = f.ofi_100ms.fillna(0).values
bv = f.bid_visible.fillna(0).values; av = f.ask_visible.fillna(0).values
F["vis_imb"] = (bv - av) / np.maximum(bv + av, 1)
F["dvis_100ms"] = roll_change(bv - av, 100_000)
F["imbalance"] = f.imbalance.fillna(0).values
F["spread"] = f.spread.fillna(0).values

def screen(name, sig, thr_list):
    out = []
    for thr in thr_list:
        for direction in (1, -1):
            fire = (direction * sig) >= thr
            idx = np.where(fire)[0]
            # declutter 500ms
            keep = []; last = -10**12
            for i in idx:
                if ts[i] - last >= 500_000:
                    keep.append(i); last = ts[i]
            keep = np.array(keep, dtype=int)
            if len(keep) == 0:
                continue
            row = dict(feat=name, thr=thr, dir=direction, n=len(keep))
            for H, (b, s) in fwd.items():
                e = b[keep] if direction > 0 else s[keep]
                row[f"edge{H//1000}ms"] = np.nanmean(e)
            # big move hit rate: mid moves >=8 ticks in direction within 1s
            m1 = mid[at(ts[keep] + LAT + 1_000_000)] - mid[i5[keep]]
            row["p_move8"] = np.mean(direction * m1 >= 8)
            # recall of oracle episodes in same direction
            same = ep_sign == direction
            hits = 0
            for t0 in ep_t[same]:
                lo, hi = np.searchsorted(ts[keep], [t0 - 50_000, t0 + 300_000])
                hits += hi > lo
            row["recall"] = f"{hits}/{same.sum()}"
            out.append(row)
    return out

rows = []
rows += screen("dmid_20ms", F["dmid_20ms"], [2, 3, 4, 6])
rows += screen("dmid_50ms", F["dmid_50ms"], [3, 4, 6])
rows += screen("dmid_100ms", F["dmid_100ms"], [3, 4, 6, 8])
rows += screen("dmid_300ms", F["dmid_300ms"], [4, 6, 8, 10])
rows += screen("sv_100ms", F["sv_100ms"], [300, 600, 1000, 2000])
rows += screen("ofi_100ms", F["ofi_100ms"], [500, 1000, 2000])
rows += screen("vis_imb", F["vis_imb"], [0.5, 0.7, 0.85])
rows += screen("dvis_100ms", F["dvis_100ms"], [500, 1000, 2000])
r = pd.DataFrame(rows)
pd.set_option("display.width", 250)
print(r.round(2).to_string(index=False))
