"""Quantile-matched thresholds for the residual-corrected forecast (fit on A=[0,1349 s) only).
Regular take: |pred| >= 0.85 (spread 1, regime 0) -> |pred+d| >= TAKE_TH'.
Gated take:   |pred+fv| >= 0.5 (regime 1)         -> |pred+fv+d| >= VT_TH'.
Pull:         |pred+fv| > 0.6 (all)               -> |pred+fv+d| > PULL_TH'.
d uses RC_COEF on pack-feature equivalents (research/oracle_patterns_20261108/residual_fit_final.py)."""
import numpy as np, pandas as pd, sys
sys.path.insert(0, "research/oracle_patterns_20261108")
from load import features
f = features(["timestamp_us", "bid", "ask"])
ts = f.timestamp_us.values.astype(np.int64); sp = (f.ask - f.bid).values
st = np.load("logs/oracle_patterns/c003_state.npz")
F = pd.read_pickle("logs/oracle_patterns/resid_F.pkl").drop(columns=["ofi_1s"])
C = np.array([-0.383093, 0.190264, -0.008742, -0.009958, -0.001257, -0.317101, 0.481625])
d = np.nan_to_num(F.values) @ C
pred, fv, reg = st["pred"], st["fv"], st["regime"]
A = ts < 1_349_000_000
def match(old, new, th, mask):
    frac = np.mean(np.abs(old[mask]) >= th)
    return frac, np.quantile(np.abs(new[mask]), 1 - frac)
m = A & (reg == 0) & (sp == 1); fr, t1 = match(pred, pred + d, 0.85, m)
print(f"TAKE_TH 0.85 -> {t1:.3f}  (firing share {fr:.4f})")
m = A & (reg == 1); fr, t2 = match(pred + fv, pred + fv + d, 0.5, m)
print(f"VT_TH 0.5 -> {t2:.3f}  (firing share {fr:.4f})")
m = A; fr, t3 = match(pred + fv, pred + fv + d, 0.6, m)
print(f"PULL_TH 0.6 -> {t3:.3f}  (firing share {fr:.4f})")
