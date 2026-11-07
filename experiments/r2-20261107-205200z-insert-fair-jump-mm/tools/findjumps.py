import numpy as np, json
d = np.load('r2_l1.npz')
t, b, a = d['t'], d['bid'].astype(float), d['ask'].astype(float)
bf = b.copy(); af = a.copy()
for arr in (bf, af):
    bad = arr <= 0
    idx = np.where(~bad, np.arange(len(arr)), 0); np.maximum.accumulate(idx, out=idx); arr[:] = arr[idx]
mid = (bf + af) / 2
# window 100ms forward move
k = np.searchsorted(t, t + 0.1)
k = np.clip(k, 0, len(t) - 1)
fwd = mid[k] - mid
J = 15
cand = np.where(np.abs(fwd) >= J)[0]
jumps = []
last_end = -1
for i in cand:
    if t[i] < last_end: continue
    # find window of the jump: from i to k[i]; refine end as time mid settles
    j0 = i; j1 = k[i]
    jumps.append(dict(i0=int(j0), t0=float(t[j0]), mid0=float(mid[j0]), mid1=float(mid[j1]), move=float(mid[j1]-mid[j0]),
                      mid_after_1s=float(mid[min(np.searchsorted(t, t[j0]+1.0), len(t)-1)]),
                      mid_after_10s=float(mid[min(np.searchsorted(t, t[j0]+10.0), len(t)-1)]),
                      mid_before_1s=float(mid[max(np.searchsorted(t, t[j0]-1.0), 0)]),
                      mid_before_10s=float(mid[max(np.searchsorted(t, t[j0]-10.0), 0)])))
    last_end = t[j0] + 0.5
print(len(jumps), 'jumps >=', J, 'ticks in 100ms')
for j in jumps:
    print(f"t={j['t0']:9.3f} move {j['move']:+6.1f}  pre10s {j['mid0']-j['mid_before_10s']:+6.1f} pre1s {j['mid0']-j['mid_before_1s']:+6.1f}  post1s {j['mid_after_1s']-j['mid1']:+6.1f} post10s {j['mid_after_10s']-j['mid1']:+6.1f}")
json.dump(jumps, open('jumps.json', 'w'))
