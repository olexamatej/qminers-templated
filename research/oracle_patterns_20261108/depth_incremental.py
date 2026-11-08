"""Is 20-tick visible depth information incremental to C003's forecast? (train only)
100 ms grid; label = mid(t+5ms+h) - mid(t+5ms). Partial Spearman IC of each depth feature against the residual
of the label after OLS on C003 pred and fv_signal (fit within each period/fold window - diagnostic only),
and the raw take edge when the feature is in its extreme tail (buy at ask(t+5ms), value mid(t+5ms+h))."""
import sys
import numpy as np, pandas as pd
from scipy.stats import spearmanr
sys.path.insert(0, "research/oracle_patterns_20261108")
from load import features
f = features(["timestamp_us", "bid", "ask", "mid", "bid_visible", "ask_visible", "bid_q", "ask_q"])
ts = f.timestamp_us.values.astype(np.int64); mid = f.mid.ffill().values; bid = f.bid.ffill().values; ask = f.ask.ffill().values
st = np.load("logs/oracle_patterns/c003_state.npz")
def at(t): return np.minimum(np.searchsorted(ts, t, side="right") - 1, len(ts) - 1)
bv = f.bid_visible.fillna(0).values; av = f.ask_visible.fillna(0).values
D = {
    "vis_imb": (bv - av) / np.maximum(bv + av, 1),
    "log_depth_ratio": np.log1p(bv) - np.log1p(av),
    "thin_signed": np.log1p(np.minimum(bv, 2000)) * 0 + (-(np.log1p(av) < np.log(150)).astype(float) + (np.log1p(bv) < np.log(150)).astype(float)) * -1,
}
g = at(np.arange(5_000_000, 3_595_000_000, 100_000)); gt = ts[g]
e5 = at(gt + 5_000)
base = np.c_[st["pred"][g], st["fv"][g]]
windows = [("A", 0, 1350), ("F1", 1350, 1800), ("F2", 1800, 2250), ("F3", 2250, 2700), ("F4", 2700, 3150), ("F5", 3150, 3600)]
for h in (1_000_000, 5_000_000):
    lab = mid[at(gt + 5_000 + h)] - mid[e5]
    print(f"--- h={h//1000} ms")
    for name, x in D.items():
        xs = x[g]; out = []
        for wn, lo, hi in windows:
            m = (gt >= lo * 1e6) & (gt < hi * 1e6)
            A = np.c_[np.ones(m.sum()), base[m]]
            res = lab[m] - A @ np.linalg.lstsq(A, lab[m], rcond=None)[0]
            out.append(f"{wn}: IC {spearmanr(xs[m], lab[m]).statistic:+.3f} pIC {spearmanr(xs[m], res).statistic:+.3f}")
        print(f"{name:16s} " + " | ".join(out))
print("\n--- take edge in tails of vis_imb (decluster 500 ms), buy when >= q, sell when <= 1-q")
x = D["vis_imb"]
for q in (0.95, 0.99, 0.998):
    for wn, lo, hi in (("A", 0, 1350), ("B", 1350, 3600)):
        m = (ts >= lo * 1e6) & (ts < hi * 1e6)
        thr_hi, thr_lo = np.quantile(x[m], q), np.quantile(x[m], 1 - q)
        res = []
        for d, cond in ((1, x >= thr_hi), (-1, x <= thr_lo)):
            idx = np.where(m & cond)[0]; keep = []; last = -10**12
            for i in idx:
                if ts[i] - last >= 500_000: keep.append(i); last = ts[i]
            k = np.array(keep, dtype=int); e = at(ts[k] + 5_000)
            ent = ask[e] if d > 0 else bid[e]
            for H in (300_000, 1_000_000, 5_000_000):
                res.append(f"d{d:+d} n={len(k)} H{H//1000}={np.mean(d * (mid[at(ts[k] + 5_000 + H)] - ent)):+.2f}")
        print(f"q={q} {wn} thr=({thr_lo:+.2f},{thr_hi:+.2f}) " + " ".join(res))
