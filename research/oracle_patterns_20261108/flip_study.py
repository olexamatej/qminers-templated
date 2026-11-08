"""Oracle +-100 regime: holding lengths, swing sizes, and causal features at flip times vs all times.
Label = sign of the oracle position (|inv| >= 50). Reports the standardized mean difference of each causal
feature in [t-?] at flips into long vs flips into short, and the per-feature IC with the oracle sign."""
import sys
import numpy as np, pandas as pd
sys.path.insert(0, "research/oracle_patterns_20261108")
from load import features
f = features()
ts = f.timestamp_us.values.astype(np.int64); mid = f.mid.ffill().values
inv = np.load("logs/oracle_patterns/inv.npy")
sg = np.where(inv >= 50, 1, np.where(inv <= -50, -1, 0))
# flips between +-: positions where sign changes to a new nonzero sign
nz = np.where(sg != 0)[0]
s_nz = sg[nz]
flip = nz[1:][s_nz[1:] != s_nz[:-1]]
fs = sg[flip]
gaps = np.diff(ts[flip]) / 1e6
print(f"flips={len(flip)}  median hold={np.median(gaps):.2f}s  mean={gaps.mean():.2f}s  q25/q75={np.percentile(gaps,[25,75]).round(2)}")
sw = np.abs(np.diff(mid[flip]))
print(f"swing size between flips: median={np.median(sw)} mean={sw.mean():.2f} q75={np.percentile(sw,75)}")
def at(t): return np.minimum(np.searchsorted(ts, t, side="right") - 1, len(ts) - 1)
# derived causal features
F = pd.DataFrame({c: f[c].values for c in ["imbalance","microprice_offset_ticks","ofi_100ms","ofi_1s","signed_volume_100ms",
                  "signed_volume_1s","flow_ratio_1s","bid_q","ask_q","spread"]})
F["vis_imb"] = ((f.bid_visible - f.ask_visible)/(f.bid_visible + f.ask_visible)).values
for w in (1_000_000, 5_000_000, 30_000_000):
    F[f"dmid_{w//1000}ms"] = mid - mid[at(ts - w)]
F["age_diff"] = (f.ask_age_us - f.bid_age_us).values / 1e6
F = F.fillna(0)
# standardized difference at flips into long vs into short
z = (F - F.mean()) / F.std()
L = z.iloc[flip[fs > 0]].mean(); S = z.iloc[flip[fs < 0]].mean()
# IC with oracle sign over a 100 ms grid
g = at(np.arange(ts[0], ts[-1], 100_000))
ic = {c: np.corrcoef(F[c].values[g], sg[g])[0, 1] for c in F}
out = pd.DataFrame({"z_at_long_flip": L, "z_at_short_flip": S, "diff": L - S, "IC_with_oracle_sign": pd.Series(ic)})
print(out.sort_values("diff", key=abs, ascending=False).round(3).to_string())
