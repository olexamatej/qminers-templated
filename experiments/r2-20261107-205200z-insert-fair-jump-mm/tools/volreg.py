import numpy as np
z=np.load('rec_v1.npz'); rec=z['rec']; mids=z['mid']; names=list(z['names'])
t=rec[:,0]; mid=rec[:,1]; sp=rec[:,2]; X=rec[:,5:]
mt,mv=mids[:,0],mids[:,1]
def mid_at(ts):
    k=np.searchsorted(mt,ts,side='right')-1; return mv[np.clip(k,0,len(mv)-1)]
# trailing 2s realized vol from mid-change series (as in strategy): sqrt(sum d^2 / 2s)
d2=np.r_[0,np.diff(mv)**2]; c=np.cumsum(d2)
def rv(w):
    i1=np.searchsorted(mt,t,side='right')-1; i0=np.searchsorted(mt,t-w*1e6,side='right')-1
    return np.sqrt(np.maximum(c[np.clip(i1,0,None)]-c[np.clip(i0,0,None)],0)/w)
vol=rv(2.0)
H=0.5; y=mid_at(t+H*1e6)-mid
fit=(t>=60e6)&(t+H*1e6<1350e6); wf=(t>=1350e6)&(t+H*1e6<3600e6); late=t>=3600e6
A=np.column_stack([X,np.ones(len(t))])
beta=np.linalg.lstsq(A[fit],y[fit],rcond=None)[0]; p=A@beta
print('vol quantiles', np.percentile(vol,[50,75,90,95,99]))
for lo,hi in ((0,0.75),(0.75,1.5),(1.5,3),(3,99)):
    for nm,m in (('fit',fit),('wf',wf),('late',late)):
        mm=m&(vol>=lo)&(vol<hi)
        if mm.sum()<100: continue
        sl=np.polyfit(p[mm],y[mm],1)[0]; cr=np.corrcoef(p[mm],y[mm])[0,1]
        print(f'vol [{lo},{hi}) {nm:4s} n {mm.sum():6d} slope(y on pred) {sl:5.2f} corr {cr:.3f} sd(y) {y[mm].std():.2f}')
# vol-interacted model: features + features*vol
A2=np.column_stack([X, X*vol[:,None], vol, np.ones(len(t))])
b2=np.linalg.lstsq(A2[fit],y[fit],rcond=None)[0]; p2=A2@b2
for nm,m in (('fit',fit),('wf',wf),('late',late)):
    print(f'{nm}: base corr {np.corrcoef(p[m],y[m])[0,1]:.3f}  interacted corr {np.corrcoef(p2[m],y[m])[0,1]:.3f}')
    for th in (1.0,1.5,2.0):
        for lab,pp in (('base',p),('inter',p2)):
            k=m&(np.abs(pp)>th); print(f'     {lab} |p|>{th}: n {k.sum():6d} edge {np.mean(np.sign(pp[k])*y[k]) if k.any() else 0:+.2f} sum {np.sum(np.sign(pp[k])*y[k]):+.0f}')
