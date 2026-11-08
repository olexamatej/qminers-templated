# Train-only oracle analysis step (run from repo root). See README.md.
import numpy as np, pandas as pd
o = pd.read_pickle("logs/oracle_patterns/orders.pkl")
f = pd.read_pickle("logs/oracle_patterns/mid.pkl"); inv = np.load("logs/oracle_patterns/inv.npy")
ts = f.timestamp_us.values; mid = f.mid.values
big = np.abs(inv) > 300
# episodes
d = np.diff(big.astype(int), prepend=0, append=0)
starts = np.where(d==1)[0]; ends = np.where(d==-1)[0]
def mid_at(t): return mid[min(np.searchsorted(ts, t), len(mid)-1)]
rows=[]
for s,e in zip(starts,ends):
    t0, t1 = ts[s], ts[min(e, len(ts)-1)]
    sg = np.sign(inv[s])
    seg = mid[s:e]
    rows.append(dict(t=t0/1e6, dur_ms=(t1-t0)/1e3, side=int(sg), maxinv=int(np.abs(inv[s:e]).max()),
        m_m5=mid_at(t0-5e6)-mid[s], m_m1=mid_at(t0-1e6)-mid[s], m_m01=mid_at(t0-1e5)-mid[s], m_m001=mid_at(t0-1e4)-mid[s],
        m_end=mid[min(e,len(mid)-1)]-mid[s], m_p1=mid_at(t1+1e6)-mid[s], m_p5=mid_at(t1+5e6)-mid[s],
        carry=float((inv[s:e]*np.diff(mid[s:e+1])).sum())))
ep = pd.DataFrame(rows)
pd.set_option("display.width", 250)
print(ep.round(1).to_string())
print("total carry", ep.carry.sum(), "n", len(ep))
