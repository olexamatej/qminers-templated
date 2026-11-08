import numpy as np, pandas as pd
F='../qminers-templated/data/snapshots/88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4.csv'
df = pd.read_csv(F)
v = np.load('r2_vis.npz'); t=v['t']; b=v['bid'].astype(float); a=v['ask'].astype(float); evt=v['evt']; es=v['eside']; evol=v['evol']; ep=v['eprice']
n=len(t)
bf=b.copy(); af=a.copy()
for arr in (bf,af):
    bad=arr<=0; idx=np.where(~bad,np.arange(n),0); np.maximum.accumulate(idx,out=idx); arr[:]=arr[idx]
mid=(bf+af)/2
# taker events: IOC inserts (evt==2) and crossing limit inserts. Use IOC only first.
# prev book before event
pb=np.r_[bf[0],bf[:-1]]; pa=np.r_[af[0],af[:-1]]
ioc = np.where(evt==2)[0]
s = es[ioc].astype(float)
# filled? crossing condition: buy price >= prev ask
crossed = np.where(s>0, ep[ioc]>=pa[ioc], ep[ioc]<=pb[ioc])
ioc=ioc[crossed]; s=s[crossed]
size=evol[ioc]
ke=np.clip(np.searchsorted(t,t[ioc]+0.005,side='right')-1,0,n-1)  # book when our follow order arrives
entry = np.where(s>0, af[ke], bf[ke])
print('n crossing IOC', len(ioc))
for h in (0.1, 0.5, 1, 5, 30):
    kh=np.clip(np.searchsorted(t,t[ioc]+h,side='right')-1,0,n-1)
    pnl = s*(mid[kh]-entry)
    out=[]
    for lo,hi in ((0,10),(10,50),(50,200),(200,500),(500,10**9)):
        m=(size>=lo)&(size<hi)
        out.append(f'[{lo},{hi}) n={m.sum():6d} {pnl[m].mean():+.3f}')
    print(f'h={h:4}: all {pnl.mean():+.3f} | '+' | '.join(out))
# also: did the IOC exhaust the touch? (price moved after) and sweep depth
after_move = np.where(s>0, af[ioc]-pa[ioc], pb[ioc]-bf[ioc])
kh=np.clip(np.searchsorted(t,t[ioc]+1,side='right')-1,0,n-1)
pnl1 = s*(mid[kh]-entry)
for mv in (0,1,2,5):
    m=after_move>=mv
    print(f'touch moved >= {mv}: n={m.sum()} pnl1s {pnl1[m].mean():+.3f}  total lots-weighted(1 lot each) {pnl1[m].sum():.0f}')
np.savez('follow.npz', ioc=ioc, s=s, size=size, entry=entry, after_move=after_move)
