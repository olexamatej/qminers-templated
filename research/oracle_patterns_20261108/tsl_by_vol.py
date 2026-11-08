"""Regular-state takes currently blocked by TSL_MIN_US (mid changed < 100 ms ago): edge by C003's own 5 s
realized vol (self.vol) and by time since the change. Signal |pred| >= TAKE_TH / cal_r, spread 1, regime 0.
Entry at touch at t+5 ms; value mid(t+5ms+H). Declustered 200 ms (= TAKE_COOLDOWN). A/B split."""
import numpy as np, pandas as pd, sys
sys.path.insert(0, "research/oracle_patterns_20261108")
from load import features
f = features(["timestamp_us", "bid", "ask", "mid"])
ts = f.timestamp_us.values.astype(np.int64); mid = f.mid.ffill().values; bid = f.bid.ffill().values; ask = f.ask.ffill().values
st = np.load("logs/oracle_patterns/c003_state.npz")
def at(t): return np.minimum(np.searchsorted(ts, t, side="right") - 1, len(ts) - 1)
chg = np.r_[True, np.diff(mid) != 0]
tsl = ts - np.maximum.accumulate(np.where(chg, ts, 0))
th = 0.85 / np.clip(st["cal_r"], 0.3, 1.0)
reg = st["regime"]; pred = st["pred"]; vol = st["vol"]
e = at(ts + 5_000)
print("regime-0 vol quantiles:", np.percentile(vol[reg == 0], [25, 50, 75, 90]).round(2))
rows = []
for d in (1, -1):
    m = (reg == 0) & (ask - bid == 1) & (d * pred >= th)
    idx = np.where(m)[0]; keep = []; last = -10**12
    for i in idx:
        if ts[i] - last >= 200_000: keep.append(i); last = ts[i]
    k = np.array(keep)
    ent = ask[e[k]] if d > 0 else bid[e[k]]
    for H in (1_000_000, 3_000_000):
        rows.append(pd.DataFrame(dict(H=H // 1000, edge=d * (mid[at(ts[k] + 5_000 + H)] - ent), vol=vol[k], tsl=tsl[k],
                                      per=np.where(ts[k] < 1_350_000_000, "A", "B"))))
r = pd.concat(rows)
r["tslb"] = pd.cut(r.tsl, [-1, 20_000, 100_000, 10**12], labels=["<20ms", "20-100ms", ">=100ms(allowed)"])
r["volb"] = pd.cut(r.vol, [-1, 0.6, 0.9, 1.2, 99], labels=["<0.6", "0.6-0.9", "0.9-1.2", ">=1.2"])
g = r.groupby(["H", "tslb", "volb", "per"], observed=True).edge.agg(["count", "mean"]).unstack("per")
pd.set_option("display.width", 200)
print(g.round(2).to_string())
