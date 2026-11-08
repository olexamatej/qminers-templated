# Train-only oracle analysis step (run from repo root). See README.md.
import numpy as np, pandas as pd
f = pd.read_pickle("logs/oracle_patterns/mid.pkl"); inv = np.load("logs/oracle_patterns/inv.npy")
ts = f.timestamp_us.values; mid = f.mid.values
big = np.abs(inv) > 300
d = np.diff(big.astype(int), prepend=0, append=0)
starts = np.where(d==1)[0]; ends = np.where(d==-1)[0]
def at(t): return mid[min(np.searchsorted(ts, t, side="right")-1, len(mid)-1)]
offs = [0, 5e3, 10e3, 20e3, 50e3, 100e3, 200e3, 500e3]
rows=[]
for s,e in zip(starts,ends):
    t0 = ts[s]; sg=np.sign(inv[s]); total = sg*(mid[min(e,len(mid)-1)]-mid[s])
    # first time the mid moved >=2 ticks in the direction since entry
    j = s
    while j < e and sg*(mid[j]-mid[s]) < 2: j += 1
    t2 = ts[j]
    rem = sg*(mid[min(e,len(mid)-1)] - mid[j])
    rows.append([total, (t2-t0)/1e3, rem] + [sg*(at(t0+x)-mid[s]) for x in offs[1:]])
r = pd.DataFrame(rows, columns=["total","ms_to_2tick","remaining_after_2tick"]+[f"+{int(x/1e3)}ms" for x in offs[1:]])
pd.set_option("display.width",250)
print(r.describe().round(1).to_string())
print("sum total", r.total.sum(), "sum remaining after 2-tick confirm", r.remaining_after_2tick.sum())
