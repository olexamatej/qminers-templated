"""C003 inventory and carry around clean-momentum triggers vs the oracle's position."""
import sys
import numpy as np, pandas as pd
sys.path.insert(0, "research/oracle_patterns_20261108")
from load import features
f = features(["timestamp_us","bid","ask","mid","spread"])
ts = f.timestamp_us.values.astype(np.int64)
bid = f.bid.ffill().values; ask = f.ask.ffill().values; mid = f.mid.ffill().values
def at(t): return np.minimum(np.searchsorted(ts, t, side="right") - 1, len(ts) - 1)
tr = pd.read_csv("logs/oracle_patterns/c003_train/trades.csv")
u_t = tr[tr.taker_owner=="user"]; u_m = tr[tr.maker_owner=="user"]
# user signed qty: taker buys when book_side... taker_side 'B' = user bought as taker
s_t = np.where(u_t.taker_side=="B", 1, -1)*u_t.quantity
s_m = np.where(u_m.taker_side=="B", -1, 1)*u_m.quantity  # maker is opposite the taker
fills = pd.concat([pd.DataFrame(dict(t=u_t.timestamp_us, q=s_t, maker=0)), pd.DataFrame(dict(t=u_m.timestamp_us, q=s_m, maker=1))]).sort_values("t", kind="stable")
d = np.zeros(len(ts)); np.add.at(d, np.minimum(np.searchsorted(ts, fills.t.values, side="left"), len(ts)-1), fills.q.values)
inv = np.cumsum(d)
print("C003 final inv", inv[-1], " frac time |inv|=100:", np.mean(np.abs(inv)>=100))
oinv = np.load("logs/oracle_patterns/inv.npy")
print("corr(C003 inv, oracle inv) per event:", np.corrcoef(inv, np.clip(oinv,-100,100))[0,1])
LAT=5_000
dm = mid - mid[at(ts-100_000)]
rows=[]
for dsg in (1,-1):
    idx = np.where((dsg*dm>=3)&(ask-bid==1))[0]
    last=-10**12
    for i in idx:
        if ts[i]-last < 500_000: continue
        last=ts[i]
        j = at(ts[i]+2_000_000)
        seg = slice(i, j)
        carry = float((inv[seg]*np.diff(mid[i:j+1])).sum())
        rows.append(dict(t=ts[i]/1e6, d=dsg, inv=inv[i]*dsg, inv2s=inv[j]*dsg, oracle=np.sign(oinv[i])*dsg, carry2s=carry,
                         move=dsg*(mid[j]-mid[i])))
r = pd.DataFrame(rows)
print("n triggers", len(r))
print("C003 inventory in trigger direction at trigger (aligned=+):", r.inv.describe().round(1).to_dict())
print("bucketed:", pd.cut(r.inv,[-101,-51,-1,0,50,101]).value_counts().sort_index().to_dict())
print("C003 aligned inv 2s later:", r.inv2s.mean().round(1), " C003 carry over next 2s total:", r.carry2s.sum().round(0))
print("ideal +100 aligned carry over next 2s:", (100*r.move).sum().round(0), " oracle aligned frac:", (r.oracle>0).mean().round(2))

print("\n=== aligned C003 inventory path after trigger and reducing-fill opportunity cost ===")
offs = [0, 5_000, 50_000, 100_000, 250_000, 500_000, 1_000_000, 2_000_000, 3_000_000]
trig = [(int(np.searchsorted(ts, int(round(t*1e6)))), dd) for t, dd in zip(r.t, r.d)]
P = np.array([[inv[at(ts[i]+o)]*dd for o in offs] for i, dd in trig])
M = np.array([[(mid[at(ts[i]+o)]-mid[i])*dd for o in offs] for i, dd in trig])
print("offsets ms     ", [o//1000 for o in offs])
print("mean aligned inv", P.mean(0).round(1).tolist())
print("mean aligned mid", M.mean(0).round(2).tolist())
# reducing fills inside [t, t+2s] while aligned: sold (for up trigger) at price p; cost = mid(t+2s) - p per lot (aligned)
fl = fills.copy(); fl["price"] = pd.concat([u_t.price, u_m.price]).loc[fl.index].values if False else np.nan
tr2 = tr.copy(); tr2["uq"] = 0
tr2.loc[u_t.index, "uq"] = s_t; tr2.loc[u_m.index, "uq"] = s_m
uf = tr2[tr2.uq != 0]
uft = uf.timestamp_us.values
cost = 0; lots = 0; cost_m = 0; lots_m=0
for (i, dd) in trig:
    lo, hi = np.searchsorted(uft, [ts[i], ts[i]+2_000_000])
    w = uf.iloc[lo:hi]
    red = w[np.sign(w.uq)==-dd]
    m2 = mid[at(ts[i]+2_000_000)]
    c = (dd*(m2 - red.price)*red.uq.abs()).sum()
    cost += c; lots += red.uq.abs().sum()
print(f"reducing fills within 2s of triggers: lots={lots}, total forgone vs mid(+2s)={cost:.0f}, per lot={cost/max(lots,1):.2f}")

print("\n=== reducing vs increasing fills within 2s, by maker/taker ===")
tr2["maker"] = 0; tr2.loc[u_m.index, "maker"] = 1
agg = {}
for (i, dd) in trig:
    lo, hi = np.searchsorted(uft, [ts[i], ts[i]+2_000_000])
    w = uf.iloc[lo:hi]
    m2 = mid[at(ts[i]+2_000_000)]
    for _, x in w.iterrows():
        key = ("reduce" if np.sign(x.uq) == -dd else "increase", "maker" if tr2.maker[x.name] else "taker")
        a = agg.setdefault(key, [0, 0.0])
        a[0] += abs(x.uq); a[1] += np.sign(x.uq)*(m2 - x.price)*abs(x.uq)
for k, (l, pnl) in sorted(agg.items()):
    print(k, "lots", l, "pnl vs mid(+2s)", round(pnl), "per lot", round(pnl/l, 2))
