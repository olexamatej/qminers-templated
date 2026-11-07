import numpy as np
v = np.load('r2_vis.npz'); t=v['t']; b=v['bid'].astype(float); a=v['ask'].astype(float); evt=v['evt']; es=v['eside']; evol=v['evol'].astype(float); ep=v['eprice'].astype(float)
n=len(t)
bf=b.copy(); af=a.copy()
for arr in (bf,af):
    bad=arr<=0; idx=np.where(~bad,np.arange(n),0); np.maximum.accumulate(idx,out=idx); arr[:]=arr[idx]
mid=(bf+af)/2
pm = np.r_[mid[0], mid[:-1]]
lim = (evt==1)
vis = np.where(es>0, (bf-ep) < 20, (ep-af) < 20)
rel = ep - pm
G = np.arange(70, 5990, 0.1)
gi = np.searchsorted(t, G, side='right')-1
M = mid[gi]; SPR = (af-bf)[gi]
def wsum(x, w):
    c = np.r_[0, np.cumsum(x)]
    i1 = np.searchsorted(t, G, side='right'); i0 = np.searchsorted(t, G-w, side='right')
    return c[i1]-c[i0]
train = G<3600
res = {}
for clipv in (5, 10, 20):
    r = np.clip(rel, -clipv, clipv)
    for w in (0.05, 0.1, 0.2, 0.5):
        out = []
        for nm, m in (('B', lim&vis&(es>0)), ('A', lim&vis&(es<0))):
            num = wsum(np.where(m, r, 0), w); den = wsum(m*1.0, w)
            out.append(np.where(den>0, num/np.maximum(den,1), np.nan))
        # center: average of bid-mean and ask-mean; fill missing side with typical offsets
        mb = np.where(np.isfinite(out[0]), out[0], np.nanmedian(out[0])); ma = np.where(np.isfinite(out[1]), out[1], np.nanmedian(out[1]))
        res[(clipv, w)] = mb + ma
for H in (0.1, 0.25, 1.0):
    j = np.searchsorted(t, G+H, side='right')-1
    y = mid[np.clip(j,0,n-1)] - M
    print(f'--- H={H} sd {y.std():.2f}')
    for k, x in res.items():
        ctr = np.corrcoef(x[train], y[train])[0,1]; cte=np.corrcoef(x[~train], y[~train])[0,1]
        print(f'  clip{k[0]:2d} w{k[1]:4}: corr train {ctr:+.3f} test {cte:+.3f}')
# economic: deciles for clip10 w0.1 at H=0.25 and 1
x = res[(10, 0.1)]
for H in (0.25, 1.0, 3.0):
    j = np.searchsorted(t, G+H, side='right')-1
    y = mid[np.clip(j,0,n-1)] - M
    qs = np.nanpercentile(x, [1, 5, 10, 50, 90, 95, 99])
    print('H', H, 'quantiles x', np.round(qs, 2))
    for lo, hi in ((-99, qs[0]), (qs[0], qs[1]), (qs[1], qs[2]), (qs[2], qs[4]), (qs[4], qs[5]), (qs[5], qs[6]), (qs[6], 99)):
        m = (x>=lo)&(x<hi)
        print(f'   x in [{lo:6.2f},{hi:6.2f}) n={m.sum():6d} mean y {y[m].mean():+.3f}  train {y[m&train].mean():+.3f} test {y[m&~train].mean():+.3f} spread {SPR[m].mean():.2f}')
