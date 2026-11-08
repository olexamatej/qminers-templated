"""What C003's other R1-era take gates block on R3 train (continuous replay state; regular state, spread 1,
|pred| >= 0.85/cal_r, mid unchanged >= 20 ms). Gates: cooldown (< 200 ms since our last take order),
OPPQ (taken touch < 30 market lots), calibration (cal_r < CAL_RMIN 0.3). Entry at touch t+5 ms, value mid(t+5ms+H).
Declustered 50 ms. A=[0,1350 s), B=[1350,3600)."""
import numpy as np, pandas as pd, sys
sys.path.insert(0, "research/oracle_patterns_20261108")
from load import features
f = features(["timestamp_us", "bid", "ask", "mid", "bid_q", "ask_q"])
ts = f.timestamp_us.values.astype(np.int64); mid = f.mid.ffill().values; bid = f.bid.ffill().values; ask = f.ask.ffill().values
bq = f.bid_q.fillna(0).values; aq = f.ask_q.fillna(0).values
st = np.load("logs/oracle_patterns/c003_state.npz")
def at(t): return np.minimum(np.searchsorted(ts, t, side="right") - 1, len(ts) - 1)
d = pd.read_pickle("logs/oracle_patterns/c003_fills.pkl")
take_t = np.unique(d[d.kind == 8].ts.values - 5_000)            # our take decision times
take_s = d[d.kind == 8].groupby("ts").sign.first().values
chg = np.r_[True, np.diff(mid) != 0]
tsl = ts - np.maximum.accumulate(np.where(chg, ts, 0))
reg = st["regime"]; pred = st["pred"]; cal = st["cal_r"]
th = 0.85 / np.clip(cal, 0.3, 1.0)
e = at(ts + 5_000)
rows = []
for s in (1, -1):
    m = (reg == 0) & (ask - bid == 1) & (s * pred >= th) & (tsl >= 20_000)
    idx = np.where(m)[0]; keep = []; last = -10**12
    for i in idx:
        if ts[i] - last >= 50_000: keep.append(i); last = ts[i]
    k = np.array(keep)
    j = np.searchsorted(take_t, ts[k], side="right") - 1
    since = np.where(j >= 0, ts[k] - take_t[np.maximum(j, 0)], 10**12)
    same = np.where(j >= 0, take_s[np.maximum(j, 0)] == s, False)
    opp = aq[k] if s > 0 else bq[k]
    ent = ask[e[k]] if s > 0 else bid[e[k]]
    for H in (1_000_000, 5_000_000):
        rows.append(pd.DataFrame(dict(H=H // 1000, edge=s * (mid[at(ts[k] + 5_000 + H)] - ent), since=since, same=same,
                                      oppq=opp, cal=cal[k], per=np.where(ts[k] < 1_350_000_000, "A", "B"))))
r = pd.concat(rows)
def show(name, cond_blocked, cond_allowed):
    out = r.assign(g=np.where(cond_blocked, "blocked", np.where(cond_allowed, "allowed", "other")))
    print(f"--- {name}")
    print(out[out.g != "other"].groupby(["H", "g", "per"]).edge.agg(["count", "mean"]).unstack("per").round(2).to_string())
cool = r.since < 200_000
show("cooldown <200 ms, same direction as last take", cool & r.same, (r.since >= 200_000))
show("cooldown <200 ms, opposite direction (flip)", cool & ~r.same, (r.since >= 200_000))
show("OPPQ < 30 lots at the taken touch", (r.oppq < 30) & ~cool, (r.oppq >= 30) & ~cool)
show("calibration cal_r < 0.3", (r.cal < 0.3) & ~cool, (r.cal >= 0.3) & ~cool)
print("cal_r quantiles (regime 0):", np.percentile(cal[reg == 0], [1, 5, 25, 50]).round(3))

print("\n--- cooldown-blocked same-direction signals: room left in that direction (continuous C003 inventory)")
fl = d.sort_values("ts")
inv_t = fl.ts.values; inv_v = (fl.inv_before + fl.sign * fl.qty).values
rows = []
for s in (1, -1):
    m = (reg == 0) & (ask - bid == 1) & (s * pred >= th) & (tsl >= 20_000)
    idx = np.where(m)[0]; keep = []; last = -10**12
    for i in idx:
        if ts[i] - last >= 50_000: keep.append(i); last = ts[i]
    k = np.array(keep)
    j = np.searchsorted(take_t, ts[k], side="right") - 1
    since = np.where(j >= 0, ts[k] - take_t[np.maximum(j, 0)], 10**12)
    same = np.where(j >= 0, take_s[np.maximum(j, 0)] == s, False)
    q = np.searchsorted(inv_t, ts[k], side="right") - 1
    inv = np.where(q >= 0, inv_v[np.maximum(q, 0)], 0)
    room = 100 - s * inv
    sel = (since < 200_000) & same
    ent = ask[e[k]] if s > 0 else bid[e[k]]
    rows.append(pd.DataFrame(dict(room=room[sel], edge=s * (mid[at(ts[k][sel] + 5_000 + 1_000_000)] - ent[sel]),
                                  per=np.where(ts[k][sel] < 1_350_000_000, "A", "B"))))
x = pd.concat(rows)
x["roomb"] = pd.cut(x.room, [-1, 0, 20, 100, 300], labels=["0", "1-20", "21-100", ">100"])
print(x.groupby(["roomb", "per"], observed=True).agg(n=("edge", "size"), edge1s=("edge", "mean"), room=("room", "mean")).round(2).to_string())
