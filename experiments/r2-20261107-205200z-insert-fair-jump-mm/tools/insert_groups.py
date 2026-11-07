import numpy as np
v=np.load('r2_vis.npz'); t=v['t']; b=v['bid'].astype(float); a=v['ask'].astype(float); evt=v['evt']; es=v['eside']; evol=v['evol'].astype(float); ep=v['eprice'].astype(float)
n=len(t)
bf=b.copy(); af=a.copy()
for arr in (bf,af):
    bad=arr<=0; idx=np.where(~bad,np.arange(n),0); np.maximum.accumulate(idx,out=idx); arr[:]=arr[idx]
mid=(bf+af)/2; pm=np.r_[mid[0],mid[:-1]]; pb=np.r_[bf[0],bf[:-1]]; pa=np.r_[af[0],af[:-1]]
lim=(evt==1); vis=np.where(es>0,(bf-ep)<20,(ep-af)<20)
rel=np.clip(ep-pm,-10,10)
# offset from own-side touch before event: bids: ep - pb (0 = join, +1 improve, -k deeper); asks: pa - ep
off=np.where(es>0, ep-pb, pa-ep)
G=np.arange(60,5995,0.05); gi=np.searchsorted(t,G,side='right')-1; M=mid[gi]
H=0.5; j=np.clip(np.searchsorted(t,G+H,side='right')-1,0,n-1); y=mid[j]-M
tr=G<3600; te=G>=3600
def wsum(x,w):
    c=np.r_[0,np.cumsum(x)]; i1=np.searchsorted(t,G,side='right'); i0=np.searchsorted(t,G-w,side='right'); return c[i1]-c[i0]
def center(mask, w=0.1):
    out=0
    for sgn in (1,-1):
        m=mask&(es==sgn); s=wsum(np.where(m,rel,0),w); c=wsum(m*1.0,w); typ=rel[m].mean()
        out=out+np.where(c>0,s/np.maximum(c,1)-typ,0)
    return out
def rep(nm,x):
    print(f'{nm:40s} corr train {np.corrcoef(x[tr],y[tr])[0,1]:+.3f} test {np.corrcoef(x[te],y[te])[0,1]:+.3f}  frac {np.mean(lim&vis):.3f}')
base=lim&vis
rep('all visible', center(base))
for lo,hi in ((1,5),(5,20),(20,60),(60,200),(200,1000),(1000,10**9)):
    m=base&(evol>=lo)&(evol<hi); print('  share',round(m.sum()/base.sum(),3), end=' '); rep(f'size [{lo},{hi})', center(m))
for lo,hi in ((1,99),(0,1),(-1,0),(-3,-1),(-10,-3),(-99,-10)):
    m=base&(off>=lo)&(off<hi); print('  share',round(m.sum()/base.sum(),3), end=' '); rep(f'own-touch offset [{lo},{hi})', center(m))
# count of improving inserts net (bid improve - ask improve) and joins
for w in (0.05,0.1,0.25):
    x=wsum((base&(off>=1)&(es>0))*1.0,w)-wsum((base&(off>=1)&(es<0))*1.0,w); rep(f'net improving count w{w}',x)
    x=wsum(np.where(base&(off>=1),es*evol,0),w); rep(f'net improving volume w{w}',np.tanh(x/200))
