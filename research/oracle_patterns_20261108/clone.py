"""Behavior cloning of the hindsight oracle's position sign (train only).

Fit on [0, 1350 s) (prefix of the first walk-forward validation fold), evaluate on the five
walk-forward validation windows [1350,1800) ... [3150,3600). 50 ms grid; decision at t, label returns
measured from t+5 ms. Compares: oracle-sign logistic model vs OLS on the raw 3 s return vs C003 pred."""
import sys
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.preprocessing import StandardScaler
sys.path.insert(0, "research/oracle_patterns_20261108")
from load import features
f = features()
ts = f.timestamp_us.values.astype(np.int64); mid = f.mid.ffill().values
inv = np.load("logs/oracle_patterns/inv.npy")
cp = np.load("logs/oracle_patterns/c003_pred.npz")
assert len(cp["ts"]) == len(ts) and (cp["ts"] == ts).all()
def at(t): return np.minimum(np.searchsorted(ts, t, side="right") - 1, len(ts) - 1)
X = pd.DataFrame({c: f[c].values for c in ["imbalance","microprice_offset_ticks","ofi_100ms","ofi_1s","signed_volume_100ms",
                  "signed_volume_1s","flow_ratio_1s","spread"]})
X["vis_imb"] = ((f.bid_visible - f.ask_visible)/(f.bid_visible + f.ask_visible)).values
for w in (100_000, 1_000_000, 5_000_000, 30_000_000):
    X[f"dmid_{w//1000}"] = mid - mid[at(ts - w)]
X["age_diff"] = np.tanh((f.ask_age_us - f.bid_age_us).values / 1e6)
X["lq"] = np.log1p(f.bid_q.values) - np.log1p(f.ask_q.values)
X["c003_pred"] = cp["pred"]; X["c003_fv"] = cp["fv"]
X = X.fillna(0).clip(-1e4, 1e4)
grid = at(np.arange(1_000_000, 3_595_000_000, 50_000))
g_t = ts[grid]
L = 5_000
r = {h: mid[at(g_t + L + h)] - mid[at(g_t + L)] for h in (1_000_000, 3_000_000, 10_000_000)}
y = np.sign(inv[grid])
tr = (g_t < 1_350_000_000 - 10_000_000)  # purge 10 s before the first validation start
te = g_t >= 1_350_000_000
fold = np.clip((g_t - 1_350_000_000) // 450_000_000, 0, 4)
Xg = X.values[grid]
sc = StandardScaler().fit(Xg[tr])
Z = sc.transform(Xg)
cols = list(X.columns)
base = [cols.index("c003_pred"), cols.index("c003_fv")]
nob = [i for i in range(len(cols)) if i not in base]
models = {}
m = tr & (y != 0)
models["clone_all"] = LogisticRegression(C=0.1, max_iter=500).fit(Z[m], y[m] > 0)
models["clone_nob"] = LogisticRegression(C=0.1, max_iter=500).fit(Z[m][:, nob], y[m] > 0)
models["ols3s_all"] = LinearRegression().fit(Z[tr], r[3_000_000][tr])
def score(name):
    mdl = models[name]
    Zs = Z[:, nob] if name.endswith("nob") else Z
    return mdl.decision_function(Zs) if hasattr(mdl, "decision_function") and name.startswith("clone") else mdl.predict(Zs)
S = {k: score(k) for k in models}
S["c003_pred"] = Xg[:, base[0]]; S["c003_pred+fv"] = Xg[:, base[0]] + Xg[:, base[1]]
from scipy.stats import spearmanr
rows = []
for k, s in S.items():
    row = {"score": k}
    for h, rv in r.items():
        ics = [spearmanr(s[te & (fold == i)], rv[te & (fold == i)]).statistic for i in range(5)]
        row[f"IC{h//1000}ms"] = np.mean(ics); row[f"IC{h//1000}ms_min"] = np.min(ics)
    row["acc_oracle"] = np.mean((s[te & (y != 0)] > (0 if k.startswith("clone") else 0)) == (y[te & (y != 0)] > 0))
    rows.append(row)
pd.set_option("display.width", 250)
print(pd.DataFrame(rows).round(4).to_string(index=False))
# incremental: residualize clone score on c003 pred+fv over test, IC with returns
b = S["c003_pred+fv"]
for k in ("clone_all", "clone_nob", "ols3s_all"):
    for h, rv in r.items():
        ics = []
        for i in range(5):
            mm = te & (fold == i)
            A = np.c_[np.ones(mm.sum()), b[mm]]
            res_r = rv[mm] - A @ np.linalg.lstsq(A, rv[mm], rcond=None)[0]
            ics.append(spearmanr(S[k][mm], res_r).statistic)
        print(f"incremental IC of {k} over C003 pred+fv, h={h//1000}ms: per fold {np.round(ics,4).tolist()} mean {np.mean(ics):.4f}")
coef = pd.Series(models["clone_all"].coef_[0], index=cols).sort_values(key=abs, ascending=False)
print("clone_all standardized coefficients:\n", coef.round(3).to_string())
