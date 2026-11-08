import numpy as np
v = np.load('r2_vis.npz'); t=v['t']; b=v['bid'].astype(float); a=v['ask'].astype(float); evt=v['evt']; es=v['eside']; evol=v['evol'].astype(float); ep=v['eprice'].astype(float)
n=len(t)
bf=b.copy(); af=a.copy()
for arr in (bf,af):
    bad=arr<=0; idx=np.where(~bad,np.arange(n),0); np.maximum.accumulate(idx,out=idx); arr[:]=arr[idx]
mid=(bf+af)/2
pm = np.r_[mid[0], mid[:-1]]  # mid before event
# relative insert price vs mid before event, signed so that positive = bullish
lim = (evt==1)
iocm = (evt==2)
rel = np.where(es>0, ep-pm, ep-pm)  # raw price - mid
G = np.arange(70, 5990, 0.25)
gi = np.searchsorted(t, G, side='right')-1
M = mid[gi]
def wsum(x, w):
    c = np.r_[0, np.cumsum(x)]
    i1 = np.searchsorted(t, G, side='right'); i0 = np.searchsorted(t, G-w, side='right')
    return c[i1]-c[i0]
feats = {}
for w in (0.1, 0.5, 2):
    # bids: price - mid (more positive = aggressive buyer); asks: price - mid (more negative = aggressive seller)
    for nm, m in (('limB', lim&(es>0)), ('limA', lim&(es<0)), ('iocB', iocm&(es>0)), ('iocA', iocm&(es<0))):
        num = wsum(np.where(m, rel*1.0, 0), w); den = wsum(m*1.0, w)
        feats[f'{nm}{w}'] = np.where(den>0, num/np.maximum(den,1), np.nan)
    # count-weighted: limit insert "center" = mean(bid rel) + mean(ask rel)
    feats[f'limC{w}'] = feats[f'limB{w}'] + feats[f'limA{w}']
    feats[f'iocC{w}'] = np.nan_to_num(feats[f'iocB{w}']) + np.nan_to_num(feats[f'iocA{w}'])
train = G<3600
for H in (0.25, 1, 5):
    j = np.searchsorted(t, G+H, side='right')-1
    y = mid[np.clip(j,0,n-1)] - M
    print(f'--- H={H}')
    for k,x in feats.items():
        m = np.isfinite(x)
        ctr = np.corrcoef(x[m&train], y[m&train])[0,1]; cte=np.corrcoef(x[m&~train], y[m&~train])[0,1]
        print(f'  {k:10s} cov {m.mean():.2f} corr train {ctr:+.3f} test {cte:+.3f}')
