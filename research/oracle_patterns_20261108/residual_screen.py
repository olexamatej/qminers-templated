"""Screen for information C003's forecast lacks (train only, diagnostic).
100 ms grid. Residual = label - OLS(label ~ pred + fv) fit on A=[0,1350 s) only, applied to all windows.
Report partial Spearman IC per window (A, F1..F5) and sign consistency."""
import sys
import numpy as np, pandas as pd
from scipy.stats import spearmanr
sys.path.insert(0, "research/oracle_patterns_20261108")
from load import features
f = features()
ts = f.timestamp_us.values.astype(np.int64); mid = f.mid.ffill().values
st = np.load("logs/oracle_patterns/c003_state.npz")
X = pd.read_pickle("logs/oracle_patterns/precursor_X.pkl")
def at(t): return np.minimum(np.searchsorted(ts, t, side="right") - 1, len(ts) - 1)
for c in ["imbalance", "microprice_offset_ticks", "ofi_lots", "signed_trade_lots", "touch_changes_20ms", "events_100ms",
          "volume_100ms", "signed_volume_100ms", "flow_ratio_100ms", "ofi_100ms", "events_1s", "volume_1s",
          "signed_volume_1s", "flow_ratio_1s", "ofi_1s", "spread"]:
    X["pk_" + c] = f[c].fillna(0).values
X["age_diff"] = np.tanh((f.ask_age_us - f.bid_age_us).fillna(0).values / 1e6)
for w in (1, 5, 30, 120):
    X[f"dmid_{w}s"] = mid - mid[at(ts - w * 1_000_000)]
X["dist_hi_30s"] = 0.0
g = at(np.arange(5_000_000, 3_595_000_000, 100_000)); gt = ts[g]
e5 = at(gt + 5_000)
B = np.c_[np.ones(len(g)), st["pred"][g], st["fv"][g]]
A = gt < 1_350_000_000
wins = [("A", 0, 1350), ("F1", 1350, 1800), ("F2", 1800, 2250), ("F3", 2250, 2700), ("F4", 2700, 3150), ("F5", 3150, 3600)]
rows = []
for h in (1_000_000, 5_000_000):
    lab = mid[at(gt + 5_000 + h)] - mid[e5]
    beta = np.linalg.lstsq(B[A], lab[A], rcond=None)[0]
    res = lab - B @ beta
    for c in X.columns:
        x = X[c].values[g]
        if np.nanstd(x) == 0: continue
        ics = []
        for wn, lo, hi in wins:
            m = (gt >= lo * 1e6) & (gt < hi * 1e6)
            ics.append(spearmanr(x[m], res[m]).statistic)
        ics = np.array(ics)
        rows.append(dict(h=h // 1000, feat=c, mean=ics.mean(), minabs_same_sign=np.min(np.abs(ics)) * (np.all(np.sign(ics) == np.sign(ics.mean()))),
                         **{w[0]: v for w, v in zip(wins, ics)}))
r = pd.DataFrame(rows)
r = r[r.minabs_same_sign > 0].sort_values(["h", "minabs_same_sign"], ascending=[True, False])
pd.set_option("display.width", 250)
for h, grp in r.groupby("h"):
    print(f"--- h={h} ms: features with the same partial-IC sign in all 6 windows")
    print(grp.head(15).round(3).to_string(index=False))
