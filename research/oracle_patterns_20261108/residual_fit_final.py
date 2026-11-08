"""Final residual-correction coefficients for the strategy (fit on A=[0,1350 s) minus 1 s purge; ridge alpha 1000).
Features match what C003 can compute internally: f1s=tanh(F1s/1000), fr1s=F1s/V1s, dm1s, dm10s, dm60s (mid lags),
vis_imb (market-only visible depth within the 20-tick public window), f100=tanh(F100ms/300). No intercept used live."""
import numpy as np, pandas as pd, sys
from scipy.stats import spearmanr
from sklearn.linear_model import Ridge
sys.path.insert(0, "research/oracle_patterns_20261108")
from load import features
f = features(["timestamp_us", "mid", "volume_1s"])
ts = f.timestamp_us.values.astype(np.int64); mid = f.mid.ffill().values
st = np.load("logs/oracle_patterns/c003_state.npz")
F = pd.read_pickle("logs/oracle_patterns/resid_F.pkl").drop(columns=["ofi_1s"]).rename(columns={"flow_ratio_1s": "fr1s"})
def at(t): return np.minimum(np.searchsorted(ts, t, side="right") - 1, len(ts) - 1)
g = at(np.arange(5_000_000, 3_595_000_000, 100_000)); gt = ts[g]; e5 = at(gt + 5_000)
pred = st["pred"][g]; fv = st["fv"][g]
lab = mid[at(gt + 5_000 + 1_000_000)] - mid[e5]
A = gt < 1_349_000_000
B0 = np.c_[np.ones(len(g)), pred, fv]
res = lab - B0 @ np.linalg.lstsq(B0[A], lab[A], rcond=None)[0]
Z = F.values[g]; sd = Z[A].std(0)
rd = Ridge(alpha=1000.0, fit_intercept=True).fit(Z[A] / sd, res[A])
coef = rd.coef_ / sd
print("RC_COEF =", tuple(float(round(c, 6)) for c in coef), " # order", tuple(F.columns))
delta = Z @ coef
for wn, lo, hi in (("A", 0, 1350), ("F1", 1350, 1800), ("F2", 1800, 2250), ("F3", 2250, 2700), ("F4", 2700, 3150), ("F5", 3150, 3600)):
    m = (gt >= lo * 1e6) & (gt < hi * 1e6)
    print(wn, f"{spearmanr(pred[m] + fv[m], lab[m]).statistic:.3f} -> {spearmanr(pred[m] + fv[m] + delta[m], lab[m]).statistic:.3f}"
          f"  (x2.7: {spearmanr(pred[m] + fv[m] + 2.7 * delta[m], lab[m]).statistic:.3f})")
print("std delta on A", delta[A].std().round(3), " mean", delta[A].mean().round(4))
