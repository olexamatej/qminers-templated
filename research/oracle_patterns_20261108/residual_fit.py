"""Residual correction of C003's forecast, fit on A=[0,1350 s) only, evaluated on F1..F5 (train only).
pred' = pred + fv + delta, delta = ridge(features) fit to the residual of the 1 s label after OLS on pred, fv.
IC of (pred+fv) vs (pred+fv+delta) per window and per C003 regime."""
import sys
import numpy as np, pandas as pd
from scipy.stats import spearmanr
from sklearn.linear_model import Ridge
sys.path.insert(0, "research/oracle_patterns_20261108")
from load import features
f = features()
ts = f.timestamp_us.values.astype(np.int64); mid = f.mid.ffill().values
st = np.load("logs/oracle_patterns/c003_state.npz")
def at(t): return np.minimum(np.searchsorted(ts, t, side="right") - 1, len(ts) - 1)
bv = f.bid_visible.fillna(0).values; av = f.ask_visible.fillna(0).values
F = pd.DataFrame({
    "f1s": np.tanh(f.signed_volume_1s.fillna(0).values / 1000.0),     # same transform as C003's f1s
    "flow_ratio_1s": f.flow_ratio_1s.fillna(0).values,
    "ofi_1s": np.tanh(f.ofi_1s.fillna(0).values / 2000.0),
    "dm1s": mid - mid[at(ts - 1_000_000)],
    "dm10s": mid - mid[at(ts - 10_000_000)],
    "dm60s": mid - mid[at(ts - 60_000_000)],
    "vis_imb": (bv - av) / np.maximum(bv + av, 1),
    "f100": np.tanh(f.signed_volume_100ms.fillna(0).values / 300.0),
})
F.to_pickle("logs/oracle_patterns/resid_F.pkl")
g = at(np.arange(5_000_000, 3_595_000_000, 100_000)); gt = ts[g]
e5 = at(gt + 5_000)
reg = st["regime"][g]; pred = st["pred"][g]; fv = st["fv"][g]
lab = mid[at(gt + 5_000 + 1_000_000)] - mid[e5]
A = gt < 1_350_000_000 - 1_000_000
B0 = np.c_[np.ones(len(g)), pred, fv]
beta = np.linalg.lstsq(B0[A], lab[A], rcond=None)[0]
print("OLS on A: intercept, pred, fv =", beta.round(3))
res = lab - B0 @ beta
Z = F.values[g]
mu, sd = Z[A].mean(0), Z[A].std(0)
Zs = (Z - mu) / sd
for alpha in (10.0, 1000.0):
    rd = Ridge(alpha=alpha).fit(Zs[A], res[A])
    delta = rd.predict(Zs)
    print(f"\nridge alpha={alpha}; coef (per std):", dict(zip(F.columns, rd.coef_.round(3))), "intercept", round(rd.intercept_, 3))
    print("raw-unit coef:", dict(zip(F.columns, (rd.coef_ / sd).round(4))), " offset", round(rd.intercept_ - (rd.coef_ * mu / sd).sum(), 4))
    for rg in (None, 0, 1):
        out = []
        for wn, lo, hi in (("A", 0, 1350), ("F1", 1350, 1800), ("F2", 1800, 2250), ("F3", 2250, 2700), ("F4", 2700, 3150), ("F5", 3150, 3600)):
            m = (gt >= lo * 1e6) & (gt < hi * 1e6) & (True if rg is None else reg == rg)
            ic0 = spearmanr(pred[m] + fv[m], lab[m]).statistic
            ic1 = spearmanr(pred[m] + fv[m] + delta[m], lab[m]).statistic
            out.append(f"{wn} {ic0:.3f}->{ic1:.3f}")
        print(f"regime={rg}: " + " | ".join(out))
print("\nstd of pred+fv on A:", np.std((pred + fv)[A]).round(3), " std of delta(alpha=10):", np.std(Ridge(alpha=10.0).fit(Zs[A], res[A]).predict(Zs[A])).round(3))
