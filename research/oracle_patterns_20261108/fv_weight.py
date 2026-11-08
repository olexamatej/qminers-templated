"""Out-of-sample IC of pred vs pred+fv vs pred + w*fv per regime (weights chosen on A only)."""
import numpy as np, pandas as pd
from scipy.stats import spearmanr
import sys; sys.path.insert(0, "research/oracle_patterns_20261108")
from load import features
f = features(["timestamp_us", "mid"])
ts = f.timestamp_us.values.astype(np.int64); mid = f.mid.ffill().values
st = np.load("logs/oracle_patterns/c003_state.npz")
def at(t): return np.minimum(np.searchsorted(ts, t, side="right") - 1, len(ts) - 1)
g = at(np.arange(5_000_000, 3_595_000_000, 100_000)); gt = ts[g]; e5 = at(gt + 5_000)
reg = st["regime"][g]; pred = st["pred"][g]; fv = st["fv"][g]
print("fv nonzero share", np.mean(fv != 0).round(3), " std pred", pred.std().round(3), " std fv", fv.std().round(3))
wins = (("A", 0, 1350), ("F1", 1350, 1800), ("F2", 1800, 2250), ("F3", 2250, 2700), ("F4", 2700, 3150), ("F5", 3150, 3600))
for h in (1_000_000, 3_000_000):
    lab = mid[at(gt + 5_000 + h)] - mid[e5]
    print(f"--- h={h//1000}ms")
    for rg in (0, 1):
        for name, s in (("pred", pred), ("pred+fv", pred + fv), ("pred+3fv", pred + 3 * fv), ("pred+6fv", pred + 6 * fv), ("fv", fv)):
            out = []
            for wn, lo, hi in wins:
                m = (gt >= lo * 1e6) & (gt < hi * 1e6) & (reg == rg)
                out.append(spearmanr(s[m], lab[m]).statistic)
            print(f"regime {rg} {name:9s} " + " ".join(f"{x:.3f}" for x in out) + f"  mean F1-F5 {np.mean(out[1:]):.3f}")
